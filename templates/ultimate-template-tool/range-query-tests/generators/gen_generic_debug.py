"""Debug versions of the generic seg trees (templates/ultimate-template-tool/generic-seg-trees/): picked on the site with a checkbox, on
top of the language and the example level.

    Generic<Name>.debug.py, Generic<Name>.debug.cpp, Generic<Name>.simple.debug.cpp, Generic<Name>.complex.debug.cpp

The functions you fill in are the normal file's, unchanged, plus how a node and a tag show in the Generic seg tree
visualizer tab. The tree is written recursively (a 4n tree, or nodes made on demand for the dynamic ones), and tells the
visualizer about every node it visits (_trace) and every operation it finishes (_show). Run on their own, those two do
nothing. Edit this script, never the generated files.

    python3 gen_generic_debug.py
"""

import os
import re

from generic_debug_parts import cpp_viz_check, CPP_DYN_WALKS, PY_DYN_WALKS, cpp_dyn, cpp_viz_static, py_dyn

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "generic-seg-trees")

# the two hooks the visualizer listens to (Python: it swaps these methods for its own while your code runs)
PY_HOOKS = """    # The Generic seg tree visualizer tab listens to these two: every node a call visits, and the tree after each
    # operation. On their own they do nothing
    def _trace(self, nodeI, tl, tr, what):
        pass

    def _show(self, op):
        pass
"""


def cpp_hooks(idx, name):
    """C++: the visualizer compiles with SEG_VIZ and its own segVizStep / segVizOp; without it these do nothing"""
    # the size the visualizer checks before drawing (elements, or nodes made for the dynamic trees)
    size = "(long long)t.size() - 1" if "Dynamic" in name else "n"
    return f"""    // The Generic seg tree visualizer tab listens to these two (it compiles with SEG_VIZ): every node a call visits, and
    // the tree after each operation. On their own they do nothing
    void _trace([[maybe_unused]] int nodeI, [[maybe_unused]] {idx} tl, [[maybe_unused]] {idx} tr, [[maybe_unused]] const string& what) {{
#ifdef SEG_VIZ
        segVizStep(this, "{name}", {size}, nodeI, tl, tr, what, [&] {{ return _vizTree(); }});
#endif
    }}

    void _show([[maybe_unused]] const string& op) {{
#ifdef SEG_VIZ
        segVizOp(this, "{name}", {size}, op, [&] {{ return _vizTree(); }}, [&] {{ return _vizCheck(); }});
#endif
    }}
""" + cpp_viz_check(name)

