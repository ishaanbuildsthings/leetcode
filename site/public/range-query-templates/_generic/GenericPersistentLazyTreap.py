# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericPersistentLazyTreap.py

import random


# e.g. int, str, tuple, ...
RawVal = int

# or can replace this Node type with an entire Node class and it works
Node = tuple

# a pending update to every element of a segment, e.g. add
# We never need to worry about initializing empty tags or anything, these tags come in via rangeUpdate(l, r, tag) calls
# or when pushed down from parents
Tag = int


def leaf(v: RawVal) -> Node:
    # return (v, v, v, 1)  # (tot, the value at the left end, at the right end, len)
    pass


def combine(left: Node, right: Node) -> Node:
    # return (left[0] + right[0], left[1], right[2], left[3] + right[3])
    pass


# the node of the same segment read backwards
def reverse(node: Node) -> Node:
    # return (node[0], node[2], node[1], node[3])  # (read backwards, the two ends trade places)
    pass


# return a new node: this node after tag is applied to it this function is never called with a tag that never existed,
# but tags can have things like pending false values or pending no-ops (for instance two lazy bools canceling) and we
# still need to check for this and no-op (could just return original node)
def apply(node: Node, tag: Tag) -> Node:
    # return (node[0] + tag * node[3], node[1] + tag, node[2] + tag, node[3])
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
    # return node[0] <= x  # (the sum so far: with every a[i] >= 0 it only grows)
    pass
# ---- end of walks ----


