# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericLazyDynamicSeg.debug.py


# e.g. int, str, tuple, ...
RawVal = int

# or can replace this Node type with an entire Node class and it works
Node = tuple

# a pending update to every element of a segment, e.g. add
# We never need to worry about initializing empty tags or anything, these tags come in via rangeUpdate(l, r, tag) calls
# or when pushed down from parents
Tag = int


# how a node shows in the Generic seg tree visualizer tab
def nodeStr(node: Node) -> str:
    # return f"tot={node[0]} mn={node[1]}"
    return str(node)


# how a tag shows in the Generic seg tree visualizer tab
def tagStr(tag: Tag) -> str:
    # return f"add={tag}"
    return str(tag)


def leaf(v: RawVal, i: int) -> Node:
    # return (v, v, 1)
    pass


def combine(left: Node, right: Node) -> Node:
    # return (left[0] + right[0], min(left[1], right[1]), left[2] + right[2])
    pass


# the node of lo..hi where nothing was ever set (every element the starting value, e.g. 0)
def blank(lo: int, hi: int) -> Node:
    # return (0, 0, hi - lo + 1)
    pass


# return a new node: this node after tag is applied to it this function is never called with a tag that never existed,
# but tags can have things like pending false values or pending no-ops (for instance two lazy bools canceling) and we
# still need to check for this and no-op (could just return original node)
def apply(node: Node, tag: Tag) -> Node:
    # return (node[0] + tag * node[2], node[1] + tag, node[2])
    pass


# a tag that is the old tag, then the new tag
def compose(old: Tag, newer: Tag) -> Tag:
    # return old + newer
    pass

# ---- walks: ok, the condition firstFailRight / firstFailLeft test (the site's walks checkbox) ----
# The condition the walks test. node: the combined Node of the range a walk has grown so far (a[l..i] for
# firstFailRight, a[i..r] for firstFailLeft), the same Node rangeQuery returns. x: what you passed to the walk (a bound,
# a k, a budget, ...). As the range grows, ok must hold for a while and then fail for good.
def ok(node: Node, x) -> bool:
    # return node[1] >= x  # (every a[i] so far is >= x: the walks stop at the first a[i] < x)
    pass
# ---- end of walks ----