PY_SEG = '''class Seg:
    def __init__(self, a, leaf, combine):
        self.n = n = len(a)
        self.leaf, self.combine = leaf, combine
        self.tree = [None] * (4 * n)
        if n:
            self._build(1, 0, n - 1, a)
        self._show("build")

    def _build(self, nodeI, tl, tr, a):
        if tl == tr:
            self.tree[nodeI] = self.leaf(a[tl], tl)
            return
        tm = (tl + tr) // 2
        self._build(2 * nodeI, tl, tm, a)
        self._build(2 * nodeI + 1, tm + 1, tr, a)
        self._pull(nodeI)

    def _pull(self, nodeI):
        self.tree[nodeI] = self.combine(self.tree[2 * nodeI], self.tree[2 * nodeI + 1])

HOOKS
    def _pointGet(self, nodeI, tl, tr, i):
        self._trace(nodeI, tl, tr, "pointGet: visiting")
        if tl == tr:
            return self.tree[nodeI]
        tm = (tl + tr) // 2
        if i <= tm:
            return self._pointGet(2 * nodeI, tl, tm, i)
        return self._pointGet(2 * nodeI + 1, tm + 1, tr, i)

    def _pointAssign(self, nodeI, tl, tr, i, val):
        self._trace(nodeI, tl, tr, "pointAssign: visiting")
        if tl == tr:
            self.tree[nodeI] = self.leaf(val, i)
            self._trace(nodeI, tl, tr, f"leaf is now {nodeStr(self.tree[nodeI])}")
            return
        tm = (tl + tr) // 2
        if i <= tm:
            self._pointAssign(2 * nodeI, tl, tm, i, val)
        else:
            self._pointAssign(2 * nodeI + 1, tm + 1, tr, i, val)
        self._pull(nodeI)
        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.tree[nodeI])}")

    def _rangeQuery(self, nodeI, tl, tr, l, r):
        if l <= tl and tr <= r:
            self._trace(nodeI, tl, tr, f"fully inside: use {nodeStr(self.tree[nodeI])}")
            return self.tree[nodeI]
        tm = (tl + tr) // 2
        if r <= tm:
            self._trace(nodeI, tl, tr, "only the left child overlaps")
            return self._rangeQuery(2 * nodeI, tl, tm, l, r)
        if l > tm:
            self._trace(nodeI, tl, tr, "only the right child overlaps")
            return self._rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r)
        self._trace(nodeI, tl, tr, "splits into both children")
        leftResult = self._rangeQuery(2 * nodeI, tl, tm, l, r)
        rightResult = self._rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r)
        res = self.combine(leftResult, rightResult)
        self._trace(nodeI, tl, tr, f"combined {nodeStr(leftResult)} and {nodeStr(rightResult)} into {nodeStr(res)}")
        return res

    # how many elements
    def size(self):
        return self.n

    # the node of a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError("pointGet: needs 0 <= i < n")
        res = self._pointGet(1, 0, self.n - 1, i)
        self._show(f"pointGet({i}) -> {nodeStr(res)}")
        return res

    # a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError("pointAssign: needs 0 <= i < n")
        self._pointAssign(1, 0, self.n - 1, i, val)
        self._show(f"pointAssign({i}, {val})")

    # the node of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeQuery: needs 0 <= l <= r < n")
        res = self._rangeQuery(1, 0, self.n - 1, l, r)
        self._show(f"rangeQuery({l}, {r}) -> {nodeStr(res)}")
        return res

    # the node of the whole array; needs n >= 1, else IndexError
    def rangeQueryAll(self):
        if self.n == 0:
            raise IndexError("rangeQueryAll: needs n >= 1")
        return self.tree[1]

    # every element's node, left to right: [pointGet(0), ..., pointGet(n - 1)]; O(N), where n pointGets cost N log N
    def getAll(self):
        res = []

        def walk(nodeI, tl, tr):
            if tl == tr:
                res.append(self.tree[nodeI])
            else:
                tm = (tl + tr) // 2
                walk(2 * nodeI, tl, tm)
                walk(2 * nodeI + 1, tm + 1, tr)

        if self.n:
            walk(1, 0, self.n - 1)
        self._show(f"getAll() -> {len(res)} nodes")
        return res
'''

