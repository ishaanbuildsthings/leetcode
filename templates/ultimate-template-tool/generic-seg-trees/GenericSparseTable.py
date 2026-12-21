# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericSparseTable.py

# e.g. int, str, tuple, ...
RawVal = int

# or can replace this Node type with an entire Node class and it works
Node = tuple


def baseFn(v: RawVal, i: int) -> Node:
    # return (v, v)
    pass


# combine MUST be idempotent: combine(x, x) == x (min, max, gcd, lcm, AND, OR, ... but NOT sum or count)
def combine(left: Node, right: Node) -> Node:
    # return (min(left[0], right[0]), max(left[1], right[1]))
    pass

# ---- walks: ok, the condition firstFailRight / firstFailLeft test (the site's walks checkbox) ----
# The condition the walks test. node: the combined Node of the range a walk has grown so far (a[l..i] for
# firstFailRight, a[i..r] for firstFailLeft), the same Node rangeQuery returns. x: what you passed to the walk (a bound,
# a k, a budget, ...). As the range grows, ok must hold for a while and then fail for good.
def ok(node: Node, x) -> bool:
    # return node[1] <= x  # (every a[i] so far is <= x: the walks stop at the first a[i] > x)
    pass
# ---- end of walks ----


# A static array (no updates): O(N log N) build, O(1) rangeQuery (one combine call), O(N log N) Nodes of memory
class SparseTable:
    def __init__(self, a, baseFn, combine):
        self.n = n = len(a)
        self.combine = combine
        # t[j][i]: the Node of a[i..i + 2^j - 1], for every i with i + 2^j <= n
        self.t = t = [[baseFn(v, i) for i, v in enumerate(a)]]
        j = 1
        while 2 * (1 << (j - 1)) <= n:
            prev, half = t[-1], 1 << (j - 1)
            t.append([combine(prev[i], prev[i + half]) for i in range(n - 2 * half + 1)])
            j += 1

    # how many elements
    def size(self):
        return self.n

    # the Node of a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError("pointGet: needs 0 <= i < n")
        return self.t[0][i]

    # the Node of a[l..r]: the combine of the two largest power-of-two blocks starting at l and ending at r (they
    # overlap, which is why combine must be idempotent); needs 0 <= l <= r < n, else IndexError
    def rangeQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError("rangeQuery: needs 0 <= l <= r < n")
        j = (r - l + 1).bit_length() - 1
        row = self.t[j]
        if l + (1 << j) - 1 == r:
            return row[l]
        return self.combine(row[l], row[r - (1 << j) + 1])

    # the Node of the whole array; needs n >= 1, else IndexError
    def rangeQueryAll(self):
        if self.n == 0:
            raise IndexError("rangeQueryAll: needs n >= 1")
        return self.rangeQuery(0, self.n - 1)

    # ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    # Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    # O(log N) calls to ok and combine; any combine works here, not just idempotent ones (the pieces it combines never
    # overlap).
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
    #   st.firstFailRight(l, x)  the first i >= l with a[i] > x (n if none)
    #   st.firstFailLeft(r, x)   the last i <= r with a[i] > x (-1 if none)
    # Other oks for the example Node:
    #   return node[0] >= x  (every a[i] so far is >= x)
    #     st.firstFailRight(l, x)  the first i >= l with a[i] < x (n if none)
    #     st.firstFailLeft(r, x)   the last i <= r with a[i] < x (-1 if none)
    #
    # the first i >= l where ok(rangeQuery(l, i), x) is false, or n; needs 0 <= l < n, else IndexError
    def firstFailRight(self, l, x):
        if not 0 <= l < self.n:
            raise IndexError("firstFailRight: needs 0 <= l < n")
        t, combine, n = self.t, self.combine, self.n
        acc, i = None, l  # acc: the Node of a[l..i-1], everything absorbed so far (None until the first piece)
        for j in range(len(t) - 1, -1, -1):  # blocks of 2^j, the biggest first: each size is taken at most once
            if i + (1 << j) <= n:
                cand = t[j][i] if acc is None else combine(acc, t[j][i])
                if ok(cand, x):
                    acc, i = cand, i + (1 << j)
        return i

    # the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < n, else IndexError
    def firstFailLeft(self, r, x):
        if not 0 <= r < self.n:
            raise IndexError("firstFailLeft: needs 0 <= r < n")
        t, combine = self.t, self.combine
        acc, i = None, r  # acc: the Node of a[i+1..r], everything absorbed so far (None until the first piece)
        for j in range(len(t) - 1, -1, -1):  # blocks of 2^j, the biggest first: each size is taken at most once
            if i - (1 << j) + 1 >= 0:
                block = t[j][i - (1 << j) + 1]
                cand = block if acc is None else combine(block, acc)
                if ok(cand, x):
                    acc, i = cand, i - (1 << j)
        return i
    # ---- end of walks ----
