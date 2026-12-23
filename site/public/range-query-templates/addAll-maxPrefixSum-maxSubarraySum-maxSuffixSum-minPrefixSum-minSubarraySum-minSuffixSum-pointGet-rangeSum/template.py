# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointGet-rangeSum/template.py

# @operations: addAll getAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointGet rangeSum sumAll
# @data-structure-type: hull-tree
# @complexities:
#   addAll: 1
#   getAll: N
#   maxPrefixSum: log^2(N)
#   maxSubarraySum: log^2(N)
#   maxSuffixSum: log^2(N)
#   minPrefixSum: log^2(N)
#   minSubarraySum: log^2(N)
#   minSuffixSum: log^2(N)
#   pointGet: 1
#   rangeSum: 1
#   sumAll: 1
#   build: N*log(N)
# @memory:
#   layout: pow2-iterative
#   node: Q[1*N] maxPreJ[1*N*log(N)] maxSufJ[1*N*log(N)] maxBestK[1*N*log(N)] maxBestV[1*N*log(N)] maxSizes[6*N] minPreJ[1*N*log(N)] minSufJ[1*N*log(N)] minBestK[1*N*log(N)] minBestV[1*N*log(N)] minSizes[6*N]
#   tags: none
#   other: none
#   note: Q: prefix sums as built; per side and level, every node's prefix / suffix hull points (as indices into Q) and subarray hull points (length, sum), plus per node the three hull sizes

# Best subarray / prefix / suffix sum of any range with addAll (any sign): O(1) adds, O(log^2 N) queries.
# Why: if every element gained t, a sum of length k gained t * k, so a node's best subarray sum is the max over k of
# best[k] + t * k: the upper hull of the points (k, best[k]) answers that by binary search for any t. Every seg tree
# node keeps that hull, built from its children: its best of each length is in the left child, in the right child, or a
# suffix of the left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the children's
# suffix and prefix hulls. A prefix of a node ending at j is Q[j] - Q[start] (Q: prefix sums of the array you built
# with), so its prefix hull is the hull of the points (j, Q[j]); the suffix hull uses (j, -Q[j]). A query splits l..r
# into O(log N) nodes and asks each one's hulls. Node x at level s keeps its hulls in level s's lists, from index
# (its first index). The min side keeps every sum negated, so it takes maxes too. Values: any numbers (Python ints never
# overflow).