PY_LAZY = '''class LazySeg:
    _NO_TAG = object()  # a pending-tag slot with nothing pending (so any tag value works, None too)

    def __init__(self, a, leaf, combine, apply, compose):
        self.n = n = len(a)
        self.leaf, self.combine, self.apply, self.compose = leaf, combine, apply, compose
        self.tree = [None] * (4 * n)
        self.lazy = [LazySeg._NO_TAG] * (4 * n)  # lazy[nodeI]: the tag pending for nodeI's children
        if n:
            self._build(1, 0, n - 1, a)
        self._show("build")

    def _build(self, nodeI, tl, tr, a):
        if tl == tr:
            self.tree[nodeI] = self.leaf(a[tl], tl)
            return
        tm = (tl + tr) // 2
        self._build(2 * nodeI, tl, tm, a)
        self._build(2 * nodeI + 1, tm + 1, tr, a)
        self._pull(nodeI)

    def _pull(self, nodeI):
        self.tree[nodeI] = self.combine(self.tree[2 * nodeI], self.tree[2 * nodeI + 1])

    # the tag reaches this node now, and is remembered for its children
    def _applyTag(self, nodeI, tl, tr, tag):
        self.tree[nodeI] = self.apply(self.tree[nodeI], tag)
        if tl < tr:
            old = self.lazy[nodeI]
            self.lazy[nodeI] = tag if old is LazySeg._NO_TAG else self.compose(old, tag)
        self._trace(nodeI, tl, tr, f"applied tag {tagStr(tag)}: node is now {nodeStr(self.tree[nodeI])}")

    def _pushDown(self, nodeI, tl, tr):
        tag = self.lazy[nodeI]
        if tag is LazySeg._NO_TAG:
            return
        self.lazy[nodeI] = LazySeg._NO_TAG  # (cleared first, so the step below already shows it gone)
        self._trace(nodeI, tl, tr, f"pushing tag {tagStr(tag)} down")
        tm = (tl + tr) // 2
        self._applyTag(2 * nodeI, tl, tm, tag)
        self._applyTag(2 * nodeI + 1, tm + 1, tr, tag)

HOOKS
    def _pointGet(self, nodeI, tl, tr, i):
        self._trace(nodeI, tl, tr, "pointGet: visiting")
        if tl == tr:
            return self.tree[nodeI]
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if i <= tm:
            return self._pointGet(2 * nodeI, tl, tm, i)
        return self._pointGet(2 * nodeI + 1, tm + 1, tr, i)

    def _pointAssign(self, nodeI, tl, tr, i, val):
        self._trace(nodeI, tl, tr, "pointAssign: visiting")
        if tl == tr:
            self.tree[nodeI] = self.leaf(val, i)
            self._trace(nodeI, tl, tr, f"leaf is now {nodeStr(self.tree[nodeI])}")
            return
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if i <= tm:
            self._pointAssign(2 * nodeI, tl, tm, i, val)
        else:
            self._pointAssign(2 * nodeI + 1, tm + 1, tr, i, val)
        self._pull(nodeI)
        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.tree[nodeI])}")

    def _rangeQuery(self, nodeI, tl, tr, l, r):
        if l <= tl and tr <= r:
            self._trace(nodeI, tl, tr, f"fully inside: use {nodeStr(self.tree[nodeI])}")
            return self.tree[nodeI]
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if r <= tm:
            self._trace(nodeI, tl, tr, "only the left child overlaps")
            return self._rangeQuery(2 * nodeI, tl, tm, l, r)
        if l > tm:
            self._trace(nodeI, tl, tr, "only the right child overlaps")
            return self._rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r)
        self._trace(nodeI, tl, tr, "splits into both children")
        leftResult = self._rangeQuery(2 * nodeI, tl, tm, l, r)
        rightResult = self._rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r)
        res = self.combine(leftResult, rightResult)
        self._trace(nodeI, tl, tr, f"combined {nodeStr(leftResult)} and {nodeStr(rightResult)} into {nodeStr(res)}")
        return res

    def _rangeUpdate(self, nodeI, tl, tr, l, r, tag):
        if r < tl or l > tr:
            return
        if l <= tl and tr <= r:
            self._trace(nodeI, tl, tr, "fully inside")
            self._applyTag(nodeI, tl, tr, tag)
            return
        tm = (tl + tr) // 2
        self._trace(nodeI, tl, tr, "partly inside: down into " + ("both children" if l <= tm < r else "the left child" if r <= tm else "the right child"))
        self._pushDown(nodeI, tl, tr)
        self._rangeUpdate(2 * nodeI, tl, tm, l, r, tag)
        self._rangeUpdate(2 * nodeI + 1, tm + 1, tr, l, r, tag)
        self._pull(nodeI)
        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.tree[nodeI])}")

    # how many elements
    def size(self):
        return self.n

    # the node of a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError("pointGet: needs 0 <= i < n")
        res = self._pointGet(1, 0, self.n - 1, i)
        self._show(f"pointGet({i}) -> {nodeStr(res)}")
        return res

    # a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError("pointAssign: needs 0 <= i < n")
        self._pointAssign(1, 0, self.n - 1, i, val)
        self._show(f"pointAssign({i}, {val})")

    # the node of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeQuery: needs 0 <= l <= r < n")
        res = self._rangeQuery(1, 0, self.n - 1, l, r)
        self._show(f"rangeQuery({l}, {r}) -> {nodeStr(res)}")
        return res

    # the node of the whole array; needs n >= 1, else IndexError
    def rangeQueryAll(self):
        if self.n == 0:
            raise IndexError("rangeQueryAll: needs n >= 1")
        return self.tree[1]

    # every element's node, left to right: [pointGet(0), ..., pointGet(n - 1)]; O(N), where n pointGets cost N log N.
    # Pushes every pending tag down to the leaves first
    def getAll(self):
        res = []

        def walk(nodeI, tl, tr):
            if tl == tr:
                res.append(self.tree[nodeI])
            else:
                self._pushDown(nodeI, tl, tr)
                tm = (tl + tr) // 2
                walk(2 * nodeI, tl, tm)
                walk(2 * nodeI + 1, tm + 1, tr)

        if self.n:
            walk(1, 0, self.n - 1)
        self._show(f"getAll() -> {len(res)} nodes")
        return res

    # tag applied to every element of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeUpdate(self, l, r, tag):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeUpdate: needs 0 <= l <= r < n")
        self._rangeUpdate(1, 0, self.n - 1, l, r, tag)
        self._show(f"rangeUpdate({l}, {r}, {tagStr(tag)})")
'''


