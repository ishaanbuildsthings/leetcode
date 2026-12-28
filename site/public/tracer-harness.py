# Runs inside Pyodide (Python in the browser) for the Tracer tab; also runnable with plain python3 for tests.
# _run(...) executes the user's code with the chosen functions wrapped, and returns a JSON string:
#   calls: one record per traced call, in call order:
#     id, p (caller's id, -1 at top level), fn, a (argument text), r (return text),
#     s / e (step when it started / finished; steps count every start and every finish),
#     k (traced calls it made), first (id of the first call with the same arguments, if this repeats one),
#     hit (answered by @cache / @lru_cache without running), err (it raised)
#     c (LeetCode test case index, 0 otherwise), g (how many times this function name was defined before:
#     a function defined inside solve() is a new one for every test case)
#   total: traced calls made, including those past the recording cap
#   stdout, error, defs (function name -> recursive?), traced, missing
#   lc: the method name when the code has class Solution (LeetCode mode); cases: [{call, result}] per test case
import ast, builtins, functools, inspect, io, json, re, sys, time, traceback

_FILE = "<your code>"
_FRAME_CAP = 3000
_USES_ALL = {"sum", "max", "min", "sorted", "list", "tuple", "set", "frozenset", "join", "Counter", "dict"}


def _short(x, n=48):
    try:
        s = repr(x)
    except RecursionError:
        raise  # the depth limit: swallowing it here would let the recursion run on past the limit
    except Exception:
        s = "<repr failed>"
    return s if len(s) <= n else s[: n - 1] + "…"


def _defs(tree):
    # every function name defined anywhere -> whether its body calls that name (f(...) or self.f(...))
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            rec = False
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call):
                    f = sub.func
                    if (isinstance(f, ast.Name) and f.id == node.name) or (
                        isinstance(f, ast.Attribute) and f.attr == node.name
                    ):
                        rec = True
                        break
            out[node.name] = out.get(node.name, False) or rec
    return out


class _Capped(io.StringIO):
    def __init__(self, limit):
        super().__init__()
        self.limit = limit
        self.size = 0
        self.cut = False

    def write(self, s):
        if self.size < self.limit:
            part = s[: self.limit - self.size]
            self.size += len(part)
            super().write(part)
            if len(part) < len(s):
                self.cut = True
        else:
            self.cut = True
        return len(s)


class _SyncThread:
    # threading.Thread stand-in: the browser has no threads, so start() just runs the target
    def __init__(self, group=None, target=None, name=None, args=(), kwargs=None, **_):
        self._t, self._a, self._k = target, args, kwargs or {}

    def start(self):
        self.run()

    def run(self):
        if self._t:
            self._t(*self._a, **self._k)

    def join(self, *_):
        pass


def _lc_method(tree):
    # the Solution method LeetCode calls: a public method that no other method calls through self
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "Solution":
            methods = [m.name for m in node.body if isinstance(m, ast.FunctionDef) and not m.name.startswith("_")]
            used = {a.attr for a in ast.walk(node) if isinstance(a, ast.Attribute)
                    and isinstance(a.value, ast.Name) and a.value.id == "self"}
            free = [m for m in methods if m not in used]
            return (free or methods or [None])[0]
    return None


_LC_ENV = {"true": True, "false": False, "null": None, "None": None, "True": True, "False": False,
           "dict": dict, "__builtins__": {}}


def _lc_cases(text, params):
    """LeetCode test cases -> list of argument lists. Accepts the problem's example text
    ("Input: nums = [1,2], k = 3", cases separated by blank lines; Output/Explanation lines are ignored)
    or the console format (one value per line, the method's arguments in order, cases back to back)."""
    keep = []
    for line in text.splitlines():
        t = line.strip()
        if re.match(r"(Output|Explanation|Example|Constraints)\b", t):
            t = "#skip"
        keep.append("" if t == "#skip" else re.sub(r"^Input\s*:\s*", "", t))
    body = "\n".join(keep).strip()
    if not body:
        return [[]] if not params else None
    if re.match(r"[A-Za-z_]\w*\s*=", body):
        cases = []
        for block in re.split(r"\n\s*\n", body):
            lines = [l.strip().rstrip(",") for l in block.splitlines() if l.strip()]
            if not lines:
                continue
            d = eval("dict(" + ", ".join(lines) + ")", dict(_LC_ENV))
            cases.append([d[p] for p in params] if set(d) == set(params) else list(d.values()))
        return cases
    vals = [eval(l, dict(_LC_ENV)) for l in body.splitlines() if l.strip()]
    n = max(len(params), 1)
    if len(vals) % n:
        raise ValueError(f"{len(vals)} values, but the method takes {len(params)} argument(s) per test case")
    return [vals[i: i + n] for i in range(0, len(vals), n)]


