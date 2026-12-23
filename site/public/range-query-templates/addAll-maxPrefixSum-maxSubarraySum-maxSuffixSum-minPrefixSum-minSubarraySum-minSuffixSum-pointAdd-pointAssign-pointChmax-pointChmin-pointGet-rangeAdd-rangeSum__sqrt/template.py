# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeSum__sqrt/template.py

# @operations: addAll getAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeSum sumAll
# @data-structure-type: sqrt
# @complexities:
#   addAll: 1
#   getAll: N
#   maxPrefixSum: sqrt(N)*log(N)
#   maxSubarraySum: sqrt(N)*log(N)
#   maxSuffixSum: sqrt(N)*log(N)
#   minPrefixSum: sqrt(N)*log(N)
#   minSubarraySum: sqrt(N)*log(N)
#   minSuffixSum: sqrt(N)*log(N)
#   pointAdd: sqrt(N)*log(N)
#   pointAssign: sqrt(N)*log(N)
#   pointChmax: sqrt(N)*log(N)
#   pointChmin: sqrt(N)*log(N)
#   pointGet: 1
#   rangeAdd: sqrt(N)*log(N)
#   rangeSum: sqrt(N)
#   sumAll: 1
#   build: N*log(N)
# @memory:
#   layout: none
#   node: A[1*N] maxPre[2*N] maxSuf[2*N] maxBest[2*N] minPre[2*N] minSuf[2*N] minBest[2*N]
#   tags: tag[4*sqrt(N)]
#   other: bsum[4*sqrt(N)] maxLen[12*sqrt(N)] minLen[12*sqrt(N)]
#   note: blocks of about sqrt(N) / 4 values; per side, each block's prefix / suffix / subarray hulls as (length, sum) points, at most one per value
from math import isqrt


# Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, adds of any sign.
# Why: blocks of about sqrt(N) / 4. If a block's elements all gain t, its best sum of length k gains t * k, so the
# block's best subarray sum is the max over k of best[k] + t * k: the upper hull of the points (k, best[k]) answers that
# by binary search for any t. Each block keeps that hull for its prefixes, suffixes and subarrays; the subarray hull
# comes from splitting the block in two: its best of each length is in the left half, in the right half, or a suffix of
# the left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the two halves' hulls. An
# add tags the blocks it covers whole and rebuilds the (at most two) it cuts, O(sqrt(N) log N); a query scans the cut
# blocks and asks each whole block's hulls. The min side keeps every sum negated, so it takes maxes too. Values: any
# numbers (Python ints never overflow).