def cpp_tree(lazy):
    """The recursive tree, in C++: the Python one above, method for method."""
    name = "LazySeg" if lazy else "Seg"
    fields = """    int n;
    vector<Node> tree;
""" + ("""    vector<Tag> lazy;
    vector<char> tagged;  // tagged[nodeI]: lazy[nodeI] is pending for nodeI's children
""" if lazy else "")
    ctor = f"""    {name}(const vector<RawVal>& a) : n(a.size()) {{
        tree.assign(4 * max(n, 1), Node());
""" + ("""        lazy.assign(4 * max(n, 1), Tag());
        tagged.assign(4 * max(n, 1), 0);
""" if lazy else "") + """        if (n) _build(1, 0, n - 1, a);
#ifdef SEG_VIZ
        segVizRawBuild(this, a);  // (the visualizer keeps the raw values and its brute-force copy; nothing without SEG_VIZ)
        _vizBrute.initValues(a);
#endif
        _show("build");
    }
"""
    tags = """    // the tag reaches this node now, and is remembered for its children
    void _applyTag(int nodeI, int tl, int tr, const Tag& tag) {
        tree[nodeI] = apply(tree[nodeI], tag);
        if (tl < tr) {
            if (tagged[nodeI]) lazy[nodeI] = compose(lazy[nodeI], tag);
            else lazy[nodeI] = tag, tagged[nodeI] = 1;
        }
        _trace(nodeI, tl, tr, "applied tag " + tagStr(tag) + ": node is now " + nodeStr(tree[nodeI]));
    }

    void _pushDown(int nodeI, int tl, int tr) {
        if (!tagged[nodeI]) return;
        Tag tag = lazy[nodeI];
        tagged[nodeI] = 0;  // (cleared first, so the step below already shows it gone)
        _trace(nodeI, tl, tr, "pushing tag " + tagStr(tag) + " down");
        int tm = (tl + tr) / 2;
        _applyTag(2 * nodeI, tl, tm, tag);
        _applyTag(2 * nodeI + 1, tm + 1, tr, tag);
    }

""" if lazy else ""
    show = cpp_hooks("int", name) + "\n" + cpp_viz_static(lazy)
    push = "        _pushDown(nodeI, tl, tr);\n" if lazy else ""
    body = """    void _build(int nodeI, int tl, int tr, const vector<RawVal>& a) {
        if (tl == tr) {
            tree[nodeI] = leaf(a[tl], tl);
            return;
        }
        int tm = (tl + tr) / 2;
        _build(2 * nodeI, tl, tm, a);
        _build(2 * nodeI + 1, tm + 1, tr, a);
        _pull(nodeI);
    }

    void _pull(int nodeI) {
        tree[nodeI] = combine(tree[2 * nodeI], tree[2 * nodeI + 1]);
    }

""" + tags + show + """    Node _pointGet(int nodeI, int tl, int tr, int i) {
        _trace(nodeI, tl, tr, "pointGet: visiting");
        if (tl == tr) return tree[nodeI];
""" + push + """        int tm = (tl + tr) / 2;
        if (i <= tm) return _pointGet(2 * nodeI, tl, tm, i);
        return _pointGet(2 * nodeI + 1, tm + 1, tr, i);
    }

    void _pointAssign(int nodeI, int tl, int tr, int i, const RawVal& val) {
        _trace(nodeI, tl, tr, "pointAssign: visiting");
        if (tl == tr) {
            tree[nodeI] = leaf(val, i);
            _trace(nodeI, tl, tr, "leaf is now " + nodeStr(tree[nodeI]));
            return;
        }
""" + push + """        int tm = (tl + tr) / 2;
        if (i <= tm) _pointAssign(2 * nodeI, tl, tm, i, val);
        else _pointAssign(2 * nodeI + 1, tm + 1, tr, i, val);
        _pull(nodeI);
        _trace(nodeI, tl, tr, "pulled: " + nodeStr(tree[nodeI]));
    }

    Node _rangeQuery(int nodeI, int tl, int tr, int l, int r) {
        if (l <= tl && tr <= r) {
            _trace(nodeI, tl, tr, "fully inside: use " + nodeStr(tree[nodeI]));
            return tree[nodeI];
        }
""" + push + """        int tm = (tl + tr) / 2;
        if (r <= tm) {
            _trace(nodeI, tl, tr, "only the left child overlaps");
            return _rangeQuery(2 * nodeI, tl, tm, l, r);
        }
        if (l > tm) {
            _trace(nodeI, tl, tr, "only the right child overlaps");
            return _rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r);
        }
        _trace(nodeI, tl, tr, "splits into both children");
        Node leftResult = _rangeQuery(2 * nodeI, tl, tm, l, r);
        Node rightResult = _rangeQuery(2 * nodeI + 1, tm + 1, tr, l, r);
        Node res = combine(leftResult, rightResult);
        _trace(nodeI, tl, tr, "combined " + nodeStr(leftResult) + " and " + nodeStr(rightResult) + " into " + nodeStr(res));
        return res;
    }

""" + ("""    void _rangeUpdate(int nodeI, int tl, int tr, int l, int r, const Tag& tag) {
        if (r < tl || l > tr) return;
        if (l <= tl && tr <= r) {
            _trace(nodeI, tl, tr, "fully inside");
            _applyTag(nodeI, tl, tr, tag);
            return;
        }
        int tm = (tl + tr) / 2;
        _trace(nodeI, tl, tr, string("partly inside: down into ") + (l <= tm && tm < r ? "both children" : r <= tm ? "the left child" : "the right child"));
        _pushDown(nodeI, tl, tr);
        _rangeUpdate(2 * nodeI, tl, tm, l, r, tag);
        _rangeUpdate(2 * nodeI + 1, tm + 1, tr, l, r, tag);
        _pull(nodeI);
        _trace(nodeI, tl, tr, "pulled: " + nodeStr(tree[nodeI]));
    }

""" if lazy else "")
    public = """    // how many elements
    int size() { return n; }

    // the Node of a[i]; needs 0 <= i < n, else out_of_range
    Node pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        Node res = _pointGet(1, 0, n - 1, i);
        _show("pointGet(" + to_string(i) + ") -> " + nodeStr(res));
        return res;
    }

    // a[i] = val; needs 0 <= i < n, else out_of_range
    void pointAssign(int i, const RawVal& val) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
#ifdef SEG_VIZ
        segVizRawSet(this, i, val);  // (the visualizer keeps the raw values and its brute-force copy; nothing without SEG_VIZ)
        _vizBrute.assign(i, val);
#endif
        _pointAssign(1, 0, n - 1, i, val);
        _show("pointAssign(" + to_string(i) + ") -> " + nodeStr(leaf(val, i)));
    }

    // the Node of a[l..r]; needs 0 <= l <= r < n, else out_of_range
    Node rangeQuery(int l, int r) {
        if (l < 0 || r >= n || l > r) throw out_of_range("rangeQuery: needs 0 <= l <= r < n");
        Node res = _rangeQuery(1, 0, n - 1, l, r);
#ifdef SEG_VIZ
        _vizBrute.query(l, r, nodeStr(res));
#endif
        _show("rangeQuery(" + to_string(l) + ", " + to_string(r) + ") -> " + nodeStr(res));
        return res;
    }

    // the Node of the whole array; needs n >= 1, else out_of_range
    Node rangeQueryAll() {
        if (n == 0) throw out_of_range("rangeQueryAll: needs n >= 1");
        return tree[1];
    }

    // every element's Node, left to right: {pointGet(0), ..., pointGet(n - 1)}; O(N), where n pointGets cost N log N""" + (""".
    // Pushes every pending tag down to the leaves first""" if lazy else "") + """
    vector<Node> getAll() {
        vector<Node> res;
        auto walk = [&](auto&& self, int nodeI, int tl, int tr) -> void {
            if (tl == tr) return void(res.push_back(tree[nodeI]));
""" + ("""            _pushDown(nodeI, tl, tr);
""" if lazy else "") + """            int tm = (tl + tr) / 2;
            self(self, 2 * nodeI, tl, tm);
            self(self, 2 * nodeI + 1, tm + 1, tr);
        };
        if (n) walk(walk, 1, 0, n - 1);
        _show("getAll() -> " + to_string(res.size()) + " nodes");
        return res;
    }
""" + ("""
    // tag applied to every element of a[l..r]; needs 0 <= l <= r < n, else out_of_range
    void rangeUpdate(int l, int r, const Tag& tag) {
        if (l < 0 || r >= n || l > r) throw out_of_range("rangeUpdate: needs 0 <= l <= r < n");
#ifdef SEG_VIZ
        segVizRawUnknown(this, l, r);  // (the visualizer keeps the raw values and its brute-force copy; nothing without SEG_VIZ)
        _vizBrute.update(l, r, tag);
#endif
        _rangeUpdate(1, 0, n - 1, l, r, tag);
        _show("rangeUpdate(" + to_string(l) + ", " + to_string(r) + ", " + tagStr(tag) + ")");
    }
""" if lazy else "")
    return f"struct {name} {{\n{fields}\n{ctor}\n{body}{public}}};\n"


