"""Pieces of the generic seg trees' debug versions, used by gen_generic_debug.py: the C++ code that hands the tree to the
Generic seg tree visualizer tab, and the dynamic trees (indices lo..hi, nodes made on demand) in both languages.
Edit here, never the generated files."""


def _q(text):
    """a C++ string expression for the JSON key text"""
    return text


def cpp_viz_static(lazy):
    """_vizTree for the 4n trees: the tree as JSON, for the visualizer (only compiled with SEG_VIZ)"""
    tag = '(!isLeaf && tagged[nodeI] ? segVizQ(tagStr(lazy[nodeI])) : string("null"))' if lazy else 'string("null")'
    out = [
        "#ifdef SEG_VIZ",
        "    // the tree as the visualizer draws it: every node as [id, tl, tr, its Node, its pending tag or null, left id, right id]",
        "    // (0: none), and each element's real Node as [i, i, Node]" + (", every pending tag above it applied" if lazy else ""),
        "    string _vizTree() {",
        "        string nodes, elems;",
    ]
    if lazy:
        out.append("        vector<Tag> above;  // every tag waiting over the node being walked, oldest last")
    out += [
        "        auto walk = [&](auto&& self, int nodeI, int tl, int tr) -> void {",
        "            bool isLeaf = tl == tr;",
        '            nodes += string(nodes.empty() ? "" : ",") + "[" + to_string(nodeI) + "," + segVizQ(to_string(tl)) + "," + segVizQ(to_string(tr)) + "," +',
        f'                     segVizQ(nodeStr(tree[nodeI])) + "," + {tag} + "," +',
        '                     (isLeaf ? string("0,0") : to_string(2 * nodeI) + "," + to_string(2 * nodeI + 1)) + "]";',
        "            if (isLeaf) {",
        "                Node node = tree[nodeI];",
    ]
    if lazy:
        out.append("                for (int j = (int)above.size() - 1; j >= 0; j--) node = ::apply(node, above[j]);")
    out += [
        '                elems += string(elems.empty() ? "" : ",") + "[" + segVizQ(to_string(tl)) + "," + segVizQ(to_string(tl)) + "," + segVizQ(nodeStr(node)) + "]";',
        "                return;",
        "            }",
    ]
    if lazy:
        out.append("            if (tagged[nodeI]) above.push_back(lazy[nodeI]);")
    out += [
        "            int tm = (tl + tr) / 2;",
        "            self(self, 2 * nodeI, tl, tm);",
        "            self(self, 2 * nodeI + 1, tm + 1, tr);",
    ]
    if lazy:
        out.append("            if (tagged[nodeI]) above.pop_back();")
    out += [
        "        };",
        "        if (n) walk(walk, 1, 0, n - 1);",
        '        return "{\\"nodes\\":[" + nodes + "],\\"elems\\":[" + elems + "]}";',
        "    }",
        "#endif",
        "",
    ]
    return "\n".join(out) + "\n"


def cpp_viz_check(name):
    """the visualizer's brute-force check (segviz.hpp's SegVizBrute), only compiled with SEG_VIZ: the copy, and _vizCheck,
    which compares every node with it after an operation (the tags still waiting in its ancestors applied first)"""
    lazy, dyn = "Lazy" in name, "Dynamic" in name
    idx = "long long" if dyn else "int"
    fns = ["[](const RawVal& v, long long i) { return leaf(v, i); }", "[](const Node& a, const Node& b) { return combine(a, b); }"]
    fns.append("[](long long l, long long r) { return blank(l, r); }" if dyn else "nullptr")
    if lazy:
        fns += ["[](const Node& x, const Tag& tag) { return ::apply(x, tag); }", "[](const Tag& a, const Tag& b) { return compose(a, b); }"]
    o = ["#ifdef SEG_VIZ",
         "    // the visualizer's brute-force check: a plain copy of the array, every operation replayed on it with your functions",
         f"    SegVizBrute<RawVal, Node{', Tag' if lazy else ''}> _vizBrute{{",
         *[f"        {f}{',' if k < len(fns) - 1 else '};'}" for k, f in enumerate(fns)],
         "",
         "    // after an operation: every node against the copy, as JSON (segVizCheckJson); empty when there is no copy",
         "    string _vizCheck() {",
         '        if (!_vizBrute.on) return "";',
         "        long long checked = 0;",
         "        int nBad = 0;",
         "        string bad;"]
    if lazy:
        o.append("        vector<const Tag*> above;  // the tags waiting over the node being walked, oldest last")
    o.append(f"        auto walk = [&](auto&& self, int nodeI, {idx} tl, {idx} tr) -> void {{")
    if dyn:
        o.append("            if (!nodeI) return;")
    o.append(f"            Node node = {'t' if dyn else 'tree'}[nodeI];")
    if lazy:
        o.append("            for (int j = (int)above.size() - 1; j >= 0; j--) node = ::apply(node, *above[j]);")
    o += ["            string want = nodeStr(_vizBrute.fold(tl, tr)), got = nodeStr(node);",
          "            checked++;",
          '            if (want != got && nBad++ < 8) bad += string(bad.empty() ? "" : ",") + "[" + to_string(nodeI) + "," + segVizQ(want) + "," + segVizQ(got) + "]";']
    if not dyn:
        o.append("            if (tl == tr) return;")
    if lazy:
        o.append(f"            if (tagged[nodeI]) above.push_back(&{'lz' if dyn else 'lazy'}[nodeI]);")
    if dyn:
        o += ["            long long tm = _mid(tl, tr);", "            self(self, L[nodeI], tl, tm);", "            self(self, R[nodeI], tm + 1, tr);"]
    else:
        o += ["            int tm = (tl + tr) / 2;", "            self(self, 2 * nodeI, tl, tm);", "            self(self, 2 * nodeI + 1, tm + 1, tr);"]
    if lazy:
        o.append("            if (tagged[nodeI]) above.pop_back();")
    o.append("        };")
    o.append("        walk(walk, 1, lo, hi);" if dyn else "        if (n) walk(walk, 1, 0, n - 1);")
    o += ["        string want = _vizBrute.queried ? nodeStr(_vizBrute.fold(_vizBrute.ql, _vizBrute.qr)) : \"\";",
          "        string json = segVizCheckJson(checked, bad, _vizBrute.queried, want, _vizBrute.qgot);",
          "        _vizBrute.queried = false;",
          "        return json;",
          "    }",
          "#endif",
          ""]
    return "\n".join(o) + "\n"


