# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/sparse-table-min-max-gcd-and-or-idx-mnL-mnR-mxL-mxR/template.py
# @operations: andAll gcdAll maxAll minAll orAll pointGet rangeAndQuery rangeGcd rangeMax rangeMaxLeftmostIdx rangeMaxRightmostIdx rangeMin rangeMinLeftmostIdx rangeMinRightmostIdx rangeOrQuery
# @data-structure-type: sparse-table
# @complexities:
#   pointGet: 1
#   rangeAndQuery: 1
#   rangeGcd: log(U) ?
#   rangeMax: 1
#   rangeMaxLeftmostIdx: 1
#   rangeMaxRightmostIdx: 1
#   rangeMin: 1
#   rangeMinLeftmostIdx: 1
#   rangeMinRightmostIdx: 1
#   rangeOrQuery: 1
#   minAll: 1
#   maxAll: 1
#   gcdAll: log(U) ?
#   andAll: 1
#   orAll: 1
#   build: N*log(N)*log(U) ?
# @memory:
#   layout: none
#   node: a[1*N] mnL[1*N*log(N)] mnR[1*N*log(N)] mxL[1*N*log(N)] mxR[1*N*log(N)] g[1*N*log(N)] an[1*N*log(N)] orr[1*N*log(N)]
#   tags: none
#   other: none
#   note: the array, then per aggregate log(N) levels of up to N entries; an aggregate with a stored index keeps positions instead of values

# Static range min, max, gcd, AND and OR, plus the leftmost index of the min (mnL), the rightmost index of the min
# (mnR), the leftmost index of the max (mxL) and the rightmost index of the max (mxR), all O(1). Level k of a table
# covers every window of 2^k values; a range is the combine of the two largest power-of-two windows that fit, one
# starting at l and one ending at r (they overlap, which is fine for these). An aggregate with a stored index keeps
# the position of its min / max per window instead of the value, and reads the value from the array; on a tie the
# left window wins for the leftmost index, the right one for the rightmost. No updates. All indices 0-based, ranges
# inclusive. A gcd is a Euclid run, O(log U), so rangeGcd costs one of those and the build N log N of them.
from math import gcd


class SparseMinMaxGcdAndOrIdx:
    # O(N log N) -- arr: the array (a list)
    def __init__(self, arr):
        self.n = n = len(arr)
        self.a = a = list(arr)
        # mnL[k][p]: the leftmost position of the min of arr[p .. p + 2^k - 1]
        self.mnL = t = [list(range(n))]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([i if a[i] <= a[j] else j for i, j in zip(prev, prev[half:])])
            half *= 2
        # mnR[k][p]: the rightmost position of the min of arr[p .. p + 2^k - 1]
        self.mnR = t = [list(range(n))]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([i if a[i] < a[j] else j for i, j in zip(prev, prev[half:])])
            half *= 2
        # mxL[k][p]: the leftmost position of the max of arr[p .. p + 2^k - 1]
        self.mxL = t = [list(range(n))]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([i if a[i] >= a[j] else j for i, j in zip(prev, prev[half:])])
            half *= 2
        # mxR[k][p]: the rightmost position of the max of arr[p .. p + 2^k - 1]
        self.mxR = t = [list(range(n))]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([i if a[i] > a[j] else j for i, j in zip(prev, prev[half:])])
            half *= 2
        # g[k][i]: the gcd of arr[i .. i + 2^k - 1]
        self.g = t = [a]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([gcd(a, b) for a, b in zip(prev, prev[half:])])
            half *= 2
        # an[k][i]: the AND of arr[i .. i + 2^k - 1]
        self.an = t = [a]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([a & b for a, b in zip(prev, prev[half:])])
            half *= 2
        # orr[k][i]: the OR of arr[i .. i + 2^k - 1]
        self.orr = t = [a]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([a | b for a, b in zip(prev, prev[half:])])
            half *= 2

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.a[i]

    # O(1) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row, a = self.mnL[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return a[i] if a[i] <= a[j] else a[j]

    # O(1) -- the leftmost i in [l, r] where a[i] is the min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMinLeftmostIdx(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMinLeftmostIdx: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row, a = self.mnL[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return i if a[i] <= a[j] else j

    # O(1) -- the rightmost i in [l, r] where a[i] is the min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMinRightmostIdx(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMinRightmostIdx: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row, a = self.mnR[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return i if a[i] < a[j] else j

    # O(1) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row, a = self.mxL[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return a[i] if a[i] >= a[j] else a[j]

    # O(1) -- the leftmost i in [l, r] where a[i] is the max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMaxLeftmostIdx(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMaxLeftmostIdx: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row, a = self.mxL[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return i if a[i] >= a[j] else j

    # O(1) -- the rightmost i in [l, r] where a[i] is the max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMaxRightmostIdx(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMaxRightmostIdx: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row, a = self.mxR[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return i if a[i] > a[j] else j

    # O(log U) -- gcd of |a[l]|, ..., |a[r]| (0 only if all are 0); needs 0 <= l <= r < n, else IndexError
    def rangeGcd(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeGcd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row = self.g[k]
        a, b = row[l], row[r - (1 << k) + 1]
        return gcd(a, b)

    # O(1) -- a[l] & ... & a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeAndQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAndQuery: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row = self.an[k]
        a, b = row[l], row[r - (1 << k) + 1]
        return a & b

    # O(1) -- a[l] | ... | a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeOrQuery(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeOrQuery: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        k = (r - l + 1).bit_length() - 1
        row = self.orr[k]
        a, b = row[l], row[r - (1 << k) + 1]
        return a | b

    # O(1) -- min of the whole array a[0..n-1] (rangeMin(0, n - 1)); needs n >= 1, else raises IndexError
    def minAll(self):
        if self.n < 1:
            raise IndexError("minAll: needs n >= 1")
        return self.rangeMin(0, self.n - 1)

    # O(1) -- max of the whole array a[0..n-1] (rangeMax(0, n - 1)); needs n >= 1, else raises IndexError
    def maxAll(self):
        if self.n < 1:
            raise IndexError("maxAll: needs n >= 1")
        return self.rangeMax(0, self.n - 1)

    # O(log(U) ?) -- gcd of the whole array a[0..n-1] (rangeGcd(0, n - 1)); needs n >= 1, else raises IndexError
    def gcdAll(self):
        if self.n < 1:
            raise IndexError("gcdAll: needs n >= 1")
        return self.rangeGcd(0, self.n - 1)

    # O(1) -- AND of the whole array a[0..n-1] (rangeAndQuery(0, n - 1)); needs n >= 1, else raises IndexError
    def andAll(self):
        if self.n < 1:
            raise IndexError("andAll: needs n >= 1")
        return self.rangeAndQuery(0, self.n - 1)

    # O(1) -- OR of the whole array a[0..n-1] (rangeOrQuery(0, n - 1)); needs n >= 1, else raises IndexError
    def orAll(self):
        if self.n < 1:
            raise IndexError("orAll: needs n >= 1")
        return self.rangeOrQuery(0, self.n - 1)
