# Runs inside Pyodide for the Generic seg tree visualizer tab (components/SegTreeVisualizer.tsx), after
# tracer-harness.py (it reuses its LeetCode helpers: _lc_method, _lc_cases, _lc_convert, _lc_show, _LC_PRELUDE, ...).
# Also runnable with plain python3 for tests: exec tracer-harness.py, then this file, then call _vizRun.
#
# The generic seg trees' debug versions (Seg, LazySeg, DynamicSeg, LazyDynamicSeg in *.debug.py) call two methods that
# do nothing on their own: _trace(nodeI, tl, tr, what) at every node a call visits, and _show(op) after every operation.
# While your code runs, every class with those names and methods gets them swapped for recorders (as the class is
# created, so nothing in your code or the template changes). _vizRun returns a JSON string:
#   trees: [{id, name}]                 every tree your code made, in order
#   snaps: [{nodes, elems}]             each distinct picture of a tree:
#       nodes: [id, tl, tr (text: ranges can pass 2^53), node text, pending tag text or None, left id, right id] (0: none / never touched)
#       elems: [l, r (text), node text]        the real array (pending tags applied), in pieces for the dynamic trees
#   events: [{t, k, n, l, r, w, s, c}]  t: tree id, k: "s" (a node visit) or "o" (an operation finished), n / l / r: the
#       node and its range (k = "s"), w: what happened, s: the snap after it, c: LeetCode test case
#   raws: [{t, at, l, r, k, v}]       the raw values your code passed (the tree only keeps Nodes), from event `at` on:
#       k "b" (built: v lists the values for l..r), "s" (pointAssign: v is the value), "u" (rangeUpdate: the raw values in
#       l..r are now unknown, a tag only says what happens to Nodes); l / r as text
#   The "o" events also carry chk, the brute-force check after that operation (see _VizBrute): {n: nodes checked,
#       bad: [[node id, want, got]] (the first few), q: [want, got] for a rangeQuery's answer (they match or not) or None, err: why it couldn't
#       run or None}
#   stdout, error, lc, cases, stopped (why recording stopped early, or None), ms
import ast, bisect, builtins, inspect, io, json, sys, time, traceback

_VIZ_NAMES = {"Seg", "LazySeg", "DynamicSeg", "LazyDynamicSeg"}
_VIZ_MAX_EVENTS = 4000
_VIZ_MAX_ELEMENTS = 64  # a 4n tree draws up to this many elements
_VIZ_MAX_NODES = 400  # a dynamic tree draws up to this many nodes made
_VIZ_TEXT = 60


class _VizStop(BaseException):
    pass


def _viz_text(fn, x):
    try:
        s = str(fn(x))
    except Exception as e:
        s = f"<{type(e).__name__}>"
    return s if len(s) <= _VIZ_TEXT else s[: _VIZ_TEXT - 1] + "…"


def _viz_snap_static(seg, nodeStr, tagStr):
    n = seg.n
    lazy = getattr(seg, "lazy", None)
    NO = getattr(type(seg), "_NO_TAG", None)
    nodes, elems = [], []

    def walk(i, tl, tr, above):
        isLeaf = tl == tr
        pending = lazy is not None and not isLeaf and lazy[i] is not NO
        nodes.append([i, str(tl), str(tr), _viz_text(nodeStr, seg.tree[i]), _viz_text(tagStr, lazy[i]) if pending else None,
                      0 if isLeaf else 2 * i, 0 if isLeaf else 2 * i + 1])
        if isLeaf:
            node = seg.tree[i]
            for tag in reversed(above):  # the deepest tag is the oldest
                node = seg.apply(node, tag)
            elems.append([str(tl), str(tl), _viz_text(nodeStr, node)])
            return
        below = above + [lazy[i]] if pending else above
        tm = (tl + tr) // 2
        walk(2 * i, tl, tm, below)
        walk(2 * i + 1, tm + 1, tr, below)

    if n:
        walk(1, 0, n - 1, [])
    return {"nodes": nodes, "elems": elems}


