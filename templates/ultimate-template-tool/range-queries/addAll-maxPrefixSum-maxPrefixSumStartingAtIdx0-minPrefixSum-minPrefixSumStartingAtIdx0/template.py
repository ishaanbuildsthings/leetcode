# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-minPrefixSum-minPrefixSumStartingAtIdx0/template.py

# @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 minPrefixSum minPrefixSumStartingAtIdx0
# @data-structure-type: hull-tree
# @complexities:
#   addAll: 1
#   getAll: N
#   maxPrefixSum: log^2(N)
#   maxPrefixSumStartingAtIdx0: log(N)
#   minPrefixSum: log^2(N)
#   minPrefixSumStartingAtIdx0: log(N)
#   build: N*log(N)
# @memory:
#   layout: pow2-iterative
#   node: up[1*N*log(N)] lo[1*N*log(N)]
#   tags: none
#   other: P[1*N] upSt[4*N] loSt[4*N]
#   note: each node keeps the hull of its own points (i + 1, P[i]), so every level holds at most N points; one list per node (the St entries count those lists)

# Best prefix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i], with addAll(v) (a[i] += v for every i).
# Why it works: adding v to every a[i] adds v * (i + 1) to the prefix sum P[i]. With added = the total of every addAll
# so far, P[i] = P0[i] + added * (i + 1), where P0 is the prefix sums you built with, and the best prefix sum of a[l..r]
# is max(P[l..r]) - P[l - 1]. The points (i + 1, P0[i]) never move: each node of a pow2 seg tree keeps the hull of its
# own points (upper for max, lower for min), and a query asks the O(log N) nodes covering l..r for their best point in
# the direction (added, 1), by binary search on each hull. Adds may have any sign, in any order. The whole-array queries
# read only the root's hull. Values: any numbers (Python ints never overflow). For adds to a range, see the kinetic or
# sqrt prefix sum templates.


class PrefixSumHullTree:
    __slots__ = ("n", "size", "P", "added", "up", "lo")

    # O(NlogN)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.added = 0  # the total of every addAll so far
        self.P = P = [0] * n  # P[i] = arr[0] + ... + arr[i], as built (before any add)
        s = 0
        for i, v in enumerate(arr):
            s += v
            P[i] = s
        size = 1
        while size < n:
            size *= 2
        self.size = size
        self.up = self._build(1)  # up[x]: indices on node x's upper hull, left to right
        self.lo = self._build(-1)  # lo[x]: the same for its lower hull

    def _build(self, sign):
        P, size = self.P, self.size
        hulls = [[] for _ in range(2 * size)]
        for i in range(self.n):
            hulls[size + i] = [i]
        for x in range(size - 1, 0, -1):
            h = []
            for i in hulls[2 * x] + hulls[2 * x + 1]:  # (the left child's points all come first)
                # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to
                # i
                while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (P[i] - P[h[-2]])
                    - (P[h[-1]] - P[h[-2]]) * (i - h[-2])) >= 0:
                    h.pop()
                h.append(i)
            hulls[x] = h
        return hulls

    def _at(self, i):  # P[i] now
        return self.P[i] + self.added * (i + 1)

    def _best(self, h, sign):  # max (sign 1) / min (sign -1) of P[i] now over the hull h
        P, d = self.P, self.added
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (P[j] - P[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        i = h[lo]
        return P[i] + d * (i + 1)

    def _rangeBest(self, hulls, l, r, sign):  # max / min of P[i] now over l <= i <= r
        res = None
        l += self.size
        r += self.size + 1
        while l < r:
            if l & 1:
                v = self._best(hulls[l], sign)
                res = v if res is None or sign * (v - res) > 0 else res
                l += 1
            if r & 1:
                r -= 1
                v = self._best(hulls[r], sign)
                res = v if res is None or sign * (v - res) > 0 else res
            l >>= 1
            r >>= 1
        return res

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.added += v

    # O(log^2 N) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._rangeBest(self.up, l, r, 1) - (self._at(l - 1) if l else 0)

    # O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    def maxPrefixSumStartingAtIdx0(self):
        return self._best(self.up[1], 1)

    # O(log^2 N) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._rangeBest(self.lo, l, r, -1) - (self._at(l - 1) if l else 0)

    # O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    def minPrefixSumStartingAtIdx0(self):
        return self._best(self.lo[1], -1)

    # O(N) -- the whole array as it is now
    def getAll(self):
        P, d = self.P, self.added
        return [P[i] - (P[i - 1] if i else 0) + d for i in range(self.n)]