# ---------------------------------------------------------------- Python dynamic trees


def py_dyn(lazy, hooks):
    """the recursive dynamic tree in Python: the normal file's methods, written as recursion, with the visualizer hooks"""
    name = "LazyDynamicSeg" if lazy else "DynamicSeg"
    NO = f"{name}._NO_TAG"
    o = []
    add = o.append

    add(f"class {name}:")
    if lazy:
        add("    _NO_TAG = object()  # a pending-tag slot with nothing pending (so any tag value works, None too)")
        add("")
    add("    # indices lo..hi (e.g. 0..10**18, negative is fine), every element starting as blank says; needs lo <= hi")
    add(f"    def __init__(self, lo, hi, leaf, combine, blank{', apply, compose' if lazy else ''}):")
    add("        if lo > hi:")
    add(f'            raise IndexError("{name}: needs lo <= hi")')
    add("        self.lo, self.hi = lo, hi")
    if lazy:
        add("        self.leaf, self.combine, self.blank, self.apply, self.compose = leaf, combine, blank, apply, compose")
    else:
        add("        self.leaf, self.combine, self.blank = leaf, combine, blank")
    add("        # node 0 stands for every child never touched (every element there still blank); the root is node 1")
    add("        self.t, self.L, self.R = [None, blank(lo, hi)], [0, 0], [0, 0]")
    if lazy:
        add(f"        self.lz = [{NO}, {NO}]  # lz[nodeI]: the tag pending for nodeI's children")
    add('        self._show("build")')
    add("")
    add("    def _make(self, tl, tr):")
    add("        self.t.append(self.blank(tl, tr))")
    add("        self.L.append(0)")
    add("        self.R.append(0)")
    if lazy:
        add(f"        self.lz.append({NO})")
    add("        nodeI = len(self.t) - 1")
    add('        self._trace(nodeI, tl, tr, f"made: never touched before, so it starts blank, {nodeStr(self.t[nodeI])}")')
    add("        return nodeI")
    add("")
    add("    # nodeI's left (or right) child, made first if it was never touched")
    add("    def _child(self, nodeI, tl, tr, right):")
    add("        tm = (tl + tr) // 2")
    add("        if right:")
    add("            if not self.R[nodeI]:")
    add("                self.R[nodeI] = self._make(tm + 1, tr)")
    add("            return self.R[nodeI]")
    add("        if not self.L[nodeI]:")
    add("            self.L[nodeI] = self._make(tl, tm)")
    add("        return self.L[nodeI]")
    add("")
    add("    def _at(self, nodeI, tl, tr):")
    add("        return self.t[nodeI] if nodeI else self.blank(tl, tr)")
    add("")
    add("    def _pull(self, nodeI, tl, tr):")
    add("        tm = (tl + tr) // 2")
    add("        self.t[nodeI] = self.combine(self._at(self.L[nodeI], tl, tm), self._at(self.R[nodeI], tm + 1, tr))")
    add("")
    if lazy:
        add("    # the tag reaches this node now, and is remembered for its children")
        add("    def _applyTag(self, nodeI, tl, tr, tag):")
        add("        self.t[nodeI] = self.apply(self.t[nodeI], tag)")
        add("        old = self.lz[nodeI]")
        add(f"        self.lz[nodeI] = tag if old is {NO} else self.compose(old, tag)")
        add('        self._trace(nodeI, tl, tr, f"applied tag {tagStr(tag)}: node is now {nodeStr(self.t[nodeI])}")')
        add("")
        add("    # hands nodeI's pending tag to its children (making them if they were never touched)")
        add("    def _pushDown(self, nodeI, tl, tr):")
        add("        tag = self.lz[nodeI]")
        add(f"        if tag is {NO}:")
        add("            return")
        add(f"        self.lz[nodeI] = {NO}  # (cleared first, so the step below already shows it gone)")
        add('        self._trace(nodeI, tl, tr, f"pushing tag {tagStr(tag)} down")')
        add("        tm = (tl + tr) // 2")
        add("        left, right = self._child(nodeI, tl, tr, False), self._child(nodeI, tl, tr, True)")
        add("        self._applyTag(left, tl, tm, tag)")
        add("        self._applyTag(right, tm + 1, tr, tag)")
        add("")
    push = ["        self._pushDown(nodeI, tl, tr)"] if lazy else []
    add("    def _pointAssign(self, nodeI, tl, tr, i, val):")
    add('        self._trace(nodeI, tl, tr, "pointAssign: visiting")')
    add("        if tl == tr:")
    add("            self.t[nodeI] = self.leaf(val, i)")
    add('            self._trace(nodeI, tl, tr, f"leaf is now {nodeStr(self.t[nodeI])}")')
    add("            return")
    o.extend(push)
    add("        tm = (tl + tr) // 2")
    add("        if i <= tm:")
    add("            self._pointAssign(self._child(nodeI, tl, tr, False), tl, tm, i, val)")
    add("        else:")
    add("            self._pointAssign(self._child(nodeI, tl, tr, True), tm + 1, tr, i, val)")
    add("        self._pull(nodeI, tl, tr)")
    add('        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.t[nodeI])}")')
    add("")
    add("    def _query(self, nodeI, tl, tr, l, r):")
    add("        if l <= tl and tr <= r:")
    add("            node = self._at(nodeI, tl, tr)")
    add("            if nodeI:")
    add('                self._trace(nodeI, tl, tr, f"fully inside: use {nodeStr(node)}")')
    add("            return node")
    add("        if not nodeI:  # never touched: every element still blank, no node to visit")
    add("            return self.blank(max(l, tl), min(r, tr))")
    o.extend(push)
    add("        tm = (tl + tr) // 2")
    add("        if r <= tm:")
    add('            self._trace(nodeI, tl, tr, "only the left child overlaps")')
    add("            return self._query(self.L[nodeI], tl, tm, l, r)")
    add("        if l > tm:")
    add('            self._trace(nodeI, tl, tr, "only the right child overlaps")')
    add("            return self._query(self.R[nodeI], tm + 1, tr, l, r)")
    add('        self._trace(nodeI, tl, tr, "splits into both children")')
    add("        leftResult = self._query(self.L[nodeI], tl, tm, l, r)")
    add("        rightResult = self._query(self.R[nodeI], tm + 1, tr, l, r)")
    add("        res = self.combine(leftResult, rightResult)")
    add('        self._trace(nodeI, tl, tr, f"combined {nodeStr(leftResult)} and {nodeStr(rightResult)} into {nodeStr(res)}")')
    add("        return res")
    add("")
    if lazy:
        add("    def _rangeUpdate(self, nodeI, tl, tr, l, r, tag):")
        add("        if l <= tl and tr <= r:")
        add('            self._trace(nodeI, tl, tr, "fully inside")')
        add("            self._applyTag(nodeI, tl, tr, tag)")
        add("            return")
        add("        tm = (tl + tr) // 2")
        add('        self._trace(nodeI, tl, tr, "partly inside: down into " + ("both children" if l <= tm < r else "the left child" if r <= tm else "the right child"))')
        add("        self._pushDown(nodeI, tl, tr)")
        add("        if l <= tm:")
        add("            self._rangeUpdate(self._child(nodeI, tl, tr, False), tl, tm, l, r, tag)")
        add("        if r > tm:")
        add("            self._rangeUpdate(self._child(nodeI, tl, tr, True), tm + 1, tr, l, r, tag)")
        add("        self._pull(nodeI, tl, tr)")
        add('        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.t[nodeI])}")')
        add("")
    o.append(hooks.rstrip("\n"))
    add("")
    add("    # a[i] = val; needs lo <= i <= hi, else IndexError")
    add("    def pointAssign(self, i, val):")
    add("        if not self.lo <= i <= self.hi:")
    add('            raise IndexError("pointAssign: needs lo <= i <= hi")')
    add("        self._pointAssign(1, self.lo, self.hi, i, val)")
    add('        self._show(f"pointAssign({i}, {val})")')
    add("")
    add("    # the node of a[i]; needs lo <= i <= hi, else IndexError")
    add("    def pointGet(self, i):")
    add("        if not self.lo <= i <= self.hi:")
    add('            raise IndexError("pointGet: needs lo <= i <= hi")')
    add("        res = self._query(1, self.lo, self.hi, i, i)")
    add('        self._show(f"pointGet({i}) -> {nodeStr(res)}")')
    add("        return res")
    add("")
    add("    # the node of a[l..r]; needs lo <= l <= r <= hi, else IndexError")
    add("    def rangeQuery(self, l, r):")
    add("        if not self.lo <= l <= r <= self.hi:")
    add('            raise IndexError("rangeQuery: needs lo <= l <= r <= hi")')
    add("        res = self._query(1, self.lo, self.hi, l, r)")
    add('        self._show(f"rangeQuery({l}, {r}) -> {nodeStr(res)}")')
    add("        return res")
    add("")
    add("    # the node of the whole array")
    add("    def rangeQueryAll(self):")
    add("        return self.t[1]")
    add("")
    add("    # the whole array as pieces, left to right: a list of (l, r, node) covering lo..hi, where node is the node of a[l..r]")
    add("    # (what rangeQuery(l, r) returns). l == r for an element changed on its own; a longer piece is a stretch the tree")
    add("    # never split (" + ("untouched, or only ever updated as a whole" if lazy else "never touched")
        + "), so it comes out in one piece instead of element by element.")
    add("    # O(the number of nodes made), at most O(Q log U) after Q updates")
    add("    def getAllPieces(self):")
    add("        L, R = self.L, self.R")
    add("        res = []")
    add("")
    if lazy:
        add("        # g: the tags from above that were never pushed down to nodeI (carried, so reading makes no nodes)")
    add(f"        def walk(nodeI, tl, tr{', g' if lazy else ''}):")
    add("            if not nodeI or tl == tr or not (L[nodeI] or R[nodeI]):")
    add("                node = self._at(nodeI, tl, tr)")
    add(f"                res.append((tl, tr, {f'node if g is {NO} else self.apply(node, g)' if lazy else 'node'}))")
    add("                return")
    if lazy:
        add("            own = self.lz[nodeI]")
        add(f"            if own is not {NO}:")
        add(f"                g = own if g is {NO} else self.compose(own, g)")
    add("            tm = (tl + tr) // 2")
    add(f"            walk(L[nodeI], tl, tm{', g' if lazy else ''})")
    add(f"            walk(R[nodeI], tm + 1, tr{', g' if lazy else ''})")
    add("")
    add(f"        walk(1, self.lo, self.hi{', ' + NO if lazy else ''})")
    add('        self._show(f"getAllPieces() -> {len(res)} pieces")')
    add("        return res")
    if lazy:
        add("")
        add("    # tag applied to every element of a[l..r]; needs lo <= l <= r <= hi, else IndexError")
        add("    def rangeUpdate(self, l, r, tag):")
        add("        if not self.lo <= l <= r <= self.hi:")
        add('            raise IndexError("rangeUpdate: needs lo <= l <= r <= hi")')
        add("        self._rangeUpdate(1, self.lo, self.hi, l, r, tag)")
        add('        self._show(f"rangeUpdate({l}, {r}, {tagStr(tag)})")')
    return "\n".join(o) + "\n"