# ---- what LeetCode's Python runner provides: its imports, TreeNode / ListNode, and list <-> node conversion ----
_LC_PRELUDE = """
from typing import *
from collections import *
from functools import *
from itertools import *
from heapq import *
from bisect import *
from math import *
import collections, functools, itertools, heapq, bisect, math, string, re, random, operator, sys
try:
    from sortedcontainers import SortedList, SortedDict, SortedSet  # (the page loads it when the code mentions it)
except ImportError:
    pass
"""


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

    def __repr__(self):
        # the index in the test case's list, so two nodes with the same value are different states
        tag = getattr(self, "_i", None)
        return f"TreeNode({self.val!r})" + (f"#{tag}" if tag is not None else "")


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next

    def __repr__(self):
        tag = getattr(self, "_i", None)
        return f"ListNode({self.val!r})" + (f"#{tag}" if tag is not None else "")


def _lc_tree(vals):
    # LeetCode level order: [3,9,20,null,null,15,7]; #i on each node is its index in that list
    if not isinstance(vals, list) or not vals or vals[0] is None:
        return None
    nodes = []
    for i, v in enumerate(vals):
        if v is None:
            nodes.append(None)
        else:
            t = TreeNode(v)
            t._i = i
            nodes.append(t)
    root, queue, k = nodes[0], [nodes[0]], 1
    for cur in queue:
        if k < len(nodes):
            cur.left = nodes[k]
            k += 1
            if cur.left:
                queue.append(cur.left)
        if k < len(nodes):
            cur.right = nodes[k]
            k += 1
            if cur.right:
                queue.append(cur.right)
    return root


def _lc_list(vals):
    head = None
    for i in range(len(vals) - 1, -1, -1) if isinstance(vals, list) else ():
        head = ListNode(vals[i], head)
        head._i = i
    return head


def _lc_convert(value, annotation):
    # an argument whose type hint names TreeNode / ListNode is built from its list (List[...] of them too)
    text = annotation if isinstance(annotation, str) else repr(annotation)
    for name, build in (("TreeNode", _lc_tree), ("ListNode", _lc_list)):
        if name in text:
            if ("List[" in text or "list[" in text) and isinstance(value, list) and all(isinstance(x, list) or x is None for x in value):
                return [build(x) if x is not None else None for x in value]
            return build(value)
    return value


def _lc_show(value):
    # results: trees and lists print the way LeetCode shows them
    if isinstance(value, TreeNode):
        out, queue = [], [value]
        for cur in queue:
            out.append(None if cur is None else cur.val)
            if cur is not None:
                queue += [cur.left, cur.right]
        while out and out[-1] is None:
            out.pop()
        return "[" + ",".join("null" if v is None else repr(v) for v in out) + "]"
    if isinstance(value, ListNode):
        out, seen = [], set()
        while value is not None and id(value) not in seen:
            seen.add(id(value))
            out.append(repr(value.val))
            value = value.next
        return "[" + ",".join(out) + ("…cycle" if value is not None else "") + "]"
    if isinstance(value, (list, tuple)) and any(isinstance(x, (TreeNode, ListNode, list, tuple)) for x in value):
        # a list of trees / linked lists (e.g. a forest): each one shown as its list
        return "[" + ",".join("null" if x is None else _lc_show(x) for x in value) + "]"
    return _short(value, 4000)