def _viz_snap_dynamic(seg, nodeStr, tagStr):
    lz = getattr(seg, "lz", None)
    NO = getattr(type(seg), "_NO_TAG", None)
    L, R = seg.L, seg.R
    nodes, elems = [], []

    def walk(i, tl, tr):
        if not i:
            return
        pending = lz is not None and lz[i] is not NO
        nodes.append([i, str(tl), str(tr), _viz_text(nodeStr, seg.t[i]), _viz_text(tagStr, lz[i]) if pending else None, L[i], R[i]])
        tm = (tl + tr) // 2
        walk(L[i], tl, tm)
        walk(R[i], tm + 1, tr)

    def pieces(i, tl, tr, g):  # getAllPieces, without telling the visualizer it ran
        if not i or tl == tr or not (L[i] or R[i]):
            node = seg.t[i] if i else seg.blank(tl, tr)
            elems.append([str(tl), str(tr), _viz_text(nodeStr, node if g is NO else seg.apply(node, g))])
            return
        if lz is not None and lz[i] is not NO:
            g = lz[i] if g is NO else seg.compose(lz[i], g)
        tm = (tl + tr) // 2
        pieces(L[i], tl, tm, g)
        pieces(R[i], tm + 1, tr, g)

    walk(1, seg.lo, seg.hi)
    pieces(1, seg.lo, seg.hi, NO)
    return {"nodes": nodes, "elems": elems}


_VIZ_BLANK = object()  # a run of elements never set (dynamic trees)


class _VizBrute:
    """
    The check: a plain copy of the array kept beside a tree, every operation replayed on it with your own functions
    (pointAssign: leaf(val, i); rangeUpdate: the tag added to each element's pending tags, compose(old, newer)). After
    each operation, every node must equal combine(...) of the copy over its range, once the tags still waiting in its
    ancestors are applied to it (a lazy node is only behind by those). A rangeQuery's answer must equal it too.
    The copy is runs [l, r, raw value (or _VIZ_BLANK), tag or NO]: one per element for 4n trees, merged blanks for dynamic
    ones (so lo..hi can be huge). Only your nodeStr text is compared, so Nodes need no ==.
    """

    MAX_BAD = 8

    def __init__(self, seg, lo, hi, values=None):
        self.seg, self.err = seg, None
        self.NO = getattr(type(seg), "_NO_TAG", None)
        if values is None:
            self.runs = [(lo, hi, _VIZ_BLANK, self.NO)]
        else:
            self.runs = [(i, i, v, self.NO) for i, v in enumerate(values)]
        self.starts = [r[0] for r in self.runs]
        self.query = None  # (l, r) of the rangeQuery running

    def _split(self, x):  # make a run start at x
        k = bisect.bisect_right(self.starts, x) - 1
        if k < 0 or self.runs[k][0] == x or x > self.runs[k][1]:
            return
        l, r, v, tag = self.runs[k]
        self.runs[k : k + 1] = [(l, x - 1, v, tag), (x, r, v, tag)]
        self.starts[k : k + 1] = [l, x]

    def _span(self, l, r):  # runs[a:b] are exactly l..r
        self._split(l)
        self._split(r + 1)
        return bisect.bisect_left(self.starts, l), bisect.bisect_right(self.starts, r)

    def save(self):
        return (list(self.runs), list(self.starts))

    def restore(self, saved):
        self.runs, self.starts = saved

    def assign(self, i, val):
        a, b = self._span(i, i)
        self.runs[a:b] = [(i, i, val, self.NO)]

    def update(self, l, r, tag):
        a, b = self._span(l, r)
        for k in range(a, b):
            rl, rr, v, old = self.runs[k]
            self.runs[k] = (rl, rr, v, tag if old is self.NO else self.seg.compose(old, tag))

    def fold(self, l, r):
        seg, acc = self.seg, None
        k = max(bisect.bisect_right(self.starts, l) - 1, 0)
        while k < len(self.runs) and self.runs[k][0] <= r:
            rl, rr, v, tag = self.runs[k]
            a, b = max(l, rl), min(r, rr)
            node = seg.blank(a, b) if v is _VIZ_BLANK else seg.leaf(v, a)
            if tag is not self.NO:
                node = seg.apply(node, tag)
            acc = node if acc is None else seg.combine(acc, node)
            k += 1
        return acc

    def check(self, nodeStr, op):
        if self.err:
            return {"n": 0, "bad": [], "q": None, "err": self.err}
        seg, NO = self.seg, self.NO
        out = {"n": 0, "bad": [], "q": None, "err": None}
        text = lambda x: str(nodeStr(x))
        try:
            def visit(i, node, tl, tr, above):
                for tag in reversed(above):  # the deepest tag is the oldest
                    node = seg.apply(node, tag)
                want, got = text(self.fold(tl, tr)), text(node)
                out["n"] += 1
                if want != got and len(out["bad"]) < self.MAX_BAD:
                    out["bad"].append([i, want[:_VIZ_TEXT], got[:_VIZ_TEXT]])

            if hasattr(seg, "tree"):
                lazy = getattr(seg, "lazy", None)

                def walk(i, tl, tr, above):
                    visit(i, seg.tree[i], tl, tr, above)
                    if tl == tr:
                        return
                    below = above + [lazy[i]] if lazy is not None and lazy[i] is not NO else above
                    tm = (tl + tr) // 2
                    walk(2 * i, tl, tm, below)
                    walk(2 * i + 1, tm + 1, tr, below)

                if seg.n:
                    walk(1, 0, seg.n - 1, [])
            else:
                lz = getattr(seg, "lz", None)

                def walk(i, tl, tr, above):
                    if not i:
                        return
                    visit(i, seg.t[i], tl, tr, above)
                    below = above + [lz[i]] if lz is not None and lz[i] is not NO else above
                    tm = (tl + tr) // 2
                    walk(seg.L[i], tl, tm, below)
                    walk(seg.R[i], tm + 1, tr, below)

                walk(1, seg.lo, seg.hi, [])
            if self.query and " -> " in op:
                ql, qr = self.query
                want, got = text(self.fold(ql, qr)), op.split(" -> ", 1)[1]
                out["q"] = [want[:_VIZ_TEXT], got[:_VIZ_TEXT]]
        except Exception as e:
            self.err = out["err"] = f"the check stopped: {type(e).__name__}: {e}"[:300]
        self.query = None
        return out


