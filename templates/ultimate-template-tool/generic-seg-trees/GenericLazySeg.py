# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericLazySeg.py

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


class LazySeg:
    _NO_TAG = object()  # a pending-tag slot with nothing pending (so any tag value works, None too)

    def __init__(self, a, leaf, combine, apply, compose):
        self.n = n = len(a)
        self.cap = cap = 1 << max(0, (n - 1).bit_length())
        self.lg = cap.bit_length() - 1
        self.leaf, self.combine, self.apply, self.compose = leaf, combine, apply, compose
        # None: a node over the padding past n only
        self.t = t = [None] * cap + [leaf(v, i) for i, v in enumerate(a)] + [None] * (cap - n)
        # lz[k]: the tag pending for node k's children
        self.lz = [LazySeg._NO_TAG] * cap
        for k in range(cap - 1, 0, -1):
            t[k] = t[2 * k] if t[2 * k + 1] is None else combine(t[2 * k], t[2 * k + 1])

    def _applyAt(self, k, tag):
        t = self.t
        if t[k] is None:
            return
        t[k] = self.apply(t[k], tag)
        if k < self.cap:
            lz = self.lz
            lz[k] = tag if lz[k] is LazySeg._NO_TAG else self.compose(lz[k], tag)

    def _push(self, k):
        tag = self.lz[k]
        if tag is not LazySeg._NO_TAG:
            self._applyAt(2 * k, tag)
            self._applyAt(2 * k + 1, tag)
            self.lz[k] = LazySeg._NO_TAG

    def _pull(self, k):
        t = self.t
        t[k] = t[2 * k] if t[2 * k + 1] is None else self.combine(t[2 * k], t[2 * k + 1])

    # pushes the tags above the leaf range [l, r) (l and r already offset by cap)
    def _pushAbove(self, l, r):
        for i in range(self.lg, 0, -1):
            if (l >> i) << i != l:
                self._push(l >> i)
            if (r >> i) << i != r:
                self._push((r - 1) >> i)

    # how many elements
    def size(self):
        return self.n

    # the node of a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError("pointGet: needs 0 <= i < n")
        k = self.cap + i
        for j in range(self.lg, 0, -1):
            self._push(k >> j)
        return self.t[k]

    # a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError("pointAssign: needs 0 <= i < n")
        k = self.cap + i
        for j in range(self.lg, 0, -1):
            self._push(k >> j)
        self.t[k] = self.leaf(val, i)
        for j in range(1, self.lg + 1):
            self._pull(k >> j)

    # the node of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeQuery: needs 0 <= l <= r < n")
        l += self.cap
        r += self.cap + 1
        self._pushAbove(l, r)
        t, combine = self.t, self.combine
        sl = sr = None
        while l < r:
            if l & 1:
                sl = t[l] if sl is None else combine(sl, t[l])
                l += 1
            if r & 1:
                r -= 1
                sr = t[r] if sr is None else combine(t[r], sr)
            l >>= 1
            r >>= 1
        if sl is None:
            return sr
        if sr is None:
            return sl
        return combine(sl, sr)

    # the node of the whole array; needs n >= 1, else IndexError
    def rangeQueryAll(self):
        if self.n == 0:
            raise IndexError("rangeQueryAll: needs n >= 1")
        return self.t[1]

    # every element's node, left to right: [pointGet(0), ..., pointGet(n - 1)]; O(N), where n pointGets cost N log N.
    # Pushes every pending tag down to the leaves first
    def getAll(self):
        for k in range(1, self.cap):
            self._push(k)
        return self.t[self.cap:self.cap + self.n]

    # tag applied to every element of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeUpdate(self, l, r, tag):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeUpdate: needs 0 <= l <= r < n")
        l += self.cap
        r += self.cap + 1
        self._pushAbove(l, r)
        a, b = l, r
        while a < b:
            if a & 1:
                self._applyAt(a, tag)
                a += 1
            if b & 1:
                b -= 1
                self._applyAt(b, tag)
            a >>= 1
            b >>= 1
        for i in range(1, self.lg + 1):
            if (l >> i) << i != l:
                self._pull(l >> i)
            if (r >> i) << i != r:
                self._pull((r - 1) >> i)

    # ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    # Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    # O(log N) calls to ok and combine.
    #
    # Both return an index, never a Node or a value:
    #   firstFailRight(l, x)  the first i >= l where ok(rangeQuery(l, i), x) is false, or n if there's none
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
    #   seg.firstFailRight(l, x)  the first i >= l with a[i] < x (n if none)
    #   seg.firstFailLeft(r, x)   the last i <= r with a[i] < x (-1 if none)
    # Other oks for the example Node:
    #   return node[0] <= x  (the sum so far: with every a[i] >= 0 it only grows)
    #     j = seg.firstFailRight(l, x) - 1  the longest a[l..j] with sum <= x (j = l - 1: a[l] alone is over)
    #     j = seg.firstFailLeft(r, x) + 1   the longest a[j..r] with sum <= x (j = r + 1: a[r] alone is over)
    #
    # the first i >= l where ok(rangeQuery(l, i), x) is false, or n; needs 0 <= l < n, else IndexError
    def firstFailRight(self, l, x):
        if not 0 <= l < self.n:
            raise IndexError("firstFailRight: needs 0 <= l < n")
        t, combine, n = self.t, self.combine, self.n
        acc = None  # the Node of everything absorbed so far, a[l..]; None until the first piece

        def walk(k, nl, nr):  # node k covers nl..nr
            nonlocal acc
            if nr < l or t[k] is None:  # all of it before l, or all of it padding past n
                return n
            if l <= nl:  # all of it in range: absorb it whole if ok still holds
                cand = t[k] if acc is None else combine(acc, t[k])
                if ok(cand, x):
                    acc = cand
                    return n
                if nl == nr:  # a single element, and ok fails on it
                    return nl
            self._push(k)
            m = (nl + nr) // 2  # cut by l, or ok fails somewhere inside: the left half first
            i = walk(2 * k, nl, m)
            return i if i < n else walk(2 * k + 1, m + 1, nr)

        return walk(1, 0, self.cap - 1)

    # the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < n, else IndexError
    def firstFailLeft(self, r, x):
        if not 0 <= r < self.n:
            raise IndexError("firstFailLeft: needs 0 <= r < n")
        t, combine = self.t, self.combine
        acc = None  # the Node of everything absorbed so far, a[..r]; None until the first piece

        def walk(k, nl, nr):  # node k covers nl..nr
            nonlocal acc
            if nl > r:  # all of it past r (the padding too)
                return -1
            if nr <= r:  # all of it in range: absorb it whole if ok still holds
                cand = t[k] if acc is None else combine(t[k], acc)
                if ok(cand, x):
                    acc = cand
                    return -1
                if nl == nr:  # a single element, and ok fails on it
                    return nl
            self._push(k)
            m = (nl + nr) // 2  # cut by r, or ok fails somewhere inside: the right half first
            i = walk(2 * k + 1, m + 1, nr)
            return i if i >= 0 else walk(2 * k, nl, m)

        return walk(1, 0, self.cap - 1)
    # ---- end of walks ----