def _run(src, stdin, fns, max_calls=5000, max_out=200000):
    res = {"calls": [], "total": 0, "stdout": "", "error": None, "lc": None, "cases": [],
           "defs": {}, "traced": [], "missing": [], "ms": 0}
    try:
        tree = ast.parse(src, _FILE)
    except SyntaxError as e:
        res["error"] = f"SyntaxError on line {e.lineno}: {e.msg}"
        return json.dumps(res)

    defs = _defs(tree)
    res["defs"] = defs
    names = [s for s in re.split(r"[\s,]+", fns.strip()) if s]
    wanted = names if names else [n for n, r in defs.items() if r]
    res["traced"] = wanted
    res["missing"] = [n for n in wanted if n not in defs]
    # traced functions defined once at the top level: their calls from different test cases can't be told apart
    res["globals"] = [n.name for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
    wanted_set = set(wanted)

    calls = res["calls"]
    stack = []
    st = {"step": 0, "total": 0, "case": 0}
    generation = {}  # function name -> times defined so far

    def deco_factory(name, skip_self, memo=False):
        # memo=True: the function had @cache / @lru_cache / cannotUseSideEffects_AutoCache, which were removed, and
        # this wrapper memoizes instead (functools' cache is C code, which uses far more of the browser's stack)
        def deco(f):
            gen = generation[name] = generation.get(name, -1) + 1
            seen = {}  # (test case, argument text) -> id of the first call with it (per definition)
            has_info = hasattr(f, "cache_info")
            table = {}
            counts = [0, 0]  # hits, misses

            def w(*a, **kw):
                st["total"] += 1
                shown = a[1:] if skip_self else a
                args = ", ".join([_short(x) for x in shown] + [f"{k}={_short(v)}" for k, v in kw.items()])
                rec = None
                if len(calls) < max_calls:
                    cid = len(calls)
                    parent = stack[-1] if stack else -1
                    rec = {"id": cid, "p": parent, "fn": name, "a": args, "r": None,
                           "s": st["step"], "e": -1, "k": 0, "c": st["case"], "g": gen}
                    st["step"] += 1
                    calls.append(rec)
                    if parent >= 0:
                        calls[parent]["k"] += 1
                    key = (st["case"], args)
                    if key in seen:
                        rec["first"] = seen[key]
                    else:
                        seen[key] = cid
                    stack.append(cid)
                else:
                    stack.append(-1)
                if memo:
                    key = (a, tuple(kw.items())) if kw else a
                    try:
                        r = table[key]
                    except KeyError:
                        pass
                    else:
                        counts[0] += 1
                        stack.pop()
                        if rec is not None:
                            rec["r"] = _short(r)
                            rec["e"] = st["step"]
                            rec["hit"] = True
                            st["step"] += 1
                        return r
                    counts[1] += 1
                h0 = f.cache_info().hits if has_info else 0
                try:
                    r = f(*a, **kw)
                except BaseException as ex:
                    stack.pop()
                    if rec is not None:
                        rec["r"] = "raised " + type(ex).__name__
                        rec["err"] = True
                        rec["e"] = st["step"]
                        st["step"] += 1
                    raise
                stack.pop()
                if memo:
                    table[key] = r
                if rec is not None:
                    rec["r"] = _short(r)
                    rec["e"] = st["step"]
                    st["step"] += 1
                    # a cache hit never runs the body, so it made no calls, and the hit counter went up
                    if has_info and rec["k"] == 0 and f.cache_info().hits > h0:
                        rec["hit"] = True
                return r

            functools.update_wrapper(w, f)
            if memo:
                w.cache_info = lambda: functools._CacheInfo(counts[0], counts[1], None, len(table))
                w.cache_clear = lambda: (table.clear(), counts.__setitem__(slice(None), [0, 0]))
            elif has_info:
                w.cache_info = f.cache_info
                w.cache_clear = f.cache_clear
            return w

        return deco

    class ListArgs(ast.NodeTransformer):
        # sum(f(x) for x in xs) -> sum([f(x) for x in xs]) inside a traced function: a generator expression runs
        # through C code, which uses far more of the browser's stack (about 500 levels instead of 1500), and these
        # functions use every item anyway, so the answer and the call order stay the same (any / all stop early: kept)
        def visit_Call(self, node):
            self.generic_visit(node)
            f = node.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if name in _USES_ALL and node.args and isinstance(node.args[0], ast.GeneratorExp):
                g = node.args[0]
                node.args[0] = ast.copy_location(ast.ListComp(elt=g.elt, generators=g.generators), g)
            return node

    class Wrap(ast.NodeTransformer):
        def visit_FunctionDef(self, node):
            self.generic_visit(node)
            if node.name in wanted_set:
                ListArgs().visit(node)
                first = node.args.posonlyargs + node.args.args
                skip = bool(first) and first[0].arg in ("self", "cls")
                # go inside @staticmethod / @classmethod / @property, which must stay outermost
                i = 0
                while (i < len(node.decorator_list) and isinstance(node.decorator_list[i], ast.Name)
                       and node.decorator_list[i].id in ("staticmethod", "classmethod", "property")):
                    i += 1
                # the user's deep-recursion decorators (templates/init.py) hide the calls from the tracer:
                # canUseSideEffects_ManualCache turns self calls into generator yields, and
                # cannotUseSideEffects_AutoCache restarts deep chains, so they show as errors.
                # While tracing, run plain recursion instead (same answers; small test inputs are not deep)
                # @cache / @lru_cache(...) / functools.* / cannotUseSideEffects_AutoCache: the wrapper memoizes instead
                kept, memo = [], False
                for d in node.decorator_list:
                    base = d.func if isinstance(d, ast.Call) else d
                    tag = base.id if isinstance(base, ast.Name) else base.attr if isinstance(base, ast.Attribute) else None
                    if tag == "canUseSideEffects_ManualCache":
                        continue
                    if tag in ("cache", "lru_cache", "cannotUseSideEffects_AutoCache"):
                        memo = True
                        continue
                    kept.append(d)
                node.decorator_list = kept
                dec = ast.Call(func=ast.Name("_trace_deco_", ast.Load()),
                               args=[ast.Constant(node.name), ast.Constant(skip), ast.Constant(memo)], keywords=[])
                node.decorator_list.insert(i, ast.copy_location(dec, node))
            return node

    tree = ast.fix_missing_locations(Wrap().visit(tree))
    code = compile(tree, _FILE, "exec")
    # so inspect.getsource() works on the code (it reads from linecache)
    import linecache
    linecache.cache[_FILE] = (len(src), None, src.splitlines(True), _FILE)

    lc = _lc_method(tree)
    res["lc"] = lc
    out = _Capped(max_out)
    inp = io.TextIOWrapper(io.BytesIO(("" if lc else stdin).encode()), encoding="utf-8")

    def _input(prompt=""):
        line = inp.readline()
        if not line:
            raise EOFError("input() ran out of lines in the Input box")
        return line.rstrip("\n").rstrip("\r")

    real_open = builtins.open

    def _open(file, *a, **k):
        return inp if file == 0 else real_open(file, *a, **k)

    import threading
    real_limit = sys.setrecursionlimit
    saved = (sys.stdin, sys.stdout, sys.stderr, builtins.input, builtins.open,
             sys.setrecursionlimit, sys.getrecursionlimit(), threading.Thread, threading.stack_size)
    sys.stdin, sys.stdout, sys.stderr = inp, out, out
    builtins.input, builtins.open = _input, _open
    threading.Thread, threading.stack_size = _SyncThread, (lambda *a: 0)
    # An exception passing through more than ~3500 frames overflows the browser's stack (it kills the worker,
    # with no Python error), so the limit stays below that even if the code asks for more. A traced call is 2 frames.
    real_limit(_FRAME_CAP)
    sys.setrecursionlimit = lambda n: real_limit(min(n, _FRAME_CAP))

    ns = {"__name__": "__main__", "__builtins__": builtins, "_trace_deco_": deco_factory}
    if lc:
        exec(_LC_PRELUDE, ns)
        ns["TreeNode"], ns["ListNode"] = TreeNode, ListNode
    t0 = time.perf_counter()
    try:
        exec(code, ns)
        if lc:
            sig = inspect.signature(getattr(ns["Solution"](), lc)).parameters
            params = list(sig)
            try:
                cases = _lc_cases(stdin, params)
            except Exception as e:
                raise ValueError(f"Couldn't read the test case: {e}") from None
            if cases is None:
                raise ValueError(f"Add a test case: {lc}() takes {', '.join(params)}")
            for i, args in enumerate(cases):
                st["case"] = i
                text = f"{lc}({', '.join(_short(a, 60) for a in args)})"
                res["cases"].append({"call": text, "result": None})
                args = [_lc_convert(a, sig[p].annotation) if p in sig else a for a, p in zip(args, params)] + args[len(params):]
                res["cases"][-1]["result"] = _lc_show(getattr(ns["Solution"](), lc)(*args))
    except SystemExit:
        pass
    except BaseException as e:
        lines = src.splitlines()
        frames = []
        for fr in traceback.extract_tb(e.__traceback__):
            if fr.filename == _FILE:
                text = lines[fr.lineno - 1].strip() if 0 < fr.lineno <= len(lines) else ""
                frames.append(f"  line {fr.lineno}, in {fr.name}: {text}")

        if len(frames) > 12:
            frames = frames[:5] + [f"  … {len(frames) - 10} more …"] + frames[-5:]
        msg = f"{type(e).__name__}: {e}"
        if isinstance(e, RecursionError):
            msg += (f"  (it never reaches a base case, or it goes deeper than the tracer allows: about "
                    f"{_FRAME_CAP // 2} traced levels; the browser can't go further. Try a smaller input)")
        res["error"] = "\n".join(frames + [msg])
    finally:
        res["ms"] = round((time.perf_counter() - t0) * 1000)
        (sys.stdin, sys.stdout, sys.stderr, builtins.input, builtins.open,
         sys.setrecursionlimit, limit, threading.Thread, threading.stack_size) = saved
        real_limit(limit)
    res["total"] = st["total"]
    res["stdout"] = out.getvalue() + ("\n… output cut off" if out.cut else "")
    return json.dumps(res)