PY_DYN_WALKS = '''    # the first i >= l where ok(rangeQuery(l, i), x) is false, or hi + 1; needs lo <= l <= hi, else IndexError
    def firstFailRight(self, l, x):
        if not self.lo <= l <= self.hi:
            raise IndexError("firstFailRight: needs lo <= l <= hi")
        self._acc = None  # the Node of everything absorbed so far, a[l..]; None until the first piece
        res = self._firstFailRight(1, self.lo, self.hi, l, x)
        self._show(f"firstFailRight({l}) -> {res}")
        return res

    # the last i <= r where ok(rangeQuery(i, r), x) is false, or lo - 1; needs lo <= r <= hi, else IndexError
    def firstFailLeft(self, r, x):
        if not self.lo <= r <= self.hi:
            raise IndexError("firstFailLeft: needs lo <= r <= hi")
        self._acc = None  # the Node of everything absorbed so far, a[..r]; None until the first piece
        res = self._firstFailLeft(1, self.lo, self.hi, r, x)
        self._show(f"firstFailLeft({r}) -> {res}")
        return res

    # (nodeI = 0: never touched, every element there still blank)
    def _firstFailRight(self, nodeI, tl, tr, l, x):
        if tr < l:
            self._trace(nodeI, tl, tr, "all of it before l: skip")
            return self.hi + 1
        if l <= tl:
            node = self._at(nodeI, tl, tr)
            cand = node if self._acc is None else self.combine(self._acc, node)
            if ok(cand, x):
                self._acc = cand
                self._trace(nodeI, tl, tr, f"ok holds on {nodeStr(cand)}: absorb all of it")
                return self.hi + 1
            if tl == tr:
                self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: the answer is {tl}")
                return tl
            self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: look inside, the left half first")
        else:
            self._trace(nodeI, tl, tr, "cut by l: look inside, the left half first")
PUSH        tm = (tl + tr) // 2
        i = self._firstFailRight(self.L[nodeI], tl, tm, l, x)
        return i if i <= self.hi else self._firstFailRight(self.R[nodeI], tm + 1, tr, l, x)

    def _firstFailLeft(self, nodeI, tl, tr, r, x):
        if tl > r:
            self._trace(nodeI, tl, tr, "all of it past r: skip")
            return self.lo - 1
        if tr <= r:
            node = self._at(nodeI, tl, tr)
            cand = node if self._acc is None else self.combine(node, self._acc)
            if ok(cand, x):
                self._acc = cand
                self._trace(nodeI, tl, tr, f"ok holds on {nodeStr(cand)}: absorb all of it")
                return self.lo - 1
            if tl == tr:
                self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: the answer is {tl}")
                return tl
            self._trace(nodeI, tl, tr, f"ok fails on {nodeStr(cand)}: look inside, the right half first")
        else:
            self._trace(nodeI, tl, tr, "cut by r: look inside, the right half first")
PUSH        tm = (tl + tr) // 2
        i = self._firstFailLeft(self.R[nodeI], tm + 1, tr, r, x)
        return i if i >= self.lo else self._firstFailLeft(self.L[nodeI], tl, tm, r, x)
'''


