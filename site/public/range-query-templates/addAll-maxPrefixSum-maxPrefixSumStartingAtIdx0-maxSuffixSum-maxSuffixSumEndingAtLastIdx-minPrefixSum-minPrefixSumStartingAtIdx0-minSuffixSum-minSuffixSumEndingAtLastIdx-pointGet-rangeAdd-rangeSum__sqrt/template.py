# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum__sqrt/template.py

# @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx pointGet rangeAdd rangeSum sumAll
# @data-structure-type: sqrt
# @complexities:
#   addAll: 1
#   getAll: N
#   maxPrefixSum: sqrt(NlogN)
#   maxPrefixSumStartingAtIdx0: sqrt(NlogN)
#   maxSuffixSum: sqrt(NlogN)
#   maxSuffixSumEndingAtLastIdx: sqrt(NlogN)
#   minPrefixSum: sqrt(NlogN)
#   minPrefixSumStartingAtIdx0: sqrt(NlogN)
#   minSuffixSum: sqrt(NlogN)
#   minSuffixSumEndingAtLastIdx: sqrt(NlogN)
#   pointGet: 1
#   rangeAdd: sqrt(NlogN)
#   rangeSum: 1
#   sumAll: 1
#   build: N
# @memory:
#   layout: none
#   node: Q[1*N] up[1*N] lo[1*N]
#   tags: bh[1*sqrt(N/logN)] bc[1*sqrt(N/logN)]
#   other: none
#   note: blocks of about sqrt(N log N) prefix sums, each with its hull and a pending slope and constant
from math import isqrt


# Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
# rangeAdd(l, r, v) and addAll(v), adds of any sign in any order (the kinetic prefix sum template is faster while your
# adds keep one sign).
# Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
# best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
# one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
# suffix sums the min side. Blocks of about sqrt(N log N) prefix sums: each keeps base values Q, a pending slope bh and
# constant bc (P[i] = Q[i] + bh * (i + 1) + bc), and the hull of its points (i + 1, Q[i]). An add tags the blocks it
# covers whole and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of the
# whole ones. Values: any numbers (Python ints never overflow).


class SqrtPrefixSumHulls:
    __slots__ = ("n", "B", "Q", "bh", "bc", "gh", "up", "lo")

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.B = B = max(1, isqrt(n * n.bit_length()))  # block length
        self.Q = Q = [0] * n
        s = 0
        for i, v in enumerate(arr):
            s += v
            Q[i] = s
        nb = (n + B - 1) // B
        self.bh = [0] * nb  # pending slope: every P[i] in the block is Q[i] + (bh + gh) * (i + 1) + bc
        self.bc = [0] * nb
        self.gh = 0  # the pending slope of every block (addAll)
        self.up = [None] * nb  # indices on each block's upper hull, left to right
        self.lo = [None] * nb  # the same for the lower hull
        for b in range(nb):
            self._hulls(b)

    def _hulls(self, b):  # rebuild block b's hulls from Q
        Q, B = self.Q, self.B
        rng = range(b * B, min(self.n, (b + 1) * B))
        for sign in (1, -1):
            h = []
            for i in rng:
                # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to
                # i
                while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (Q[i] - Q[h[-2]])
                    - (Q[h[-1]] - Q[h[-2]]) * (i - h[-2])) >= 0:
                    h.pop()
                h.append(i)
            if sign > 0:
                self.up[b] = h
            else:
                self.lo[b] = h

    def _flush(self, b):  # fold block b's pending slope and constant into Q
        h, c = self.bh[b], self.bc[b]
        if h or c:
            Q = self.Q
            for i in range(b * self.B, min(self.n, (b + 1) * self.B)):
                Q[i] += h * (i + 1) + c
            self.bh[b] = self.bc[b] = 0

    def _at(self, i):  # P[i] now (P[-1] = 0)
        if i < 0:
            return 0
        b = i // self.B
        return self.Q[i] + (self.bh[b] + self.gh) * (i + 1) + self.bc[b]

    def _best(self, b, sign):  # max (sign 1) / min (sign -1) of P[i] now over block b
        Q, d = self.Q, self.bh[b] + self.gh
        h = self.up[b] if sign > 0 else self.lo[b]
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (Q[j] - Q[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        i = h[lo]
        return Q[i] + d * (i + 1) + self.bc[b]

    def _rangeBest(self, lo, hi, sign):  # max / min of P[i] now over lo <= i <= hi, for -1 <= lo <= hi (P[-1] = 0)
        vals = [0] if lo < 0 else []
        lo = max(lo, 0)
        if lo <= hi:
            B = self.B
            bl, br = lo // B, hi // B
            if bl == br:
                vals += [self._at(i) for i in range(lo, hi + 1)]
            else:
                vals += [self._at(i) for i in range(lo, (bl + 1) * B)] + [self._at(i) for i in range(br * B, hi + 1)]
                vals += [self._best(b, sign) for b in range(bl + 1, br)]
        return max(vals) if sign > 0 else min(vals)

    def _add(self, l, r, v):
        if v == 0:
            return
        Q, B, bh, bc = self.Q, self.B, self.bh, self.bc
        bl, br = l // B, r // B
        for b in {bl, br}:  # the cut blocks: change Q itself, then rebuild their hulls
            self._flush(b)
            for i in range(max(l, b * B), min(self.n, (b + 1) * B)):
                Q[i] += v * (min(i, r) - l + 1)
            self._hulls(b)
        for b in range(bl + 1, br):  # covered whole: P[i] += v * (i + 1) - v * l
            bh[b] += v
            bc[b] -= v * l
        for b in range(br + 1, len(bh)):  # after r: P[i] += v * (r - l + 1)
            bc[b] += v * (r - l + 1)

    # O(sqrt(NlogN)) -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._add(l, r, v)

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.gh += v

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._at(i) - self._at(i - 1)

    # O(1) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._at(l - 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self._at(self.n - 1)

    # O(sqrt(NlogN)) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._rangeBest(l, r, 1) - self._at(l - 1)

    # O(sqrt(NlogN)) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    def maxPrefixSumStartingAtIdx0(self):
        return self._rangeBest(0, self.n - 1, 1)

    # O(sqrt(NlogN)) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._rangeBest(l - 1, r - 1, 1)

    # O(sqrt(NlogN)) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def minSuffixSumEndingAtLastIdx(self):
        return self._at(self.n - 1) - self._rangeBest(-1, self.n - 2, 1)

    # O(sqrt(NlogN)) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._rangeBest(l, r, -1) - self._at(l - 1)

    # O(sqrt(NlogN)) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    def minPrefixSumStartingAtIdx0(self):
        return self._rangeBest(0, self.n - 1, -1)

    # O(sqrt(NlogN)) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._rangeBest(l - 1, r - 1, -1)

    # O(sqrt(NlogN)) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def maxSuffixSumEndingAtLastIdx(self):
        return self._at(self.n - 1) - self._rangeBest(-1, self.n - 2, -1)

    # O(N) -- the whole array as it is now
    def getAll(self):
        P = [self._at(i) for i in range(self.n)]
        return [P[i] - (P[i - 1] if i else 0) for i in range(self.n)]
