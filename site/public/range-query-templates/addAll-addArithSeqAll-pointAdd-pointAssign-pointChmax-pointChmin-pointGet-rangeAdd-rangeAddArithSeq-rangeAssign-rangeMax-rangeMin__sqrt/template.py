# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin__sqrt/template.py

# @operations: addAll addArithSeqAll getAll maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAddArithSeq rangeAssign rangeMax rangeMin
# @data-structure-type: sqrt
# @complexities:
#   addAll: 1
#   addArithSeqAll: 1
#   getAll: N
#   maxAll: sqrt(NlogN)
#   minAll: sqrt(NlogN)
#   pointAdd: sqrt(NlogN)
#   pointAssign: sqrt(NlogN)
#   pointChmax: sqrt(NlogN)
#   pointChmin: sqrt(NlogN)
#   pointGet: 1
#   rangeAdd: sqrt(NlogN)
#   rangeAddArithSeq: sqrt(NlogN)
#   rangeAssign: sqrt(NlogN)
#   rangeMax: sqrt(NlogN)
#   rangeMin: sqrt(NlogN)
#   build: N
# @memory:
#   layout: none
#   node: A[1*N] up[1*N] lo[1*N]
#   tags: bs[1*sqrt(N/logN)] bc[1*sqrt(N/logN)] isSet[1*sqrt(N/logN)] setV[1*sqrt(N/logN)]
#   other: none
#   note: blocks of about sqrt(N log N) values, each with its hull and a pending slope and constant, and a pending rangeAssign
from math import isqrt


# Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
# addAll, addArithSeqAll, rangeAssign and point updates, steps of any sign in any order, in the least memory.
# Why: view a[i] as the point (i, a[i]). Blocks of about sqrt(N log N): each keeps base values A, a pending slope bs and
# constant bc (a[i] = A[i] + (bs + gs) * i + bc + g, where gs and g are pending for every block), and the hull of its
# points (i, A[i]), which a progression on the whole block doesn't change. An update tags the blocks it covers whole
# and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of the whole ones.
# A block covered by rangeAssign is marked "every base value is setV" (its best is then one of its ends) until a later
# update cuts it.
# Values: any numbers (Python ints never overflow).


