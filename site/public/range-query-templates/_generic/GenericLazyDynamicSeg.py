# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericLazyDynamicSeg.py


# e.g. int, str, tuple, ...
RawVal = int

# or can replace this Node type with an entire Node class and it works
Node = tuple

# a pending update to every element of a segment, e.g. add
# We never need to worry about initializing empty tags or anything, these tags come in via rangeUpdate(l, r, tag) calls
# or when pushed down from parents
Tag = int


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
        # children; 0 = never touched, every element there still the starting value
        self.t, self.L, self.R = [None, blank(lo, hi)], [0, 0], [0, 0]
        # lz[k]: the tag pending for node k's children
        self.lz = [LazyDynamicSeg._NO_TAG, LazyDynamicSeg._NO_TAG]

    def _make(self, nl, nr):
        self.t.append(self.blank(nl, nr))
        self.L.append(0)
        self.R.append(0)
        self.lz.append(LazyDynamicSeg._NO_TAG)
        return len(self.t) - 1

    def _applyAt(self, k, tag):
        self.t[k] = self.apply(self.t[k], tag)
        lz = self.lz
        lz[k] = tag if lz[k] is LazyDynamicSeg._NO_TAG else self.compose(lz[k], tag)

    # hands node k's pending tag to its children (making them if they were never touched)
    def _push(self, k, nl, nr):
        tag = self.lz[k]
        if tag is LazyDynamicSeg._NO_TAG:
            return
        m = (nl + nr) // 2
        if not self.L[k]:
            self.L[k] = self._make(nl, m)
        if not self.R[k]:
            self.R[k] = self._make(m + 1, nr)
        self._applyAt(self.L[k], tag)
        self._applyAt(self.R[k], tag)
        self.lz[k] = LazyDynamicSeg._NO_TAG

    def _pull(self, k, nl, nr):
        m = (nl + nr) // 2
        self.t[k] = self.combine(self._at(self.L[k], nl, m), self._at(self.R[k], m + 1, nr))

    def _update(self, k, nl, nr, l, r, tag):
        if l <= nl and nr <= r:
            self._applyAt(k, tag)
            return
        self._push(k, nl, nr)
        m = (nl + nr) // 2
        if l <= m:
            if not self.L[k]:
                self.L[k] = self._make(nl, m)
            self._update(self.L[k], nl, m, l, r, tag)
        if r > m:
            if not self.R[k]:
                self.R[k] = self._make(m + 1, nr)
            self._update(self.R[k], m + 1, nr, l, r, tag)
        self._pull(k, nl, nr)

    def _at(self, k, nl, nr):
        return self.t[k] if k else self.blank(nl, nr)

    # a[i] = val; needs lo <= i <= hi, else IndexError
    def pointAssign(self, i, val):
        if not self.lo <= i <= self.hi:
            raise IndexError("pointAssign: needs lo <= i <= hi")
        L, R, t = self.L, self.R, self.t
        path = []
        k, nl, nr = 1, self.lo, self.hi
        while nl < nr:
            path.append((k, nl, nr))
            self._push(k, nl, nr)
            m = (nl + nr) // 2
            if i <= m:
                if not L[k]:
                    L[k] = self._make(nl, m)
                k, nr = L[k], m
            else:
                if not R[k]:
                    R[k] = self._make(m + 1, nr)
                k, nl = R[k], m + 1
        t[k] = self.leaf(val, i)
        for k, nl, nr in reversed(path):
            self._pull(k, nl, nr)

    def _query(self, k, nl, nr, l, r):
        if l <= nl and nr <= r:
            return self._at(k, nl, nr)
        if not k:
            return self.blank(max(l, nl), min(r, nr))
        self._push(k, nl, nr)
        m = (nl + nr) // 2
        if r <= m:
            return self._query(self.L[k], nl, m, l, r)
        if l > m:
            return self._query(self.R[k], m + 1, nr, l, r)
        return self.combine(self._query(self.L[k], nl, m, l, r), self._query(self.R[k], m + 1, nr, l, r))

    # the node of a[i]; needs lo <= i <= hi, else IndexError
    def pointGet(self, i):
        if not self.lo <= i <= self.hi:
            raise IndexError("pointGet: needs lo <= i <= hi")
        return self._query(1, self.lo, self.hi, i, i)

    # the node of a[l..r]; needs lo <= l <= r <= hi, else IndexError
    def rangeQuery(self, l, r):
        if not self.lo <= l <= r <= self.hi:
            raise IndexError("rangeQuery: needs lo <= l <= r <= hi")
        return self._query(1, self.lo, self.hi, l, r)

    # the node of the whole array
    def rangeQueryAll(self):
        return self.t[1]

    # the whole array as pieces, left to right: a list of (l, r, node) covering lo..hi, where node is the node of a[l..r]
    # (what rangeQuery(l, r) returns). l == r for an element changed on its own; a longer piece is a stretch the tree
    # never split (untouched, or only ever updated as a whole), so it comes out in one piece instead of element by element.
    # O(the number of nodes made), at most O(Q log U) after Q updates
    def getAllPieces(self):
        L, R, lz, NO = self.L, self.R, self.lz, LazyDynamicSeg._NO_TAG
        res = []

        # g: the tags from above that were never pushed down to k (carried, so reading makes no nodes)
        def walk(k, nl, nr, g):
            if not k or nl == nr or not (L[k] or R[k]):
                node = self._at(k, nl, nr)
                res.append((nl, nr, node if g is NO else self.apply(node, g)))
                return
            own = lz[k]
            if own is not NO:
                g = own if g is NO else self.compose(own, g)
            m = (nl + nr) // 2
            walk(L[k], nl, m, g)
            walk(R[k], m + 1, nr, g)

        walk(1, self.lo, self.hi, NO)
        return res

    # tag applied to every element of a[l..r]; needs lo <= l <= r <= hi, else IndexError
    def rangeUpdate(self, l, r, tag):
        if not self.lo <= l <= r <= self.hi:
            raise IndexError("rangeUpdate: needs lo <= l <= r <= hi")
        self._update(1, self.lo, self.hi, l, r, tag)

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
        L, R, combine, none = self.L, self.R, self.combine, self.hi + 1
        acc = None  # the Node of everything absorbed so far, a[l..]; None until the first piece

        def walk(k, nl, nr):  # node k covers nl..nr (k = 0: never touched, every element there still blank)
            nonlocal acc
            if nr < l:  # all of it before l
                return none
            if l <= nl:  # all of it in range: absorb it whole if ok still holds
                node = self._at(k, nl, nr)
                cand = node if acc is None else combine(acc, node)
                if ok(cand, x):
                    acc = cand
                    return none
                if nl == nr:  # a single element, and ok fails on it
                    return nl
            self._push(k, nl, nr)  # (k = 0 never has a tag)
            m = (nl + nr) // 2  # cut by l, or ok fails somewhere inside: the left half first
            i = walk(L[k], nl, m)
            return i if i != none else walk(R[k], m + 1, nr)

        return walk(1, self.lo, self.hi)

    # the last i <= r where ok(rangeQuery(i, r), x) is false, or lo - 1; needs lo <= r <= hi, else
    # IndexError
    def firstFailLeft(self, r, x):
        if not self.lo <= r <= self.hi:
            raise IndexError("firstFailLeft: needs lo <= r <= hi")
        L, R, combine, none = self.L, self.R, self.combine, self.lo - 1
        acc = None  # the Node of everything absorbed so far, a[..r]; None until the first piece

        def walk(k, nl, nr):  # node k covers nl..nr (k = 0: never touched, every element there still blank)
            nonlocal acc
            if nl > r:  # all of it past r
                return none
            if nr <= r:  # all of it in range: absorb it whole if ok still holds
                node = self._at(k, nl, nr)
                cand = node if acc is None else combine(node, acc)
                if ok(cand, x):
                    acc = cand
                    return none
                if nl == nr:  # a single element, and ok fails on it
                    return nl
            self._push(k, nl, nr)  # (k = 0 never has a tag)
            m = (nl + nr) // 2  # cut by r, or ok fails somewhere inside: the right half first
            i = walk(R[k], m + 1, nr)
            return i if i != none else walk(L[k], nl, m)

        return walk(1, self.lo, self.hi)
    # ---- end of walks ----
