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


def _short(x, n=48):
    try:
        s = repr(x)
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
    wanted_set = set(wanted)

    calls = res["calls"]
    stack = []
    st = {"step": 0, "total": 0, "case": 0}
    generation = {}  # function name -> times defined so far

    def deco_factory(name, skip_self):
        def deco(f):
            gen = generation[name] = generation.get(name, -1) + 1
            seen = {}  # (test case, argument text) -> id of the first call with it (per definition)
            has_info = hasattr(f, "cache_info")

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
                if rec is not None:
                    rec["r"] = _short(r)
                    rec["e"] = st["step"]
                    st["step"] += 1
                    # a cache hit never runs the body, so it made no calls, and the hit counter went up
                    if has_info and rec["k"] == 0 and f.cache_info().hits > h0:
                        rec["hit"] = True
                return r

            functools.update_wrapper(w, f)
            if has_info:
                w.cache_info = f.cache_info
                w.cache_clear = f.cache_clear
            return w

        return deco

    class Wrap(ast.NodeTransformer):
        def visit_FunctionDef(self, node):
            self.generic_visit(node)
            if node.name in wanted_set:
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
                kept = []
                for d in node.decorator_list:
                    base = d.func if isinstance(d, ast.Call) else d
                    tag = base.id if isinstance(base, ast.Name) else None
                    if tag == "canUseSideEffects_ManualCache":
                        continue
                    if tag == "cannotUseSideEffects_AutoCache":
                        d = ast.copy_location(ast.Name("_trace_cache_", ast.Load()), d)
                    kept.append(d)
                node.decorator_list = kept
                dec = ast.Call(func=ast.Name("_trace_deco_", ast.Load()),
                               args=[ast.Constant(node.name), ast.Constant(skip)], keywords=[])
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
    real_limit(20000)
    sys.setrecursionlimit = lambda n: real_limit(min(n, 100000))

    ns = {"__name__": "__main__", "__builtins__": builtins, "_trace_deco_": deco_factory,
          "_trace_cache_": functools.cache}
    t0 = time.perf_counter()
    try:
        exec(code, ns)
        if lc:
            params = [p for p in inspect.signature(getattr(ns["Solution"](), lc)).parameters]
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
                res["cases"][-1]["result"] = _short(getattr(ns["Solution"](), lc)(*args), 4000)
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
            msg += "  (recursion too deep, or it never reaches a base case)"
        res["error"] = "\n".join(frames + [msg])
    finally:
        res["ms"] = round((time.perf_counter() - t0) * 1000)
        (sys.stdin, sys.stdout, sys.stderr, builtins.input, builtins.open,
         sys.setrecursionlimit, limit, threading.Thread, threading.stack_size) = saved
        real_limit(limit)
    res["total"] = st["total"]
    res["stdout"] = out.getvalue() + ("\n… output cut off" if out.cut else "")
    return json.dumps(res)
