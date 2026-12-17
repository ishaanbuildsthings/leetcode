# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericSeg.py

# e.g. int, str, tuple, ...
RawVal = int

# or can replace this Node type with an entire Node class and it works
# Node = tuple

class Node:
    def __init__(self, ones, zeroes, movesToMakeZeroesCrossLeft, movesToMakeZeroesCrossRight):
        self.ones = ones
        self.zeroes = zeroes
        self.movesToMakeZeroesCrossLeft = movesToMakeZeroesCrossLeft
        self.movesToMakeZeroesCrossRight = movesToMakeZeroesCrossRight



def leaf(v: RawVal, i: int) -> Node:
    if v == 0:
        return Node(0, 1, 0, 0)
    return Node(1, 0, 0, 0)


def combine(left: Node, right: Node) -> Node:
    nOnes = left.ones + right.ones
    nZeroes = left.zeroes + right.zeroes
    nZeroesGoLeft = left.movesToMakeZeroesCrossLeft + (right.zeroes * left.ones) + right.movesToMakeZeroesCrossLeft
    nZeroesCrossRight = right.movesToMakeZeroesCrossRight + (left.zeroes * right.ones) + left.movesToMakeZeroesCrossRight
    return Node(nOnes, nZeroes, nZeroesGoLeft, nZeroesCrossRight)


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
            return 0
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

class Solution:
    def minMoves(self, nums: List[int], k: int) -> int:
        
        # for some window l...r with K ones
        # find the middle 1, all 0s on the left will be evicted out the left
        # all 0s on the right will evict out the right
        # for each 0, we need to know how many 1s it would pass over
        # specifically the sum as they evict left and right

        # can do this with prefix sums normalized against index 0, so pretend each 0
        # walks all the way to the start, and refund the extra

        # or can use a segment tree

        seg = Seg(nums, leaf, combine)
        l = r = 0
        n = len(nums)
        res = inf
        oneIdxs = deque()
        while r < n:
            gain = nums[r]
            if gain == 0:
                r += 1
                continue
            oneIdxs.append(r)
            while len(oneIdxs) >= k:
                l = oneIdxs[0]
                m = oneIdxs[len(oneIdxs) // 2]
                # things in l...m go left
                # things in m...r go right
                score = seg.rangeQuery(l, m).movesToMakeZeroesCrossLeft + seg.rangeQuery(m, r).movesToMakeZeroesCrossRight
                res = min(res, score)
                oneIdxs.popleft()

            r += 1
        
        return res

        