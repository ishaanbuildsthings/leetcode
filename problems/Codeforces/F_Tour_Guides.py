# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericSeg.py

# e.g. int, str, tuple, ...
RawVal = int

fmin = lambda x, y: x if x < y else y

# or can replace this Node type with an entire Node class and it works
Node = tuple # holds (min, width)


def leaf(v: RawVal, i: int) -> Node:
    return (v, 1)


def combine(left: Node, right: Node) -> Node:
    nmin = fmin(left[0], right[0])
    nwidth = left[1] + right[1]
    return (nmin, nwidth)


# The condition the walks test. node: the combined Node of the range a walk has grown so far (a[l..i] for
# firstFailRight, a[i..r] for firstFailLeft), the same Node rangeQuery returns. x: what you passed to the walk (a bound,
# a k, a budget, ...). As the range grows, ok must hold for a while and then fail for good.
def ok(node: Node, x) -> bool:
    return node[0] > node[1]


class Seg:
    def __init__(self, a, leaf, combine):
        self.n = n = len(a)
        self.cap = cap = 1 << max(0, (n - 1).bit_length())
        self.leaf, self.combine = leaf, combine
        # None: a node over the padding past n only
        self.t = t = [None] * cap + [leaf(v, i) for i, v in enumerate(a)] + [None] * (cap - n)
        for k in range(cap - 1, 0, -1):
            t[k] = t[2 * k] if t[2 * k + 1] is None else combine(t[2 * k], t[2 * k + 1])

    # how many elements
    def size(self):
        return self.n

    # the node of a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError("pointGet: needs 0 <= i < n")
        return self.t[self.cap + i]

    # a[i] = val; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, val):
        if not 0 <= i < self.n:
            raise IndexError("pointAssign: needs 0 <= i < n")
        t, combine = self.t, self.combine
        k = self.cap + i
        t[k] = self.leaf(val, i)
        k >>= 1
        while k:
            t[k] = t[2 * k] if t[2 * k + 1] is None else combine(t[2 * k], t[2 * k + 1])
            k >>= 1

    # the node of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeQuery: needs 0 <= l <= r < n")
        t, combine = self.t, self.combine
        sl = sr = None
        l += self.cap
        r += self.cap + 1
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
            m = (nl + nr) // 2  # cut by r, or ok fails somewhere inside: the right half first
            i = walk(2 * k + 1, m + 1, nr)
            return i if i >= 0 else walk(2 * k, nl, m)

        return walk(1, 0, self.cap - 1)


DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

t = int(input())

def solve():
    debug('------------')
    n = int(input())
    A = list(map(int,input().split()))
    debug(f'{A=}')
    res = 0
    seg = Seg(A, leaf, combine)

    i = 0
    while i < n:
        firstIdx = seg.firstFailRight(i, 0)
        if firstIdx == n:
            break
        res += 1
        i = firstIdx + 1
    
    print(res)

for _ in range(t):
    solve()