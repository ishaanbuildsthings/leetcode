# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/convex-hull-arith-seq-both/template.py

# @operations: addAll addArithSeqAll getAll maxAll minAll pointGet
# @data-structure-type: convex-hull
# @complexities:
#   addAll: 1
#   addArithSeqAll: 1
#   getAll: N
#   maxAll: log(N)
#   minAll: log(N)
#   pointGet: 1
#   build: N
# @memory:
#   layout: none
#   node: A[1*N] up[1*N] lo[1*N]
#   tags: none
#   other: none
#   note: the values you built with and the hull of their points (i, A[i])

# Max / min of the whole array with addAll(v) and addArithSeqAll(start, step) (a[i] += start + step * i for every i).
# Why: with every add so far totalling g + gs * i at index i, a[i] = A[i] + g + gs * i, where A is the array you built
# with. The points (i, A[i]) never move, so the max is the upper hull point furthest in the direction (gs, 1) and the
# min is on the lower hull: a binary search on a hull kept once at build. Adds may have any sign, in any order. Values:
# any numbers (Python ints never overflow). For range max / min or point updates, see the hull bridge template.


class ArithSeqHull:
    __slots__ = ("n", "A", "g", "gs", "up", "lo")

    # O(N)
    def __init__(self, arr):
        self.n = len(arr)
        self.A = list(arr)
        self.g = self.gs = 0  # every add so far: index i gained g + gs * i
        self.up = self._hull(1)  # indices on the upper hull of the points (i, A[i]), left to right
        self.lo = self._hull(-1)  # the same for the lower hull

    def _hull(self, sign):  # the upper (sign 1) or lower (sign -1) hull's indices
        A, h = self.A, []
        for i in range(self.n):
            # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (A[i] - A[h[-2]])
                - (A[h[-1]] - A[h[-2]]) * (i - h[-2])) >= 0:
                h.pop()
            h.append(i)
        return h

    def _best(self, h, sign):  # max (sign 1, upper hull) / min (sign -1, lower hull) of a[i] now
        A, d = self.A, self.gs
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (A[j] - A[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        i = h[lo]
        return A[i] + self.g + d * i

    # O(1) -- a[i] += v for every i
    def addAll(self, v):
        self.g += v

    # O(1) -- a[i] += start + step * i for every i
    def addArithSeqAll(self, start, step):
        self.g += start
        self.gs += step

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.A[i] + self.g + self.gs * i

    # O(logN) -- max of the whole array
    def maxAll(self):
        return self._best(self.up, 1)

    # O(logN) -- min of the whole array
    def minAll(self):
        return self._best(self.lo, -1)

    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self.A[i] + self.g + self.gs * i for i in range(self.n)]