# how to print a node / a tag, per example level (the commented lines show what to fill in, like the other stubs)
STR_STUBS = {
    "simple": ('    return to_string(node);\n', '    return to_string(tag);\n'),
    "": ('    // return "tot=" + to_string(node.tot) + " mn=" + to_string(node.mn);\n    return "?";\n',
         '    // return "add=" + to_string(tag.add);\n    return "?";\n'),
    "complex": ('    // string res = "len=" + to_string(node.len) + " letters:";\n'
                '    // for (int c = 0; c < 26; c++) if (node.cnt[c])\n'
                '    //     res += " " + string(1, char(\'a\' + c)) + "=" + to_string(node.cnt[c]);\n'
                '    // return res;\n    return "?";\n',
                '    // return "assign=" + to_string(tag.assign) + " letter=" + string(1, tag.letter) + " shift=" + to_string(tag.shift);\n    return "?";\n'),
}


def str_stubs(level, lazy):
    node, tag = STR_STUBS[level]
    if level == "complex" and not lazy:  # (the plain tree's example has no len field)
        node = node.replace('"len=" + to_string(node.len) + " letters:"', '"letters:"')
    out = "// how a node shows in the Generic seg tree visualizer tab\nstring nodeStr(const Node& node) {\n" + node + "}\n\n"
    if lazy:
        out += "// how a tag shows in the Generic seg tree visualizer tab\nstring tagStr(const Tag& tag) {\n" + tag + "}\n\n"
    return out