class SqrtSubarraySums:
    __slots__ = ("n", "B", "A", "tag", "g", "bsum", "tot", "sides")

    # O(N log N)
    def __init__(self, arr):
        n = self.n = len(arr)
        # block length: rebuilding a block's hulls costs about 16 times more than asking them, so blocks of sqrt(N) / 4
        # balance adds against queries; make it bigger if you mostly query, smaller if you mostly add
        self.B = B = max(1, isqrt(n) // 4)
        self.A = list(arr)
        nb = (n + B - 1) // B
        self.tag = [0] * nb  # pending add of each block: a[i] = A[i] + tag[b] + g
        self.g = 0  # pending add of every block (addAll)
        self.bsum = [0] * nb  # each block's sum of A
        self.tot = sum(arr)
        self.sides = [self._side(1), self._side(-1)]  # the max side, then the min side (kept negated)
        for b in range(nb):
            self._rebuild(b)

    def _side(self, sg):
        # (sg, pre, suf, best): per block, the upper hull of (length, best sum of that length, times sg)
        nb = len(self.tag)
        return (sg, [None] * nb, [None] * nb, [None] * nb)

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

    def _best(self, P, lo, hi):  # the subarray hull of elements lo..hi-1 (P: prefix sums), split in two halves
        if hi - lo == 1:
            return [(1, P[hi] - P[lo])]
        m = (lo + hi) // 2
        suf = self._hull([(k, P[m] - P[m - k]) for k in range(1, m - lo + 1)])  # suffixes of the left half
        pre = self._hull([(k, P[m + k] - P[m]) for k in range(1, hi - m + 1)])  # prefixes of the right half
        return self._hull(sorted(self._best(P, lo, m) + self._best(P, m, hi) + self._mink(suf, pre)))

    @staticmethod
    def _peak(h, u):  # max of v + u * k over the hull h
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            if h[m + 1][1] - h[m][1] + u * (h[m + 1][0] - h[m][0]) > 0:
                lo = m + 1
            else:
                hi = m
        return h[lo][1] + u * h[lo][0]

    def _rebuild(self, b):  # fold block b's tag into A, then redo its sum and hulls
        A, B = self.A, self.B
        st, en = b * B, min(self.n, (b + 1) * B)
        t = self.tag[b]
        if t:
            for i in range(st, en):
                A[i] += t
            self.tag[b] = 0
        self.bsum[b] = sum(A[st:en])
        for sg, pre, suf, best in self.sides:
            P, m = [0], en - st  # P: prefix sums of the block on this side
            for i in range(st, en):
                P.append(P[-1] + sg * A[i])
            pre[b] = self._hull([(k, P[k]) for k in range(1, m + 1)])
            suf[b] = self._hull([(k, P[m] - P[m - k]) for k in range(1, m + 1)])
            best[b] = self._best(P, 0, m)

    def _at(self, i):  # a[i] now
        return self.A[i] + self.tag[i // self.B] + self.g

    def _block(self, b, side):  # block b's (total, best prefix, best suffix, best subarray) on this side, now
        sg, pre, suf, best = side
        t = self.tag[b] + self.g
        u = sg * t
        length = min(self.n, (b + 1) * self.B) - b * self.B
        return sg * (self.bsum[b] + t * length), self._peak(pre[b], u), self._peak(suf[b], u), self._peak(best[b], u)

    def _query(self, l, r, side, k):  # best prefix (k 1), suffix (2) or subarray (3) sum of l..r on this side
        sg, B = side[0], self.B
        bl, br = l // B, r // B
        if k == 2:  # a suffix: walk from the right
            order = [("e", i) for i in range(r, max(l, br * B) - 1, -1)]
            if bl < br:
                order += [("b", b) for b in range(br - 1, bl, -1)] + [("e", i) for i in range((bl + 1) * B - 1, l - 1,
                    -1)]
        else:
            order = [("e", i) for i in range(l, min(r, (bl + 1) * B - 1) + 1)]
            if bl < br:
                order += [("b", b) for b in range(bl + 1, br)] + [("e", i) for i in range(br * B, r + 1)]
        res = cur = NEG  # cur: the best sum ending here (Kadane)
        acc = 0  # the sum so far
        for kind, i in order:
            if kind == "e":
                x = sg * self._at(i)
                cur = max(x, cur + x)
                acc += x
                res = max(res, cur if k == 3 else acc)
            else:
                s, p, su, bt = self._block(i, side)
                if k == 3:
                    res = max(res, bt, cur + p)
                    cur = max(su, cur + s)
                else:
                    res = max(res, acc + (p if k == 1 else su))
                    acc += s
        return res

    def _setPoint(self, i, v):  # a[i] = v
        cur = self._at(i)
        self.A[i] += v - cur
        self.tot += v - cur
        self._rebuild(i // self.B)

    # O(sqrt(N)*log(N)) -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        A, B = self.A, self.B
        bl, br = l // B, r // B
        self.tot += v * (r - l + 1)
        for b in {bl, br}:  # the cut blocks: change A itself, then rebuild them
            for i in range(max(l, b * B), min(r + 1, (b + 1) * B)):
                A[i] += v
            self._rebuild(b)
        for b in range(bl + 1, br):  # covered whole
            self.tag[b] += v

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.g += v
        self.tot += v * self.n

    # O(sqrt(N)*log(N)) -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._setPoint(i, self._at(i) + v)

    # O(sqrt(N)*log(N)) -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._setPoint(i, v)

    # O(sqrt(N)*log(N)) -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if v > self._at(i):
            self._setPoint(i, v)

    # O(sqrt(N)*log(N)) -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if v < self._at(i):
            self._setPoint(i, v)

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._at(i)

    # O(sqrt(N)) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        B = self.B
        bl, br = l // B, r // B
        if bl == br:
            return sum(self._at(i) for i in range(l, r + 1))
        res = sum(self._at(i) for i in range(l, (bl + 1) * B)) + sum(self._at(i) for i in range(br * B, r + 1))
        for b in range(bl + 1, br):
            res += self.bsum[b] + (self.tag[b] + self.g) * B
        return res

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.tot

    # O(sqrt(N)*log(N)) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def maxSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 3)

    # O(sqrt(N)*log(N)) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 1)

    # O(sqrt(N)*log(N)) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 2)

    # O(sqrt(N)*log(N)) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def minSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 3)

    # O(sqrt(N)*log(N)) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 1)

    # O(sqrt(N)*log(N)) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 2)

    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self._at(i) for i in range(self.n)]


NEG = float("-inf")  # below every sum
