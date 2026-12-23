# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSumStartingAtIdx0-maxSuffixSumEndingAtLastIdx-minPrefixSumStartingAtIdx0-minSuffixSumEndingAtLastIdx-pointGet-rangeSum/template.py

# @operations: addAll getAll maxPrefixSumStartingAtIdx0 maxSuffixSumEndingAtLastIdx minPrefixSumStartingAtIdx0 minSuffixSumEndingAtLastIdx pointGet rangeSum sumAll
# @data-structure-type: convex-hull
# @complexities:
#   addAll: 1
#   getAll: N
#   maxPrefixSumStartingAtIdx0: log(N)
#   maxSuffixSumEndingAtLastIdx: log(N)
#   minPrefixSumStartingAtIdx0: log(N)
#   minSuffixSumEndingAtLastIdx: log(N)
#   pointGet: 1
#   rangeSum: 1
#   sumAll: 1
#   build: N
# @memory:
#   layout: none
#   node: up[1*N] lo[1*N]
#   tags: none
#   other: P[1*N]
#   note: the prefix sums as built, plus the upper / lower hull of the points (i + 1, P[i]) for i < n - 1; addAll only moves the query direction

# Best prefix / suffix sum of the whole array: max / min over i of a[0] + ... + a[i] or of a[i] + ... + a[n - 1], with
# addAll(v) (a[i] += v for every i).
# Why it works: adding v to every a[i] adds v * (i + 1) to the prefix sum P[i]. With added = the total of every addAll
# so far, P[i] = P0[i] + added * (i + 1), where P0 is the prefix sums you built with. The points (i + 1, P0[i]) never
# move, so the best P[i] is the hull point furthest in the direction (added, 1): the max is on the upper hull, the min
# on the lower hull, found by binary search. A suffix sum is a[i] + ... + a[n - 1] = P[n - 1] - P[i - 1] (P[-1] = 0), so
# the min suffix sum comes from the max prefix sums and the max suffix sum from the min ones: one hull serves both. The
# hulls hold P[0..n-2]; P[n - 1] (the whole sum) is kept apart, since prefixes need it and suffixes must skip it. Adds
# may have any sign, in any order. Values: any numbers (Python ints never overflow). For max / min over a range
# a[l..r], or for adds to a range, see the other prefix sum templates.


class PrefixSumHull:
    __slots__ = ("n", "P", "added", "up", "lo")

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.added = 0  # the total of every addAll so far
        self.P = P = [0] * n  # P[i] = arr[0] + ... + arr[i], as built (before any add)
        s = 0
        for i, v in enumerate(arr):
            s += v
            P[i] = s
        self.up = self._hull(1)  # indices on the upper hull of P[0..n-2], left to right
        self.lo = self._hull(-1)  # indices on the lower hull of P[0..n-2], left to right

    def _hull(self, sign):  # the upper (sign 1) or lower (sign -1) hull of the points (i + 1, P[i]) for i < n - 1
        P, h = self.P, []
        for i in range(self.n - 1):
            # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (P[i] - P[h[-2]])
                - (P[h[-1]] - P[h[-2]]) * (i - h[-2])) >= 0:
                h.pop()
            h.append(i)
        return h

    def _at(self, i):  # P[i] now
        return self.P[i] + self.added * (i + 1)

    def _best(self, h, sign, res):  # the better of res and the best P[i] now on the hull h (max: sign 1, min: -1)
        if not h:
            return res
        P, d = self.P, self.added
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (P[j] - P[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        v = self._at(h[lo])
        return v if sign * (v - res) > 0 else res

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.added += v

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._at(i) - (self._at(i - 1) if i else 0)

    # O(1) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - (self._at(l - 1) if l else 0)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self._at(self.n - 1)

    # O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    def maxPrefixSumStartingAtIdx0(self):
        return self._best(self.up, 1, self._at(self.n - 1))

    # O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def minSuffixSumEndingAtLastIdx(self):
        return self._at(self.n - 1) - self._best(self.up, 1, 0)

    # O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    def minPrefixSumStartingAtIdx0(self):
        return self._best(self.lo, -1, self._at(self.n - 1))

    # O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def maxSuffixSumEndingAtLastIdx(self):
        return self._at(self.n - 1) - self._best(self.lo, -1, 0)

    # O(N) -- the whole array as it is now
    def getAll(self):
        P, d = self.P, self.added
        return [P[i] - (P[i - 1] if i else 0) + d for i in range(self.n)]