# ---- the walks (firstFailRight / firstFailLeft), when the normal file has them: its doc, then the recursive code


def walk_doc(text, lang):
    """the normal file's walks doc (start marker through the examples), or None when it has no walks"""
    mark = "#" if lang == "py" else "//"
    start = f"    {mark} ---- walks"
    if start not in text:
        return None
    a = text.index(start)
    b = text.index(f"    {mark} the first i >= l where ok(rangeQuery(l, i), x) is false", a)
    return text[a:b]


PY_WALKS = """    # the first i >= l where ok(rangeQuery(l, i), x) is false, or n; needs 0 <= l < n, else IndexError
    def firstFailRight(self, l, x):
        if not 0 <= l < self.n:
            raise IndexError("firstFailRight: needs 0 <= l < n")
        self._acc = None  # the Node of everything absorbed so far, a[l..]; None until the first piece
        res = self._firstFailRight(1, 0, self.n - 1, l, x)
        self._show(f"firstFailRight({l}) -> {res}")
        return res

    # the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < n, else IndexError
    def firstFailLeft(self, r, x):
        if not 0 <= r < self.n:
            raise IndexError("firstFailLeft: needs 0 <= r < n")
        self._acc = None  # the Node of everything absorbed so far, a[..r]; None until the first piece
        res = self._firstFailLeft(1, 0, self.n - 1, r, x)
        self._show(f"firstFailLeft({r}) -> {res}")
        return res

    def _firstFailRight(self, nodeI, tl, tr, l, x):
        if tr < l:
            self._trace(nodeI, tl, tr, "all of it before l: skip")
            return self.n
        if l <= tl:
            node = self.tree[nodeI]
            cand = node if self._acc is None else self.combine(self._acc, node)
            if ok(cand, x):
                self._acc = cand
                self._trace(nodeI, tl, tr, f"ok holds on {nodeStr(cand)}: absorb all of it")
                return self.n
            if tl == tr:
                self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: the answer is {tl}")
                return tl
            self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: look inside, the left half first")
        else:
            self._trace(nodeI, tl, tr, "cut by l: look inside, the left half first")
PUSH        tm = (tl + tr) // 2
        i = self._firstFailRight(2 * nodeI, tl, tm, l, x)
        return i if i < self.n else self._firstFailRight(2 * nodeI + 1, tm + 1, tr, l, x)

    def _firstFailLeft(self, nodeI, tl, tr, r, x):
        if tl > r:
            self._trace(nodeI, tl, tr, "all of it past r: skip")
            return -1
        if tr <= r:
            node = self.tree[nodeI]
            cand = node if self._acc is None else self.combine(node, self._acc)
            if ok(cand, x):
                self._acc = cand
                self._trace(nodeI, tl, tr, f"ok holds on {nodeStr(cand)}: absorb all of it")
                return -1
            if tl == tr:
                self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: the answer is {tl}")
                return tl
            self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: look inside, the right half first")
        else:
            self._trace(nodeI, tl, tr, "cut by r: look inside, the right half first")
PUSH        tm = (tl + tr) // 2
        i = self._firstFailLeft(2 * nodeI + 1, tm + 1, tr, r, x)
        return i if i >= 0 else self._firstFailLeft(2 * nodeI, tl, tm, r, x)
"""