# Every op copies the nodes it changes instead of changing them, so a copy and its original never affect each other.
# copy(l, r) is O(log N) however long a[l..r] is, so lengths can get huge (Python ints never overflow).
class PersistentLazyTreap:
    _NO_TAG = object()  # a pending-tag slot with nothing pending (so any tag value works, None too)

    # one pool shared by every PersistentLazyTreap (item 0 = the empty tree); nodes are never freed
    # rev[t]: t's children still need reversing (L / R and agg already are); lz[t]: the tag pending for t's children
    # (self and agg already have it)
    _self, _agg, _L, _R, _sz, _rev, _lz = [None], [None], [0], [0], [0], [False], [_NO_TAG]

    # reverse is only needed for rangeReverse
    def __init__(self, a, leaf, combine, apply, compose, reverse=lambda node: node):
        self.leaf, self.combine, self.apply, self.compose, self.reverse = leaf, combine, apply, compose, reverse
        self.root = self._build(list(a), 0, len(a))

    def _new(self, v):
        node = self.leaf(v)
        P = PersistentLazyTreap
        P._self.append(node)
        P._agg.append(node)
        P._L.append(0)
        P._R.append(0)
        P._sz.append(1)
        P._rev.append(False)
        P._lz.append(PersistentLazyTreap._NO_TAG)
        return len(P._L) - 1

    def _clone(self, t):
        P = PersistentLazyTreap
        P._self.append(P._self[t])
        P._agg.append(P._agg[t])
        P._L.append(P._L[t])
        P._R.append(P._R[t])
        P._sz.append(P._sz[t])
        P._rev.append(P._rev[t])
        P._lz.append(P._lz[t])
        return len(P._L) - 1

    def _pull(self, t):
        P = PersistentLazyTreap
        L, R, agg = P._L[t], P._R[t], P._agg
        P._sz[t] = 1 + P._sz[L] + P._sz[R]
        x = P._self[t]
        if L:
            x = self.combine(agg[L], x)
        if R:
            x = self.combine(x, agg[R])
        agg[t] = x

    # t is a copy no other tree sees
    def _flip(self, t):
        P = PersistentLazyTreap
        P._L[t], P._R[t] = P._R[t], P._L[t]
        P._agg[t] = self.reverse(P._agg[t])
        P._rev[t] = not P._rev[t]

    # t is a copy no other tree sees
    def _applyTag(self, t, tag):
        P = PersistentLazyTreap
        P._self[t] = self.apply(P._self[t], tag)
        P._agg[t] = self.apply(P._agg[t], tag)
        P._lz[t] = tag if P._lz[t] is PersistentLazyTreap._NO_TAG else self.compose(P._lz[t], tag)

    # hands t's pending flip and tag to copies of its children (t is a copy no other tree sees)
    def _push(self, t):
        P = PersistentLazyTreap
        rev, tag = P._rev[t], P._lz[t]
        if not rev and tag is PersistentLazyTreap._NO_TAG:
            return
        for side in (P._L, P._R):
            if side[t]:
                c = self._clone(side[t])
                if rev:
                    self._flip(c)
                if tag is not PersistentLazyTreap._NO_TAG:
                    self._applyTag(c, tag)
                side[t] = c
        P._rev[t] = False
        P._lz[t] = PersistentLazyTreap._NO_TAG

    # (first k items of t, the rest); t itself unchanged
    def _split(self, t, k):
        if not t:
            return 0, 0
        t = self._clone(t)
        self._push(t)
        P = PersistentLazyTreap
        ls = P._sz[P._L[t]]
        if ls < k:
            a, b = self._split(P._R[t], k - ls - 1)
            P._R[t] = a
            self._pull(t)
            return t, b
        a, b = self._split(P._L[t], k)
        P._L[t] = b
        self._pull(t)
        return a, t

    # a's items, then b's; the root is a's with probability |a| / (|a| + |b|) (no priorities: a copy can hold the same
    # node many times)
    def _merge(self, a, b):
        if not a or not b:
            return a or b
        P = PersistentLazyTreap
        if random.randrange(P._sz[a] + P._sz[b]) < P._sz[a]:
            a = self._clone(a)
            self._push(a)
            P._R[a] = self._merge(P._R[a], b)
            self._pull(a)
            return a
        b = self._clone(b)
        self._push(b)
        P._L[b] = self._merge(a, P._L[b])
        self._pull(b)
        return b

    def _build(self, a, lo, hi):
        if lo >= hi:
            return 0
        mid = (lo + hi) // 2
        t = self._new(a[mid])
        P = PersistentLazyTreap
        P._L[t] = self._build(a, lo, mid)
        P._R[t] = self._build(a, mid + 1, hi)
        self._pull(t)
        return t

    # the node of items l..r of t, read with a flip (flipped) and a tag (g, or _NO_TAG) pending from above (makes no
    # copies)
    def _rq(self, t, l, r, flipped, g):
        P = PersistentLazyTreap
        none = P._NO_TAG
        if l <= 0 and r >= P._sz[t] - 1:
            res = self.reverse(P._agg[t]) if flipped else P._agg[t]
            return res if g is none else self.apply(res, g)
        # the children's pending: t's own tag, then the one from above
        f = flipped != P._rev[t]
        own = P._lz[t]
        cg = g if own is none else own if g is none else self.compose(own, g)
        A, B = (P._R[t], P._L[t]) if flipped else (P._L[t], P._R[t])
        ls = P._sz[A]
        res = None
        if l < ls:
            res = self._rq(A, l, min(r, ls - 1), f, cg)
        if l <= ls <= r:
            me = P._self[t] if g is none else self.apply(P._self[t], g)
            res = me if res is None else self.combine(res, me)
        if r > ls:
            s = self._rq(B, max(l - ls - 1, 0), r - ls - 1, f, cg)
            res = s if res is None else self.combine(res, s)
        return res

    def _setAt(self, t, i, v):
        t = self._clone(t)
        self._push(t)
        P = PersistentLazyTreap
        ls = P._sz[P._L[t]]
        if i < ls:
            P._L[t] = self._setAt(P._L[t], i, v)
        elif i > ls:
            P._R[t] = self._setAt(P._R[t], i - ls - 1, v)
        else:
            P._self[t] = self.leaf(v)
        self._pull(t)
        return t

    def _three(self, l, r):
        a, b = self._split(self.root, l)
        b, c = self._split(b, r - l + 1)
        return a, b, c

    # the items of t as a PersistentLazyTreap of its own
    def _wrap(self, t):
        res = PersistentLazyTreap((), self.leaf, self.combine, self.apply, self.compose, self.reverse)
        res.root = t
        return res

    # how many elements
    def size(self):
        return PersistentLazyTreap._sz[self.root]

    # the node of a[i]; needs 0 <= i < size(), else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.size():
            raise IndexError("pointGet: needs 0 <= i < size()")
        return self._rq(self.root, i, i, False, PersistentLazyTreap._NO_TAG)

    # a[i] = val; needs 0 <= i < size(), else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.size():
            raise IndexError("pointAssign: needs 0 <= i < size()")
        self.root = self._setAt(self.root, i, val)

    # insert val so it becomes a[i] (i = size() appends); needs 0 <= i <= size(), else IndexError
    def insertAt(self, i, val):
        if not 0 <= i <= self.size():
            raise IndexError("insertAt: needs 0 <= i <= size()")
        a, b = self._split(self.root, i)
        self.root = self._merge(self._merge(a, self._new(val)), b)

    def append(self, val):
        self.root = self._merge(self.root, self._new(val))

    # remove a[i]; needs 0 <= i < size(), else IndexError
    def eraseAt(self, i):
        if not 0 <= i < self.size():
            raise IndexError("eraseAt: needs 0 <= i < size()")
        a, b, c = self._three(i, i)
        self.root = self._merge(a, c)

    # the node of a[l..r]; needs 0 <= l <= r < size(), else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.size():
            raise IndexError("rangeQuery: needs 0 <= l <= r < size()")
        return self._rq(self.root, l, r, False, PersistentLazyTreap._NO_TAG)

    # the node of the whole array; needs size() >= 1, else IndexError
    def rangeQueryAll(self):
        if not self.root:
            raise IndexError("rangeQueryAll: needs size() >= 1")
        return PersistentLazyTreap._agg[self.root]

    # every element's node, left to right: [pointGet(0), ..., pointGet(size() - 1)]; O(N), where size() pointGets
    # cost N log N. Reads only, makes no copies
    def getAll(self):
        P = PersistentLazyTreap
        none = P._NO_TAG
        res = []

        def walk(t, flipped, g):  # flipped, g: a reverse and a tag (or _NO_TAG) pending from above
            if not t:
                return
            f = flipped != P._rev[t]
            own = P._lz[t]
            cg = g if own is none else own if g is none else self.compose(own, g)
            A, B = (P._R[t], P._L[t]) if flipped else (P._L[t], P._R[t])
            walk(A, f, cg)
            res.append(P._self[t] if g is none else self.apply(P._self[t], g))
            walk(B, f, cg)

        walk(self.root, False, none)
        return res

    # tag applied to every element of a[l..r]; needs 0 <= l <= r < size(), else IndexError
    def rangeUpdate(self, l, r, tag):
        if not 0 <= l <= r < self.size():
            raise IndexError("rangeUpdate: needs 0 <= l <= r < size()")
        a, b, c = self._three(l, r)
        self._applyTag(b, tag)  # (b is a fresh copy: _split copies every node it returns)
        self.root = self._merge(self._merge(a, b), c)

    # reverse a[l..r]; needs 0 <= l <= r < size(), else IndexError
    def rangeReverse(self, l, r):
        if not 0 <= l <= r < self.size():
            raise IndexError("rangeReverse: needs 0 <= l <= r < size()")
        a, b, c = self._three(l, r)
        self._flip(b)  # (b is a fresh copy: _split copies every node it returns)
        self.root = self._merge(self._merge(a, b), c)

    # cyclic shift a[l..r] left by k (a[l+k] moves to l; any k, taken mod r - l + 1); needs 0 <= l <= r < size(), else
    # IndexError
    def rangeRotateLeft(self, l, r, k):
        if not 0 <= l <= r < self.size():
            raise IndexError("rangeRotateLeft: needs 0 <= l <= r < size()")
        a, b, c = self._three(l, r)
        b1, b2 = self._split(b, k % (r - l + 1))
        self.root = self._merge(self._merge(a, self._merge(b2, b1)), c)

    # cyclic shift a[l..r] right by k (a[r-k+1..r] move to the front; any k, taken mod r - l + 1); needs
    # 0 <= l <= r < size(), else IndexError
    def rangeRotateRight(self, l, r, k):
        if not 0 <= l <= r < self.size():
            raise IndexError("rangeRotateRight: needs 0 <= l <= r < size()")
        self.rangeRotateLeft(l, r, -k)

    # copy(): the whole array as a PersistentLazyTreap of its own, O(1); copy(l, r): a[l..r] as one, O(log N) however
    # long. This one is unchanged either way. copy(l, r) needs 0 <= l <= r < size(), else IndexError
    def copy(self, l=None, r=None):
        if l is None and r is None:
            return self._wrap(self.root)
        if l is None or r is None or not 0 <= l <= r < self.size():
            raise IndexError("copy: needs 0 <= l <= r < size()")
        a, b, c = self._three(l, r)
        return self._wrap(b)

    # remove a[l..r] and get it back as a PersistentLazyTreap of its own; needs 0 <= l <= r < size(), else IndexError
    def cut(self, l, r):
        if not 0 <= l <= r < self.size():
            raise IndexError("cut: needs 0 <= l <= r < size()")
        a, b, c = self._three(l, r)
        self.root = self._merge(a, c)
        return self._wrap(b)

    # insert all of other so it starts at a[i] (other ends up empty); needs 0 <= i <= size(), else IndexError
    def paste(self, i, other):
        if not 0 <= i <= self.size():
            raise IndexError("paste: needs 0 <= i <= size()")
        a, b = self._split(self.root, i)
        self.root = self._merge(self._merge(a, other.root), b)
        other.root = 0

    # append all of other (other ends up empty)
    def merge(self, other):
        self.root = self._merge(self.root, other.root)
        other.root = 0

    # (a[0..k-1], a[k..]) as two PersistentLazyTreaps (this one ends up empty); needs 0 <= k <= size(), else IndexError
    def split(self, k):
        if not 0 <= k <= self.size():
            raise IndexError("split: needs 0 <= k <= size()")
        a, b = self._split(self.root, k)
        self.root = 0
        return self._wrap(a), self._wrap(b)

    # (a[0..l-1], a[l..r], a[r+1..]) as three PersistentLazyTreaps (this one ends up empty); needs 0 <= l <= r < size(),
    # else IndexError
    def trisect(self, l, r):
        if not 0 <= l <= r < self.size():
            raise IndexError("trisect: needs 0 <= l <= r < size()")
        a, b, c = self._three(l, r)
        self.root = 0
        return self._wrap(a), self._wrap(b), self._wrap(c)

    # ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    # Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    # O(log N) expected calls to ok and combine; makes no copies.
    #
    # Both return an index, never a Node or a value:
    #   firstFailRight(l, x)  the first i >= l where ok(rangeQuery(l, i), x) is false, or size() if there's none
    #   firstFailLeft(r, x)   the last i <= r where ok(rangeQuery(i, r), x) is false, or -1 if there's none
    # You get l (or r) back when ok already fails on that one element. ok holds on everything before the answer (i - 1
    # or i + 1 is the last good end; that's l - 1 or r + 1, an empty range, when you got l or r back).
    #
    # There's no counter to keep. A walk written by hand for the k-th one from l keeps one: seen = 0, skip a whole node
    # while seen + (its count) < k, then seen += (its count). The node ok gets is everything from l combined, so its
    # count already is seen plus the next piece, and ok is just:
    #     return node.cnt < x  (cnt: whatever field of your Node counts them, x: the k)
    #
    # With the example ok above:
    #   j = tr.firstFailRight(l, x) - 1  the longest a[l..j] with sum <= x (j = l - 1: a[l] alone is over)
    #   j = tr.firstFailLeft(r, x) + 1   the longest a[j..r] with sum <= x (j = r + 1: a[r] alone is over)
    #
    # the first i >= l where ok(rangeQuery(l, i), x) is false, or size(); needs 0 <= l < size(), else IndexError
    def firstFailRight(self, l, x):
        if not 0 <= l < self.size():
            raise IndexError("firstFailRight: needs 0 <= l < size()")
        P, combine = PersistentLazyTreap, self.combine
        none = P._NO_TAG
        acc = None  # the Node of everything absorbed so far, a[l..]; None until the first piece

        # the first fail among t's items from its item s on (s <= 0: all of them), counted inside t; t's size if none.
        # t is read with a flip and a tag (g, or _NO_TAG) pending from above, like _rq (makes no copies)
        def walk(t, s, flipped, g):
            nonlocal acc
            sz = P._sz[t]
            if not t or s >= sz:  # empty, or all of it before l
                return sz
            if s <= 0:  # all of it in range: absorb it whole if ok still holds
                whole = self.reverse(P._agg[t]) if flipped else P._agg[t]
                if g is not none:
                    whole = self.apply(whole, g)
                cand = whole if acc is None else combine(acc, whole)
                if ok(cand, x):
                    acc = cand
                    return sz
            f = flipped != P._rev[t]
            # the children's pending: t's own tag, then the one from above
            own = P._lz[t]
            cg = g if own is none else own if g is none else self.compose(own, g)
            A, B = (P._R[t], P._L[t]) if flipped else (P._L[t], P._R[t])
            ls = P._sz[A]
            if s < ls:  # the left part first
                i = walk(A, s, f, cg)
                if i < ls:
                    return i
            if s <= ls:  # then t's own item
                me = P._self[t] if g is none else self.apply(P._self[t], g)
                cand = me if acc is None else combine(acc, me)
                if not ok(cand, x):
                    return ls
                acc = cand
            return ls + 1 + walk(B, s - ls - 1, f, cg)

        return walk(self.root, l, False, PersistentLazyTreap._NO_TAG)

    # the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < size(), else IndexError
    def firstFailLeft(self, r, x):
        if not 0 <= r < self.size():
            raise IndexError("firstFailLeft: needs 0 <= r < size()")
        P, combine = PersistentLazyTreap, self.combine
        none = P._NO_TAG
        acc = None  # the Node of everything absorbed so far, a[..r]; None until the first piece

        # the first fail going left among t's items from its item e down (e >= size - 1: all of them); -1 if none.
        # t is read with a flip and a tag (g, or _NO_TAG) pending from above, like _rq (makes no copies)
        def walk(t, e, flipped, g):
            nonlocal acc
            if not t or e < 0:  # empty, or all of it past r
                return -1
            if e >= P._sz[t] - 1:  # all of it in range: absorb it whole if ok still holds
                whole = self.reverse(P._agg[t]) if flipped else P._agg[t]
                if g is not none:
                    whole = self.apply(whole, g)
                cand = whole if acc is None else combine(whole, acc)
                if ok(cand, x):
                    acc = cand
                    return -1
            f = flipped != P._rev[t]
            # the children's pending: t's own tag, then the one from above
            own = P._lz[t]
            cg = g if own is none else own if g is none else self.compose(own, g)
            A, B = (P._R[t], P._L[t]) if flipped else (P._L[t], P._R[t])
            ls = P._sz[A]
            if e > ls:  # the right part first
                i = walk(B, e - ls - 1, f, cg)
                if i >= 0:
                    return ls + 1 + i
            if e >= ls:  # then t's own item
                me = P._self[t] if g is none else self.apply(P._self[t], g)
                cand = me if acc is None else combine(me, acc)
                if not ok(cand, x):
                    return ls
                acc = cand
            return walk(A, e, f, cg)

        return walk(self.root, r, False, PersistentLazyTreap._NO_TAG)
    # ---- end of walks ----