class LazyDynamicSeg:
    _NO_TAG = object()  # a pending-tag slot with nothing pending (so any tag value works, None too)

    # indices lo..hi (e.g. 0..10**18, negative is fine), every element starting as blank says; needs lo <= hi
    def __init__(self, lo, hi, leaf, combine, blank, apply, compose):
        if lo > hi:
            raise IndexError("LazyDynamicSeg: needs lo <= hi")
        self.lo, self.hi = lo, hi
        self.leaf, self.combine, self.blank, self.apply, self.compose = leaf, combine, blank, apply, compose
        # node 0 stands for every child never touched (every element there still blank); the root is node 1
        self.t, self.L, self.R = [None, blank(lo, hi)], [0, 0], [0, 0]
        self.lz = [LazyDynamicSeg._NO_TAG, LazyDynamicSeg._NO_TAG]  # lz[nodeI]: the tag pending for nodeI's children
        self._show("build")

    def _make(self, tl, tr):
        self.t.append(self.blank(tl, tr))
        self.L.append(0)
        self.R.append(0)
        self.lz.append(LazyDynamicSeg._NO_TAG)
        nodeI = len(self.t) - 1
        self._trace(nodeI, tl, tr, f"made: never touched before, so it starts blank, {nodeStr(self.t[nodeI])}")
        return nodeI

    # nodeI's left (or right) child, made first if it was never touched
    def _child(self, nodeI, tl, tr, right):
        tm = (tl + tr) // 2
        if right:
            if not self.R[nodeI]:
                self.R[nodeI] = self._make(tm + 1, tr)
            return self.R[nodeI]
        if not self.L[nodeI]:
            self.L[nodeI] = self._make(tl, tm)
        return self.L[nodeI]

    def _at(self, nodeI, tl, tr):
        return self.t[nodeI] if nodeI else self.blank(tl, tr)

    def _pull(self, nodeI, tl, tr):
        tm = (tl + tr) // 2
        self.t[nodeI] = self.combine(self._at(self.L[nodeI], tl, tm), self._at(self.R[nodeI], tm + 1, tr))

    # the tag reaches this node now, and is remembered for its children
    def _applyTag(self, nodeI, tl, tr, tag):
        self.t[nodeI] = self.apply(self.t[nodeI], tag)
        old = self.lz[nodeI]
        self.lz[nodeI] = tag if old is LazyDynamicSeg._NO_TAG else self.compose(old, tag)
        self._trace(nodeI, tl, tr, f"applied tag {tagStr(tag)}: node is now {nodeStr(self.t[nodeI])}")

    # hands nodeI's pending tag to its children (making them if they were never touched)
    def _pushDown(self, nodeI, tl, tr):
        tag = self.lz[nodeI]
        if tag is LazyDynamicSeg._NO_TAG:
            return
        self.lz[nodeI] = LazyDynamicSeg._NO_TAG  # (cleared first, so the step below already shows it gone)
        self._trace(nodeI, tl, tr, f"pushing tag {tagStr(tag)} down")
        tm = (tl + tr) // 2
        left, right = self._child(nodeI, tl, tr, False), self._child(nodeI, tl, tr, True)
        self._applyTag(left, tl, tm, tag)
        self._applyTag(right, tm + 1, tr, tag)

    def _pointAssign(self, nodeI, tl, tr, i, val):
        self._trace(nodeI, tl, tr, "pointAssign: visiting")
        if tl == tr:
            self.t[nodeI] = self.leaf(val, i)
            self._trace(nodeI, tl, tr, f"leaf is now {nodeStr(self.t[nodeI])}")
            return
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if i <= tm:
            self._pointAssign(self._child(nodeI, tl, tr, False), tl, tm, i, val)
        else:
            self._pointAssign(self._child(nodeI, tl, tr, True), tm + 1, tr, i, val)
        self._pull(nodeI, tl, tr)
        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.t[nodeI])}")

    def _query(self, nodeI, tl, tr, l, r):
        if l <= tl and tr <= r:
            node = self._at(nodeI, tl, tr)
            if nodeI:
                self._trace(nodeI, tl, tr, f"fully inside: use {nodeStr(node)}")
            return node
        if not nodeI:  # never touched: every element still blank, no node to visit
            return self.blank(max(l, tl), min(r, tr))
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        if r <= tm:
            self._trace(nodeI, tl, tr, "only the left child overlaps")
            return self._query(self.L[nodeI], tl, tm, l, r)
        if l > tm:
            self._trace(nodeI, tl, tr, "only the right child overlaps")
            return self._query(self.R[nodeI], tm + 1, tr, l, r)
        self._trace(nodeI, tl, tr, "splits into both children")
        leftResult = self._query(self.L[nodeI], tl, tm, l, r)
        rightResult = self._query(self.R[nodeI], tm + 1, tr, l, r)
        res = self.combine(leftResult, rightResult)
        self._trace(nodeI, tl, tr, f"combined {nodeStr(leftResult)} and {nodeStr(rightResult)} into {nodeStr(res)}")
        return res

    def _rangeUpdate(self, nodeI, tl, tr, l, r, tag):
        if l <= tl and tr <= r:
            self._trace(nodeI, tl, tr, "fully inside")
            self._applyTag(nodeI, tl, tr, tag)
            return
        tm = (tl + tr) // 2
        self._trace(nodeI, tl, tr, "partly inside: down into " + ("both children" if l <= tm < r else "the left child" if r <= tm else "the right child"))
        self._pushDown(nodeI, tl, tr)
        if l <= tm:
            self._rangeUpdate(self._child(nodeI, tl, tr, False), tl, tm, l, r, tag)
        if r > tm:
            self._rangeUpdate(self._child(nodeI, tl, tr, True), tm + 1, tr, l, r, tag)
        self._pull(nodeI, tl, tr)
        self._trace(nodeI, tl, tr, f"pulled: {nodeStr(self.t[nodeI])}")

    # The Generic seg tree visualizer tab listens to these two: every node a call visits, and the tree after each
    # operation. On their own they do nothing
    def _trace(self, nodeI, tl, tr, what):
        pass

    def _show(self, op):
        pass

    # a[i] = val; needs lo <= i <= hi, else IndexError
    def pointAssign(self, i, val):
        if not self.lo <= i <= self.hi:
            raise IndexError("pointAssign: needs lo <= i <= hi")
        self._pointAssign(1, self.lo, self.hi, i, val)
        self._show(f"pointAssign({i}, {val})")

    # the node of a[i]; needs lo <= i <= hi, else IndexError
    def pointGet(self, i):
        if not self.lo <= i <= self.hi:
            raise IndexError("pointGet: needs lo <= i <= hi")
        res = self._query(1, self.lo, self.hi, i, i)
        self._show(f"pointGet({i}) -> {nodeStr(res)}")
        return res

    # the node of a[l..r]; needs lo <= l <= r <= hi, else IndexError
    def rangeQuery(self, l, r):
        if not self.lo <= l <= r <= self.hi:
            raise IndexError("rangeQuery: needs lo <= l <= r <= hi")
        res = self._query(1, self.lo, self.hi, l, r)
        self._show(f"rangeQuery({l}, {r}) -> {nodeStr(res)}")
        return res

    # the node of the whole array
    def rangeQueryAll(self):
        return self.t[1]

    # the whole array as pieces, left to right: a list of (l, r, node) covering lo..hi, where node is the node of a[l..r]
    # (what rangeQuery(l, r) returns). l == r for an element changed on its own; a longer piece is a stretch the tree
    # never split (untouched, or only ever updated as a whole), so it comes out in one piece instead of element by element.
    # O(the number of nodes made), at most O(Q log U) after Q updates
    def getAllPieces(self):
        L, R = self.L, self.R
        res = []

        # g: the tags from above that were never pushed down to nodeI (carried, so reading makes no nodes)
        def walk(nodeI, tl, tr, g):
            if not nodeI or tl == tr or not (L[nodeI] or R[nodeI]):
                node = self._at(nodeI, tl, tr)
                res.append((tl, tr, node if g is LazyDynamicSeg._NO_TAG else self.apply(node, g)))
                return
            own = self.lz[nodeI]
            if own is not LazyDynamicSeg._NO_TAG:
                g = own if g is LazyDynamicSeg._NO_TAG else self.compose(own, g)
            tm = (tl + tr) // 2
            walk(L[nodeI], tl, tm, g)
            walk(R[nodeI], tm + 1, tr, g)

        walk(1, self.lo, self.hi, LazyDynamicSeg._NO_TAG)
        self._show(f"getAllPieces() -> {len(res)} pieces")
        return res

    # tag applied to every element of a[l..r]; needs lo <= l <= r <= hi, else IndexError
    def rangeUpdate(self, l, r, tag):
        if not self.lo <= l <= r <= self.hi:
            raise IndexError("rangeUpdate: needs lo <= l <= r <= hi")
        self._rangeUpdate(1, self.lo, self.hi, l, r, tag)
        self._show(f"rangeUpdate({l}, {r}, {tagStr(tag)})")

    # ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    # Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    # O(log U) calls to ok, combine and blank.
    #
    # Both return an index, never a Node or a value:
    #   firstFailRight(l, x)  the first i >= l where ok(rangeQuery(l, i), x) is false, or hi + 1 if there's none
    #   firstFailLeft(r, x)   the last i <= r where ok(rangeQuery(i, r), x) is false, or lo - 1 if there's none
    # You get l (or r) back when ok already fails on that one element. ok holds on everything before the answer (i - 1
    # or i + 1 is the last good end; that's l - 1 or r + 1, an empty range, when you got l or r back).
    #
    # There's no counter to keep. A walk written by hand for the k-th one from l keeps one: seen = 0, skip a whole node
    # while seen + (its count) < k, then seen += (its count). The node ok gets is everything from l combined, so its
    # count already is seen plus the next piece, and ok is just:
    #     return node.cnt < x  (cnt: whatever field of your Node counts them, x: the k)
    #
    # With the example ok above:
    #   seg.firstFailRight(l, x)  the first i >= l with a[i] < x (hi + 1 if none)
    #   seg.firstFailLeft(r, x)   the last i <= r with a[i] < x (lo - 1 if none)
    # Other oks for the example Node:
    #   return node[0] <= x  (the sum so far: with every a[i] >= 0 it only grows)
    #     j = seg.firstFailRight(l, x) - 1  the longest a[l..j] with sum <= x (j = l - 1: a[l] alone is over)
    #     j = seg.firstFailLeft(r, x) + 1   the longest a[j..r] with sum <= x (j = r + 1: a[r] alone is over)
    #
    # the first i >= l where ok(rangeQuery(l, i), x) is false, or hi + 1; needs lo <= l <= hi, else IndexError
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
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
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
        self._pushDown(nodeI, tl, tr)
        tm = (tl + tr) // 2
        i = self._firstFailLeft(self.R[nodeI], tm + 1, tr, r, x)
        return i if i >= self.lo else self._firstFailLeft(self.L[nodeI], tl, tm, r, x)
    # ---- end of walks ----