CPP_WALKS = """    // the first i >= l where ok(rangeQuery(l, i), x) is false, or n; needs 0 <= l < n, else out_of_range
    int firstFailRight(int l, const OkArg& x) {
        if (l < 0 || l >= n) throw out_of_range("firstFailRight: needs 0 <= l < n");
        Node acc;  // the Node of everything absorbed so far, a[l..] (got: there is some yet)
        bool got = false;
        int res = _firstFailRight(1, 0, n - 1, l, x, acc, got);
        _show("firstFailRight(" + to_string(l) + ") -> " + to_string(res));
        return res;
    }

    // the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < n, else out_of_range
    int firstFailLeft(int r, const OkArg& x) {
        if (r < 0 || r >= n) throw out_of_range("firstFailLeft: needs 0 <= r < n");
        Node acc;  // the Node of everything absorbed so far, a[..r] (got: there is some yet)
        bool got = false;
        int res = _firstFailLeft(1, 0, n - 1, r, x, acc, got);
        _show("firstFailLeft(" + to_string(r) + ") -> " + to_string(res));
        return res;
    }

    int _firstFailRight(int nodeI, int tl, int tr, int l, const OkArg& x, Node& acc, bool& got) {
        if (tr < l) {
            _trace(nodeI, tl, tr, "all of it before l: skip");
            return n;
        }
        if (l <= tl) {
            Node cand = got ? combine(acc, tree[nodeI]) : tree[nodeI];
            if (ok(cand, x)) {
                acc = cand, got = true;
                _trace(nodeI, tl, tr, "ok holds on " + nodeStr(cand) + ": absorb all of it");
                return n;
            }
            if (tl == tr) {
                _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": the answer is " + to_string(tl));
                return tl;
            }
            _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": look inside, the left half first");
        } else {
            _trace(nodeI, tl, tr, "cut by l: look inside, the left half first");
        }
PUSH        int tm = (tl + tr) / 2;
        int i = _firstFailRight(2 * nodeI, tl, tm, l, x, acc, got);
        return i < n ? i : _firstFailRight(2 * nodeI + 1, tm + 1, tr, l, x, acc, got);
    }

    int _firstFailLeft(int nodeI, int tl, int tr, int r, const OkArg& x, Node& acc, bool& got) {
        if (tl > r) {
            _trace(nodeI, tl, tr, "all of it past r: skip");
            return -1;
        }
        if (tr <= r) {
            Node cand = got ? combine(tree[nodeI], acc) : tree[nodeI];
            if (ok(cand, x)) {
                acc = cand, got = true;
                _trace(nodeI, tl, tr, "ok holds on " + nodeStr(cand) + ": absorb all of it");
                return -1;
            }
            if (tl == tr) {
                _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": the answer is " + to_string(tl));
                return tl;
            }
            _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": look inside, the right half first");
        } else {
            _trace(nodeI, tl, tr, "cut by r: look inside, the right half first");
        }
PUSH        int tm = (tl + tr) / 2;
        int i = _firstFailLeft(2 * nodeI + 1, tm + 1, tr, r, x, acc, got);
        return i >= 0 ? i : _firstFailLeft(2 * nodeI, tl, tm, r, x, acc, got);
    }
"""