class SqrtArithSeqHulls:
    __slots__ = ("n", "B", "A", "bs", "bc", "g", "gs", "isSet", "setV", "up", "lo")

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.B = B = max(1, isqrt(n * n.bit_length()))  # block length
        self.A = list(arr)
        nb = (n + B - 1) // B
        self.bs = [0] * nb  # pending slope and constant of each block
        self.bc = [0] * nb
        self.g = self.gs = 0  # pending constant and slope of every block (addAll, addArithSeqAll)
        self.isSet = [False] * nb  # a block whose base values are all setV (rangeAssign)
        self.setV = [0] * nb
        self.up = [None] * nb  # indices on each block's upper hull, left to right
        self.lo = [None] * nb  # the same for the lower hull
        for b in range(nb):
            self._hulls(b)

    def _hulls(self, b):  # rebuild block b's hulls from A
        A, B = self.A, self.B
        rng = range(b * B, min(self.n, (b + 1) * B))
        for sign in (1, -1):
            h = []
            for i in rng:
                # drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to
                # i
                while len(h) >= 2 and sign * ((h[-1] - h[-2]) * (A[i] - A[h[-2]])
                    - (A[h[-1]] - A[h[-2]]) * (i - h[-2])) >= 0:
                    h.pop()
                h.append(i)
            if sign > 0:
                self.up[b] = h
            else:
                self.lo[b] = h

    def _flush(self, b):  # fold block b's pending assign, slope and constant into A
        A, s, c = self.A, self.bs[b], self.bc[b]
        rng = range(b * self.B, min(self.n, (b + 1) * self.B))
        if self.isSet[b]:
            for i in rng:
                A[i] = self.setV[b]
            self.isSet[b] = False
        if s or c:
            for i in rng:
                A[i] += s * i + c
            self.bs[b] = self.bc[b] = 0

    def _at(self, i):  # a[i] now
        b = i // self.B
        return (self.setV[b] if self.isSet[b] else self.A[i]) + (self.bs[b] + self.gs) * i + self.bc[b] + self.g

    def _best(self, b, sign):  # max (sign 1) / min (sign -1) over block b
        if self.isSet[b]:  # a line: one of its ends
            u, v = self._at(b * self.B), self._at(min(self.n, (b + 1) * self.B) - 1)
            return (u if u > v else v) if sign > 0 else (u if u < v else v)
        A, d = self.A, self.bs[b] + self.gs
        h = self.up[b] if sign > 0 else self.lo[b]
        lo, hi = 0, len(h) - 1
        while lo < hi:  # along the hull the value gets better, then stops: find where
            m = (lo + hi) // 2
            i, j = h[m], h[m + 1]
            if sign * (A[j] - A[i] + d * (j - i)) > 0:
                lo = m + 1
            else:
                hi = m
        return self._at(h[lo])

    def _rangeBest(self, l, r, sign):  # max / min over l..r
        B = self.B
        bl, br = l // B, r // B
        if bl == br:
            vals = [self._at(i) for i in range(l, r + 1)]
        else:
            vals = [self._at(i) for i in range(l, (bl + 1) * B)] + [self._at(i) for i in range(br * B, r + 1)]
            vals += [self._best(b, sign) for b in range(bl + 1, br)]
        return max(vals) if sign > 0 else min(vals)

    def _add(self, l, r, c, s):  # a[i] += c + s * i on l..r
        A, B, bs, bc = self.A, self.B, self.bs, self.bc
        bl, br = l // B, r // B
        for b in {bl, br}:  # the cut blocks: change A itself, then rebuild their hulls
            self._flush(b)
            for i in range(max(l, b * B), min(r + 1, (b + 1) * B)):
                A[i] += c + s * i
            self._hulls(b)
        for b in range(bl + 1, br):  # covered whole
            bs[b] += s
            bc[b] += c

    def _assign(self, l, r, v):  # a[i] = v on l..r
        A, B, g, gs = self.A, self.B, self.g, self.gs
        bl, br = l // B, r // B
        for b in {bl, br}:  # the cut blocks: write A itself (net of the pending gs and g), rebuild their hulls
            self._flush(b)
            for i in range(max(l, b * B), min(r + 1, (b + 1) * B)):
                A[i] = v - g - gs * i
            self._hulls(b)
        for b in range(bl + 1, br):  # covered whole: base values v - g, slope -gs cancels the pending one
            self.isSet[b], self.setV[b], self.bs[b], self.bc[b] = True, v - g, -gs, 0

    # O(sqrt(NlogN)) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs);
    # needs 0 <= l <= r < n, else IndexError
    def rangeAddArithSeq(self, l, r, start, step):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAddArithSeq: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._add(l, r, start - step * l, step)

    # O(sqrt(NlogN)) -- a[i] += v for l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._add(l, r, v, 0)

    # O(1) -- a[i] += v for every i
    def addAll(self, v):
        self.g += v

    # O(1) -- a[i] += start + step * i for every i
    def addArithSeqAll(self, start, step):
        self.g += start
        self.gs += step

    # O(sqrt(NlogN)) -- a[i] = v for l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def rangeAssign(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAssign: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._assign(l, r, v)

    # O(sqrt(NlogN)) -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._add(i, i, v, 0)

    # O(sqrt(NlogN)) -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._add(i, i, v - self._at(i), 0)

    # O(sqrt(NlogN)) -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self._at(i)
        if v > cur:
            self._add(i, i, v - cur, 0)

    # O(sqrt(NlogN)) -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self._at(i)
        if v < cur:
            self._add(i, i, v - cur, 0)

    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._at(i)

    # O(sqrt(NlogN)) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._rangeBest(l, r, 1)

    # O(sqrt(NlogN)) -- max of the whole array
    def maxAll(self):
        return max(self._best(b, 1) for b in range(len(self.bs)))

    # O(sqrt(NlogN)) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._rangeBest(l, r, -1)

    # O(sqrt(NlogN)) -- min of the whole array
    def minAll(self):
        return min(self._best(b, -1) for b in range(len(self.bs)))

    # O(N) -- the whole array as it is now
    def getAll(self):
        return [self._at(i) for i in range(self.n)]