# ---------------------------------------------------------------- C++ dynamic trees


def cpp_dyn(lazy, hooks):
    """the dynamic tree in C++: the normal file's, with the visualizer hooks and its _vizTree"""
    name = "LazyDynamicSeg" if lazy else "DynamicSeg"
    o = []
    add = o.append
    add(f"struct {name} {{")
    add("    long long lo, hi;")
    add("    vector<Node> t;")
    add("    vector<int> L, R;  // children; 0 = never touched, every element there still blank")
    if lazy:
        add("    vector<Tag> lz;")
        add("    vector<char> tagged;  // tagged[nodeI]: lz[nodeI] is pending for nodeI's children")
    add("")
    add("    // indices lo..hi (e.g. 0..1e18, negative is fine), every element starting as blank says; needs lo <= hi")
    add(f"    {name}(long long lo, long long hi) : lo(lo), hi(hi) {{")
    add(f'        if (lo > hi) throw out_of_range("{name}: needs lo <= hi");')
    add("        // node 0 stands for every child never touched; the root is node 1")
    add("        t = {Node(), blank(lo, hi)}, L = {0, 0}, R = {0, 0};")
    if lazy:
        add("        lz = {Tag(), Tag()}, tagged = {0, 0};")
    add("#ifdef SEG_VIZ")
    add("        _vizBrute.initBlank(lo, hi);  // (the visualizer's brute-force copy; nothing without SEG_VIZ)")
    add("#endif")
    add('        _show("build");')
    add("    }")
    add("")
    add("    static long long _mid(long long tl, long long tr) { return tl + (tr - tl) / 2; }")
    add("")
    add("    int _make(long long tl, long long tr) {")
    add("        t.push_back(blank(tl, tr)), L.push_back(0), R.push_back(0);")
    if lazy:
        add("        lz.push_back(Tag()), tagged.push_back(0);")
    add("        int nodeI = t.size() - 1;")
    add('        _trace(nodeI, tl, tr, "made: never touched before, so it starts blank, " + nodeStr(t[nodeI]));')
    add("        return nodeI;")
    add("    }")
    add("")
    add("    // nodeI's left (or right) child, made first if it was never touched")
    add("    int _child(int nodeI, long long tl, long long tr, bool right) {")
    add("        long long tm = _mid(tl, tr);")
    add("        if (right) {")
    add("            if (!R[nodeI]) { int c = _make(tm + 1, tr); R[nodeI] = c; }")
    add("            return R[nodeI];")
    add("        }")
    add("        if (!L[nodeI]) { int c = _make(tl, tm); L[nodeI] = c; }")
    add("        return L[nodeI];")
    add("    }")
    add("")
    add("    Node _at(int nodeI, long long tl, long long tr) { return nodeI ? t[nodeI] : blank(tl, tr); }")
    add("")
    add("    void _pull(int nodeI, long long tl, long long tr) {")
    add("        long long tm = _mid(tl, tr);")
    add("        t[nodeI] = combine(_at(L[nodeI], tl, tm), _at(R[nodeI], tm + 1, tr));")
    add("    }")
    add("")
    if lazy:
        add("    // the tag reaches this node now, and is remembered for its children")
        add("    void _applyTag(int nodeI, long long tl, long long tr, const Tag& tag) {")
        add("        t[nodeI] = apply(t[nodeI], tag);")
        add("        if (tagged[nodeI]) lz[nodeI] = compose(lz[nodeI], tag);")
        add("        else lz[nodeI] = tag, tagged[nodeI] = 1;")
        add('        _trace(nodeI, tl, tr, "applied tag " + tagStr(tag) + ": node is now " + nodeStr(t[nodeI]));')
        add("    }")
        add("")
        add("    // hands nodeI's pending tag to its children (making them if they were never touched)")
        add("    void _pushDown(int nodeI, long long tl, long long tr) {")
        add("        if (!tagged[nodeI]) return;")
        add("        Tag tag = lz[nodeI];")
        add("        tagged[nodeI] = 0;  // (cleared first, so the step below already shows it gone)")
        add('        _trace(nodeI, tl, tr, "pushing tag " + tagStr(tag) + " down");')
        add("        long long tm = _mid(tl, tr);")
        add("        int left = _child(nodeI, tl, tr, false), right = _child(nodeI, tl, tr, true);")
        add("        _applyTag(left, tl, tm, tag);")
        add("        _applyTag(right, tm + 1, tr, tag);")
        add("    }")
        add("")
    push = ["        _pushDown(nodeI, tl, tr);"] if lazy else []
    add("    void _pointAssign(int nodeI, long long tl, long long tr, long long i, const RawVal& val) {")
    add('        _trace(nodeI, tl, tr, "pointAssign: visiting");')
    add("        if (tl == tr) {")
    add("            t[nodeI] = leaf(val, i);")
    add('            _trace(nodeI, tl, tr, "leaf is now " + nodeStr(t[nodeI]));')
    add("            return;")
    add("        }")
    o.extend(push)
    add("        long long tm = _mid(tl, tr);")
    add("        if (i <= tm) _pointAssign(_child(nodeI, tl, tr, false), tl, tm, i, val);")
    add("        else _pointAssign(_child(nodeI, tl, tr, true), tm + 1, tr, i, val);")
    add("        _pull(nodeI, tl, tr);")
    add('        _trace(nodeI, tl, tr, "pulled: " + nodeStr(t[nodeI]));')
    add("    }")
    add("")
    add("    Node _query(int nodeI, long long tl, long long tr, long long l, long long r) {")
    add("        if (l <= tl && tr <= r) {")
    add("            Node node = _at(nodeI, tl, tr);")
    add('            if (nodeI) _trace(nodeI, tl, tr, "fully inside: use " + nodeStr(node));')
    add("            return node;")
    add("        }")
    add("        if (!nodeI) return blank(max(l, tl), min(r, tr));  // never touched: every element still blank, no node to visit")
    o.extend(push)
    add("        long long tm = _mid(tl, tr);")
    add("        if (r <= tm) {")
    add('            _trace(nodeI, tl, tr, "only the left child overlaps");')
    add("            return _query(L[nodeI], tl, tm, l, r);")
    add("        }")
    add("        if (l > tm) {")
    add('            _trace(nodeI, tl, tr, "only the right child overlaps");')
    add("            return _query(R[nodeI], tm + 1, tr, l, r);")
    add("        }")
    add('        _trace(nodeI, tl, tr, "splits into both children");')
    add("        Node leftResult = _query(L[nodeI], tl, tm, l, r);")
    add("        Node rightResult = _query(R[nodeI], tm + 1, tr, l, r);")
    add("        Node res = combine(leftResult, rightResult);")
    add('        _trace(nodeI, tl, tr, "combined " + nodeStr(leftResult) + " and " + nodeStr(rightResult) + " into " + nodeStr(res));')
    add("        return res;")
    add("    }")
    add("")
    if lazy:
        add("    void _rangeUpdate(int nodeI, long long tl, long long tr, long long l, long long r, const Tag& tag) {")
        add("        if (l <= tl && tr <= r) {")
        add('            _trace(nodeI, tl, tr, "fully inside");')
        add("            _applyTag(nodeI, tl, tr, tag);")
        add("            return;")
        add("        }")
        add("        long long tm = _mid(tl, tr);")
        add('        _trace(nodeI, tl, tr, string("partly inside: down into ") + (l <= tm && tm < r ? "both children" : r <= tm ? "the left child" : "the right child"));')
        add("        _pushDown(nodeI, tl, tr);")
        add("        if (l <= tm) _rangeUpdate(_child(nodeI, tl, tr, false), tl, tm, l, r, tag);")
        add("        if (r > tm) _rangeUpdate(_child(nodeI, tl, tr, true), tm + 1, tr, l, r, tag);")
        add("        _pull(nodeI, tl, tr);")
        add('        _trace(nodeI, tl, tr, "pulled: " + nodeStr(t[nodeI]));')
        add("    }")
        add("")
    o.append(hooks.rstrip("\n"))
    add("")
    # what the visualizer draws
    add("#ifdef SEG_VIZ")
    add("    // the tree as the visualizer draws it: every node made as [id, tl, tr, its Node, its pending tag or null, left id,")
    add("    // right id] (0: never touched), and the array as getAllPieces gives it, [l, r, Node]")
    add("    string _vizTree() {")
    add("        string nodes, elems;")
    add("        auto walk = [&](auto&& self, int nodeI, long long tl, long long tr) -> void {")
    add("            if (!nodeI) return;")
    tag = '(tagged[nodeI] ? segVizQ(tagStr(lz[nodeI])) : string("null"))' if lazy else 'string("null")'
    add('            nodes += string(nodes.empty() ? "" : ",") + "[" + to_string(nodeI) + "," + segVizQ(to_string(tl)) + "," + segVizQ(to_string(tr)) + "," +')
    add(f'                     segVizQ(nodeStr(t[nodeI])) + "," + {tag} + "," + to_string(L[nodeI]) + "," + to_string(R[nodeI]) + "]";')
    add("            long long tm = _mid(tl, tr);")
    add("            self(self, L[nodeI], tl, tm);")
    add("            self(self, R[nodeI], tm + 1, tr);")
    add("        };")
    add("        walk(walk, 1, lo, hi);")
    add("        for (auto& [pl, pr, node] : _pieces())")
    add('            elems += string(elems.empty() ? "" : ",") + "[" + segVizQ(to_string(pl)) + "," + segVizQ(to_string(pr)) + "," + segVizQ(nodeStr(node)) + "]";')
    add('        return "{\\"nodes\\":[" + nodes + "],\\"elems\\":[" + elems + "]}";')
    add("    }")
    add("#endif")
    add("")
    # the pieces, shared by getAllPieces and the visualizer (getAllPieces itself tells the visualizer it ran)
    add("    vector<tuple<long long, long long, Node>> _pieces() {")
    add("        vector<tuple<long long, long long, Node>> res;")
    if lazy:
        add("        // g: the tags from above that were never pushed down to nodeI (carried, so reading makes no nodes)")
        add("        auto walk = [&](auto&& self, int nodeI, long long tl, long long tr, const Tag* g) -> void {")
    else:
        add("        auto walk = [&](auto&& self, int nodeI, long long tl, long long tr) -> void {")
    add("            if (!nodeI || tl == tr || !(L[nodeI] || R[nodeI])) {")
    add("                Node node = _at(nodeI, tl, tr);")
    add(f"                res.emplace_back(tl, tr, {'g ? ::apply(node, *g) : node' if lazy else 'node'});")
    add("                return;")
    add("            }")
    if lazy:
        add("            Tag own;")
        add("            if (tagged[nodeI]) {")
        add("                own = g ? compose(lz[nodeI], *g) : lz[nodeI];")
        add("                g = &own;")
        add("            }")
    add("            long long tm = _mid(tl, tr);")
    add(f"            self(self, L[nodeI], tl, tm{', g' if lazy else ''});")
    add(f"            self(self, R[nodeI], tm + 1, tr{', g' if lazy else ''});")
    add("        };")
    add(f"        walk(walk, 1, lo, hi{', nullptr' if lazy else ''});")
    add("        return res;")
    add("    }")
    add("")
    add("    // a[i] = val; needs lo <= i <= hi, else out_of_range")
    add("    void pointAssign(long long i, const RawVal& val) {")
    add('        if (i < lo || i > hi) throw out_of_range("pointAssign: needs lo <= i <= hi");')
    add("#ifdef SEG_VIZ")
    add("        segVizRawSet(this, i, val);  // (the visualizer keeps the raw values and its brute-force copy; nothing without SEG_VIZ)")
    add("        _vizBrute.assign(i, val);")
    add("#endif")
    add("        _pointAssign(1, lo, hi, i, val);")
    add('        _show("pointAssign(" + to_string(i) + ") -> " + nodeStr(leaf(val, i)));')
    add("    }")
    add("")
    add("    // the Node of a[i]; needs lo <= i <= hi, else out_of_range")
    add("    Node pointGet(long long i) {")
    add('        if (i < lo || i > hi) throw out_of_range("pointGet: needs lo <= i <= hi");')
    add("        Node res = _query(1, lo, hi, i, i);")
    add('        _show("pointGet(" + to_string(i) + ") -> " + nodeStr(res));')
    add("        return res;")
    add("    }")
    add("")
    add("    // the Node of a[l..r]; needs lo <= l <= r <= hi, else out_of_range")
    add("    Node rangeQuery(long long l, long long r) {")
    add('        if (l < lo || r > hi || l > r) throw out_of_range("rangeQuery: needs lo <= l <= r <= hi");')
    add("        Node res = _query(1, lo, hi, l, r);")
    add("#ifdef SEG_VIZ")
    add("        _vizBrute.query(l, r, nodeStr(res));")
    add("#endif")
    add('        _show("rangeQuery(" + to_string(l) + ", " + to_string(r) + ") -> " + nodeStr(res));')
    add("        return res;")
    add("    }")
    add("")
    add("    // the Node of the whole array")
    add("    Node rangeQueryAll() { return t[1]; }")
    add("")
    add("    // the whole array as pieces, left to right: {l, r, Node} covering lo..hi, where Node is the Node of a[l..r] (what")
    add("    // rangeQuery(l, r) returns). l == r for an element changed on its own; a longer piece is a stretch the tree never")
    add("    // split (" + ("untouched, or only ever updated as a whole" if lazy else "never touched")
        + "). O(the number of nodes made), at most O(Q log U) after Q updates")
    add("    vector<tuple<long long, long long, Node>> getAllPieces() {")
    add("        auto res = _pieces();")
    add('        _show("getAllPieces() -> " + to_string(res.size()) + " pieces");')
    add("        return res;")
    add("    }")
    if lazy:
        add("")
        add("    // tag applied to every element of a[l..r]; needs lo <= l <= r <= hi, else out_of_range")
        add("    void rangeUpdate(long long l, long long r, const Tag& tag) {")
        add('        if (l < lo || r > hi || l > r) throw out_of_range("rangeUpdate: needs lo <= l <= r <= hi");')
        add("#ifdef SEG_VIZ")
        add("        segVizRawUnknown(this, l, r);  // (the visualizer keeps the raw values and its brute-force copy; nothing without SEG_VIZ)")
        add("        _vizBrute.update(l, r, tag);")
        add("#endif")
        add("        _rangeUpdate(1, lo, hi, l, r, tag);")
        add('        _show("rangeUpdate(" + to_string(l) + ", " + to_string(r) + ", " + tagStr(tag) + ")");')
        add("    }")
    add("};")
    return "\n".join(o) + "\n"