def with_walks(tree, source, lang, lazy, dyn=False):
    """the debug tree with the walks added at its end (between the same markers as the normal file's), if it has them"""
    doc = walk_doc(source, lang)
    if doc is None:
        return tree
    if lang == "py":
        code = (PY_DYN_WALKS if dyn else PY_WALKS).replace("PUSH", "        self._pushDown(nodeI, tl, tr)\n" if lazy else "")
        return tree.rstrip("\n") + "\n\n" + doc + code + "    # ---- end of walks ----\n"
    code = (CPP_DYN_WALKS if dyn else CPP_WALKS).replace("PUSH", "        _pushDown(nodeI, tl, tr);\n" if lazy else "")
    end = tree.rindex("};")
    return tree[:end] + "\n" + doc + code + "    // ---- end of walks ----\n" + tree[end:]


def main():
    n = 0
    for stem, marker in (("GenericSeg", "Seg"), ("GenericLazySeg", "LazySeg"), ("GenericDynamicSeg", "DynamicSeg"),
                         ("GenericLazyDynamicSeg", "LazyDynamicSeg")):
        lazy = "Lazy" in stem
        dyn = "Dynamic" in stem
        text = open(os.path.join(DIR, stem + ".py")).read()
        a = text.index(f"class {marker}:")
        head = text[:a].replace(f"generic-seg-trees/{stem}.py", f"generic-seg-trees/{stem}.debug.py")
        first = head.index("def leaf(")
        strs = ('# how a node shows in the Generic seg tree visualizer tab\ndef nodeStr(node: Node) -> str:\n    # return f"tot={node[0]} mn={node[1]}"\n    return str(node)\n\n\n' +
                ('# how a tag shows in the Generic seg tree visualizer tab\ndef tagStr(tag: Tag) -> str:\n    # return f"add={tag}"\n    return str(tag)\n\n\n' if lazy else ""))
        head = head[:first] + strs + head[first:]
        tree = py_dyn(lazy, PY_HOOKS) if dyn else (PY_LAZY if lazy else PY_SEG).replace("HOOKS", PY_HOOKS)
        open(os.path.join(DIR, stem + ".debug.py"), "w").write(head + with_walks(tree, text, "py", lazy, dyn))
        n += 1
        for level, dot in (("", ""), ("simple", ".simple"), ("complex", ".complex")):
            text = open(os.path.join(DIR, f"{stem}{dot}.cpp")).read()
            a = text.index(f"struct {marker} {{")
            head = text[:a].replace(f"generic-seg-trees/{stem}{dot}.cpp", f"generic-seg-trees/{stem}{dot}.debug.cpp")
            first = head.index("Node leaf(")
            tree = cpp_dyn(lazy, cpp_hooks("long long", marker)) if dyn else cpp_tree(lazy)
            full = head[:first] + str_stubs(level, lazy) + head[first:] + with_walks(tree, text, "cpp", lazy, dyn)
            open(os.path.join(DIR, f"{stem}{dot}.debug.cpp"), "w").write(full)
            n += 1
    print("wrote", n, "files")


if __name__ == "__main__":
    main()