def _vizRun(src, stdin, max_out=200000):
    res = {"trees": [], "snaps": [], "events": [], "raws": [], "stdout": "", "error": None, "lc": None, "cases": [],
           "stopped": None, "ms": 0}
    try:
        tree = ast.parse(src, _FILE)
    except SyntaxError as e:
        res["error"] = f"SyntaxError on line {e.lineno}: {e.msg}"
        return json.dumps(res)
    code = compile(tree, _FILE, "exec")
    import linecache
    linecache.cache[_FILE] = (len(src), None, src.splitlines(True), _FILE)

    st = {"case": 0}
    last = {}  # tree id -> (snap text, snap index): an unchanged tree reuses its last snap

    def snap(seg, name, g):
        nodeStr = g.get("nodeStr", repr)
        tagStr = g.get("tagStr", repr)
        if hasattr(seg, "tree"):
            if seg.n > _VIZ_MAX_ELEMENTS:
                res["stopped"] = (f"Stopped: a {name} with {seg.n} elements. The visualizer draws trees of up to "
                                  f"{_VIZ_MAX_ELEMENTS} elements, so try a smaller input.")
                raise _VizStop()
            pic = _viz_snap_static(seg, nodeStr, tagStr)
        else:
            if len(seg.t) - 1 > _VIZ_MAX_NODES:
                res["stopped"] = (f"Stopped: the {name} has made over {_VIZ_MAX_NODES} nodes. The visualizer draws up "
                                  f"to {_VIZ_MAX_NODES}, so try fewer operations or a smaller lo..hi.")
                raise _VizStop()
            pic = _viz_snap_dynamic(seg, nodeStr, tagStr)
        text = json.dumps(pic)
        tid = seg.__dict__["_vizId"]
        if tid in last and last[tid][0] == text:
            return last[tid][1]
        res["snaps"].append(pic)
        last[tid] = (text, len(res["snaps"]) - 1)
        return last[tid][1]

    def tree_id(seg, name):
        tid = seg.__dict__.get("_vizId")
        if tid is None:
            tid = len(res["trees"])
            seg.__dict__["_vizId"] = tid
            res["trees"].append({"id": tid, "name": name})
        return tid

    def record(seg, name, g, kind, nodeI, tl, tr, what):
        if len(res["events"]) >= _VIZ_MAX_EVENTS:
            res["stopped"] = (f"Stopped after {_VIZ_MAX_EVENTS} steps. The visualizer shows the first "
                              f"{_VIZ_MAX_EVENTS}, so try fewer operations.")
            raise _VizStop()
        tid = tree_id(seg, name)
        res["events"].append({"t": tid, "k": kind, "n": nodeI, "l": str(tl), "r": str(tr), "w": str(what)[:300],
                              "s": snap(seg, name, g), "c": st["case"]})

    def raw(seg, name, l, r, k, v):
        res["raws"].append({"t": tree_id(seg, name), "at": len(res["events"]), "l": str(l), "r": str(r), "k": k, "v": v})
        return len(res["raws"]) - 1

    def raw_text(x):
        s = str(x)
        return s if len(s) <= _VIZ_TEXT else s[: _VIZ_TEXT - 1] + "…"

    def install(cls, name):
        g = cls.__dict__["_show"].__globals__  # your code's globals: nodeStr / tagStr live there
        dynamic = "Dynamic" in name

        # what your code passes, kept beside the tree (which only keeps Nodes): the raw values, and the brute-force copy
        # (see _VizBrute). before(...) runs first and returns how to undo itself if the call fails
        def keep(method, before):
            real = cls.__dict__.get(method)
            if real is None:
                return

            def wrapped(self, *a, **k):
                undo = before(self, *a)
                try:
                    return real(self, *a, **k)
                except BaseException:
                    if undo:
                        undo()
                    raise

            wrapped.__name__ = method
            setattr(cls, method, wrapped)

        def brute(self):
            return self.__dict__.get("_vizBrute")

        def unraw(at):
            def undo():
                if at == len(res["raws"]) - 1:
                    res["raws"].pop()
            return undo

        def init_static(self, a=(), *rest):
            if not (hasattr(a, "__len__") and 0 < len(a) <= _VIZ_MAX_ELEMENTS):
                return None
            self.__dict__["_vizBrute"] = _VizBrute(self, 0, len(a) - 1, list(a))
            return unraw(raw(self, name, 0, len(a) - 1, "b", [raw_text(x) for x in a]))

        def init_dynamic(self, lo=0, hi=0, *rest):
            self.__dict__["_vizBrute"] = _VizBrute(self, lo, hi)
            return None

        def assign(self, i=0, val=None, *rest):
            b, saved = brute(self), None
            if b and not b.err:
                saved = b.save()
                try:
                    b.assign(i, val)
                except Exception as e:
                    b.err = f"the check stopped: {type(e).__name__}: {e}"
            undo_raw = unraw(raw(self, name, i, i, "s", raw_text(val)))

            def undo():
                undo_raw()
                if saved is not None:
                    b.restore(saved)
            return undo

        def update(self, l=0, r=0, tag=None, *rest):
            b, saved = brute(self), None
            if b and not b.err:
                saved = b.save()
                try:
                    b.update(l, r, tag)
                except Exception as e:
                    b.err = f"the check stopped: {type(e).__name__}: {e}"
            undo_raw = unraw(raw(self, name, l, r, "u", None))

            def undo():
                undo_raw()
                if saved is not None:
                    b.restore(saved)
            return undo

        def query(self, l=0, r=0, *rest):
            b = brute(self)
            if b:
                b.query = (l, r)

            def undo():
                if b:
                    b.query = None
            return undo

        keep("__init__", init_dynamic if dynamic else init_static)
        keep("pointAssign", assign)
        keep("rangeUpdate", update)
        keep("rangeQuery", query)

        def _trace(self, nodeI, tl, tr, what):
            record(self, name, g, "s", nodeI, tl, tr, what)

        def _show(self, op):
            record(self, name, g, "o", 0, 0, 0, op)
            b = brute(self)
            if b:
                res["events"][-1]["chk"] = b.check(g.get("nodeStr", repr), str(op))

        cls._trace, cls._show = _trace, _show

    real_build_class = builtins.__build_class__

    def build_class(func, name, *bases, **kw):
        cls = real_build_class(func, name, *bases, **kw)
        if name in _VIZ_NAMES and "_trace" in cls.__dict__ and "_show" in cls.__dict__:
            install(cls, name)
        return cls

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
    saved = (sys.stdin, sys.stdout, sys.stderr, builtins.input, builtins.open, builtins.__build_class__,
             sys.setrecursionlimit, sys.getrecursionlimit(), threading.Thread, threading.stack_size)
    sys.stdin, sys.stdout, sys.stderr = inp, out, out
    builtins.input, builtins.open, builtins.__build_class__ = _input, _open, build_class
    threading.Thread, threading.stack_size = _SyncThread, (lambda *a: 0)
    real_limit(_FRAME_CAP)
    sys.setrecursionlimit = lambda n: real_limit(min(n, _FRAME_CAP))

    ns = {"__name__": "__main__", "__builtins__": builtins}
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
    except (SystemExit, _VizStop):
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
        res["error"] = "\n".join(frames + [f"{type(e).__name__}: {e}"])
    finally:
        res["ms"] = round((time.perf_counter() - t0) * 1000)
        (sys.stdin, sys.stdout, sys.stderr, builtins.input, builtins.open, builtins.__build_class__,
         sys.setrecursionlimit, limit, threading.Thread, threading.stack_size) = saved
        real_limit(limit)
    res["stdout"] = out.getvalue() + ("\n… output cut off" if out.cut else "")
    if not res["trees"] and not res["error"] and not res["stopped"]:
        res["error"] = ("No seg tree to show: the code has to use one of the generic seg trees' debug versions "
                        "(Seg, LazySeg, DynamicSeg or LazyDynamicSeg from a .debug file), and run an operation on it.")
    return json.dumps(res)