CPP_DYN_WALKS = """    // the first i >= l where ok(rangeQuery(l, i), x) is false, or hi + 1; needs lo <= l <= hi, else out_of_range
    long long firstFailRight(long long l, const OkArg& x) {
        if (l < lo || l > hi) throw out_of_range("firstFailRight: needs lo <= l <= hi");
        Node acc;  // the Node of everything absorbed so far, a[l..] (got: there is some yet)
        bool got = false;
        long long res = _firstFailRight(1, lo, hi, l, x, acc, got);
        _show("firstFailRight(" + to_string(l) + ") -> " + to_string(res));
        return res;
    }

    // the last i <= r where ok(rangeQuery(i, r), x) is false, or lo - 1; needs lo <= r <= hi, else out_of_range
    long long firstFailLeft(long long r, const OkArg& x) {
        if (r < lo || r > hi) throw out_of_range("firstFailLeft: needs lo <= r <= hi");
        Node acc;  // the Node of everything absorbed so far, a[..r] (got: there is some yet)
        bool got = false;
        long long res = _firstFailLeft(1, lo, hi, r, x, acc, got);
        _show("firstFailLeft(" + to_string(r) + ") -> " + to_string(res));
        return res;
    }

    // (nodeI = 0: never touched, every element there still blank)
    long long _firstFailRight(int nodeI, long long tl, long long tr, long long l, const OkArg& x, Node& acc, bool& got) {
        if (tr < l) {
            _trace(nodeI, tl, tr, "all of it before l: skip");
            return hi + 1;
        }
        if (l <= tl) {
            Node node = _at(nodeI, tl, tr);
            Node cand = got ? combine(acc, node) : node;
            if (ok(cand, x)) {
                acc = cand, got = true;
                _trace(nodeI, tl, tr, "ok holds on " + nodeStr(cand) + ": absorb all of it");
                return hi + 1;
            }
            if (tl == tr) {
                _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": the answer is " + to_string(tl));
                return tl;
            }
            _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": look inside, the left half first");
        } else {
            _trace(nodeI, tl, tr, "cut by l: look inside, the left half first");
        }
PUSH        long long tm = _mid(tl, tr);
        long long i = _firstFailRight(L[nodeI], tl, tm, l, x, acc, got);
        return i <= hi ? i : _firstFailRight(R[nodeI], tm + 1, tr, l, x, acc, got);
    }

    long long _firstFailLeft(int nodeI, long long tl, long long tr, long long r, const OkArg& x, Node& acc, bool& got) {
        if (tl > r) {
            _trace(nodeI, tl, tr, "all of it past r: skip");
            return lo - 1;
        }
        if (tr <= r) {
            Node node = _at(nodeI, tl, tr);
            Node cand = got ? combine(node, acc) : node;
            if (ok(cand, x)) {
                acc = cand, got = true;
                _trace(nodeI, tl, tr, "ok holds on " + nodeStr(cand) + ": absorb all of it");
                return lo - 1;
            }
            if (tl == tr) {
                _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": the answer is " + to_string(tl));
                return tl;
            }
            _trace(nodeI, tl, tr, "ok fails on " + nodeStr(cand) + ": look inside, the right half first");
        } else {
            _trace(nodeI, tl, tr, "cut by r: look inside, the right half first");
        }
PUSH        long long tm = _mid(tl, tr);
        long long i = _firstFailLeft(R[nodeI], tm + 1, tr, r, x, acc, got);
        return i >= lo ? i : _firstFailLeft(L[nodeI], tl, tm, r, x, acc, got);
    }
"""