class SubarraySumHullTree:
    __slots__ = ("n", "size", "log", "Q", "t", "sides")

    # O(N log N)
    def __init__(self, arr):
        n = self.n = len(arr)
        size, log = 1, 0
        while size < n:
            size *= 2
            log += 1
        self.size, self.log = size, log
        self.Q = Q = [0] * (n + 1)  # Q[j] = arr[0] + ... + arr[j - 1]
        for i, v in enumerate(arr):
            Q[i + 1] = Q[i] + v
        self.t = 0  # the total of every addAll so far
        self.sides = [self._side(1), self._side(-1)]  # the max side, then the min side (kept negated)
        for side in self.sides:
            self._build(side)

    def _side(self, sg):
        # (sg, preJ, sufJ, bestK, bestV, preC, sufC, bestC): per level the hull points, per node counts
        L, n, nodes = self.log + 1, self.n, 2 * self.size
        return (sg, [[0] * n for _ in range(L)], [[0] * n for _ in range(L)], [[0] * n for _ in range(L)],
                [[0] * n for _ in range(L)], [0] * nodes, [0] * nodes, [0] * nodes)

    @staticmethod
    def _hull(pts):  # the upper hull of points (k, v) sorted by k (for equal k, the last one counts)
        h = []
        for k, v in pts:
            if h and h[-1][0] == k:
                h.pop()
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (v - h[-2][1]) - (h[-1][1] - h[-2][1]) * (k - h[-2][0]) >= 0:
                h.pop()
            h.append((k, v))
        return h

    @staticmethod
    def _mink(P, Q):  # the Minkowski sum of two upper hulls: take the steeper next edge of the two each step
        i = j = 0
        out = [(P[0][0] + Q[0][0], P[0][1] + Q[0][1])]
        while i < len(P) - 1 or j < len(Q) - 1:
            if j == len(Q) - 1 or i < len(P) - 1 and \
                    (P[i + 1][1] - P[i][1]) * (Q[j + 1][0] - Q[j][0]) >= (Q[j + 1][1] - Q[j][1]) * (P[i + 1][0]
                        - P[i][0]):
                i += 1
            else:
                j += 1
            out.append((P[i][0] + Q[j][0], P[i][1] + Q[j][1]))
        return out

    def _hullJ(self, lo, hi, w):  # the upper hull of the points (j, w * Q[j]) for lo <= j <= hi, as a list of j
        Q, h = self.Q, []
        for j in range(lo, hi + 1):
            while len(h) >= 2 and (h[-1] - h[-2]) * (w * Q[j] - w * Q[h[-2]]) - (w * Q[h[-1]] - w * Q[h[-2]]) * (j
                - h[-2]) >= 0:
                h.pop()
            h.append(j)
        return h

    def _build(self, side):
        sg, preJ, sufJ, bestK, bestV, preC, sufC, bestC = side
        size, n, Q = self.size, self.n, self.Q
        hull, mink = self._hull, self._mink
        for s in range(self.log + 1):
            for x in range(size >> s, (2 * size) >> s):
                st = (x << s) - size
                if st >= n:
                    continue
                en = min(st + (1 << s), n) - 1
                p = self._hullJ(st + 1, en + 1, sg)  # prefixes st..j-1: Q[j] - Q[st]
                q = self._hullJ(st, en, -sg)  # suffixes j..en: Q[en + 1] - Q[j]
                preJ[s][st:st + len(p)], preC[x] = p, len(p)
                sufJ[s][st:st + len(q)], sufC[x] = q, len(q)
                if s == 0:
                    best = [(1, sg * (Q[st + 1] - Q[st]))]
                elif st + (1 << (s - 1)) >= n:  # nothing on the right: the left child's hull
                    c = bestC[2 * x]
                    best = list(zip(bestK[s - 1][st:st + c], bestV[s - 1][st:st + c]))
                else:  # the left child's, the right child's, and (a suffix of the left) + (a prefix of the right)
                    m, c = st + (1 << (s - 1)), bestC[2 * x]
                    left = list(zip(bestK[s - 1][st:st + c], bestV[s - 1][st:st + c]))
                    c = bestC[2 * x + 1]
                    right = list(zip(bestK[s - 1][m:m + c], bestV[s - 1][m:m + c]))
                    sJ = sufJ[s - 1][st:st + sufC[2 * x]]
                    sufs = [(m - j, sg * (Q[m] - Q[j])) for j in reversed(sJ)]  # by length, shortest first
                    pJ = preJ[s - 1][m:m + preC[2 * x + 1]]
                    pres = [(j - m, sg * (Q[j] - Q[m])) for j in pJ]
                    best = hull(sorted(left + right + mink(sufs, pres)))
                bestK[s][st:st + len(best)] = [k for k, _ in best]
                bestV[s][st:st + len(best)] = [v for _, v in best]
                bestC[x] = len(best)

    def _peakJ(self, J, lo, hi, w, u):  # max of w * Q[j] + u * j over the hull points J[lo..hi]
        Q = self.Q
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = J[m], J[m + 1]
            if w * (Q[j] - Q[i]) + u * (j - i) > 0:
                lo = m + 1
            else:
                hi = m
        j = J[lo]
        return w * Q[j] + u * j

    def _node(self, x, s, side):  # node x's (total, best prefix, best suffix, best subarray on this side), now
        sg, preJ, sufJ, bestK, bestV, preC, sufC, bestC = side
        Q, t = self.Q, self.t
        st = (x << s) - self.size
        en = st + (1 << s) - 1
        u = sg * t
        pre = self._peakJ(preJ[s], st, st + preC[x] - 1, sg, u) - sg * Q[st] - u * st
        suf = sg * Q[en + 1] + u * (en + 1) + self._peakJ(sufJ[s], st, st + sufC[x] - 1, -sg, -u)
        K, V = bestK[s], bestV[s]
        lo, hi = st, st + bestC[x] - 1
        while lo < hi:
            m = (lo + hi) // 2
            if V[m + 1] - V[m] + u * (K[m + 1] - K[m]) > 0:
                lo = m + 1
            else:
                hi = m
        return Q[en + 1] - Q[st] + t * (en + 1 - st), pre, suf, V[lo] + u * K[lo]

    def _query(self, l, r, side, k):  # best prefix (k 1), suffix (2) or subarray (3) sum of l..r on this side
        sg, size = side[0], self.size
        left, right = [], []
        lo, hi, s = l + size, r + size + 1, 0
        while lo < hi:  # the O(log N) nodes covering l..r, left to right
            if lo & 1:
                left.append((lo, s))
                lo += 1
            if hi & 1:
                hi -= 1
                right.append((hi, s))
            lo, hi, s = lo >> 1, hi >> 1, s + 1
        res = None
        for x, s in left + right[::-1]:
            g = self._node(x, s, side)
            res = g if res is None else (res[0] + g[0], max(res[1], sg * res[0] + g[1]), max(g[2], sg * g[0] + res[2]),
                                         max(res[3], g[3], res[2] + g[1]))
        return res[k]

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.t += v

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.Q[i + 1] - self.Q[i] + self.t

    # O(1) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.Q[r + 1] - self.Q[l] + self.t * (r - l + 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.Q[self.n] + self.t * self.n

    # O(log^2 N) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def maxSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 3)

    # O(log^2 N) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 1)

    # O(log^2 N) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 2)

    # O(log^2 N) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def minSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 3)

    # O(log^2 N) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 1)

    # O(log^2 N) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 2)

    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self.Q[i + 1] - self.Q[i] + self.t for i in range(self.n)]
