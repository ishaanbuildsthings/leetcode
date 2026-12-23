# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum/template.py

# @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx pointGet rangeAdd rangeSum sumAll
# @data-structure-type: hull-bridge-tree
# @complexities:
#   addAll: 1
#   getAll: N
#   maxPrefixSum: log^2(N)
#   maxPrefixSumStartingAtIdx0: log(N)
#   maxSuffixSum: log^2(N)
#   maxSuffixSumEndingAtLastIdx: log(N)
#   minPrefixSum: log^2(N)
#   minPrefixSumStartingAtIdx0: log(N)
#   minSuffixSum: log^2(N)
#   minSuffixSumEndingAtLastIdx: log(N)
#   pointGet: log(N)
#   rangeAdd: log^2(N)
#   rangeSum: log(N)
#   sumAll: 1
#   build: N
# @memory:
#   layout: pow2-iterative
#   node: val[1*N] maxP[2*N] maxQ[2*N] maxVP[2*N] maxVQ[2*N] minP[2*N] minQ[2*N] minVP[2*N] minVQ[2*N]
#   tags: base[2*N] step[2*N]
#   other: none
#   note: per internal node and side: the bridge of its upper hull (two indices and their values); val: the leaves; tags: a progression per internal node, shared by both sides; the whole sum is kept apart

# Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
# rangeAdd(l, r, v) and addAll(v), adds of any sign in any order.
# Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r: an
# arithmetic progression on a range of P. The best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum
# is P[r] - max(P[l - 1..r - 1]) and the max one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix
# sums use the max side, min prefix and max suffix sums the min side. The points (i, P[i]) sit in a seg tree whose nodes
# keep only the bridge of their upper hull (the hull edge crossing from the left child to the right one, see _pull)
# and a tag "index i gains base + step * i": a progression added to a whole node keeps its hull, so only the O(log N)
# nodes an add cuts get a new bridge, O(log N) each. A max walks down the bridges. The tree holds P[0..n-2] and
# tot = P[n - 1] (the whole sum) is kept apart, so the whole-array queries walk down from the root only. Values: any
# numbers (Python ints never overflow). For faster queries while your adds keep one sign, see the kinetic prefix sum
# template.


class PrefixSumBridgeTree:
    __slots__ = ("n", "m", "tot", "size", "log", "val", "base", "step", "sides")

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.m = n - 1  # the tree holds P[0..m-1]
        P = [0] * n
        s = 0
        for i, v in enumerate(arr):
            s += v
            P[i] = s
        self.tot = s  # P[n - 1], the whole sum
        self._build(P[:-1])
        self.sides = [self._side(1), self._side(-1)]  # (sign, p, q, vp, vq): the max side, then the min side
        self._bridges()

    def _side(self, sg):  # an empty side: per internal node, the bridge from point p to point q and their values
        size = self.size
        return (sg, [0] * size, [0] * size, [0] * size, [0] * size)

    def _build(self, pts):  # the tree over the points (i, pts[i]), O(m)
        m = self.m
        size, log = 1, 0
        while size < m:
            size *= 2
            log += 1
        self.size, self.log = size, log
        self.val = pts  # val[i]: point i's value, not counting its ancestors' tags
        self.base = [0] * size  # an internal node's tag: every index i below it gains base + step * i
        self.step = [0] * size

    def _bridges(self):  # every bridge, bottom up, O(m)
        size, m = self.size, self.m
        for s in range(1, self.log + 1):
            for x in range(size >> s, size >> (s - 1)):
                if ((2 * x + 1) << (s - 1)) - size < m:  # (a node with nothing on its right is just its left child)
                    self._pull(x, s)

    def _apply(self, t, B, S):  # every index i under node t gains B + S * i
        if t >= self.size:
            i = t - self.size
            self.val[i] += B + S * i
            return
        self.base[t] += B
        self.step[t] += S
        for sg, p, q, vp, vq in self.sides:
            vp[t] += sg * (B + S * p[t])
            vq[t] += sg * (B + S * q[t])

    def _pull(self, x, s):  # node x's bridges (x at level s has points on both sides), O(s)
        size, m, val, base, step = self.size, self.m, self.val, self.base, self.step
        mid = ((2 * x + 1) << (s - 1)) - size  # the first index in the right child
        for sg, p, q, vp, vq in self.sides:
            # one cursor in each child, each with the tags it passed on the way down; each step rules out part of one
            # cursor's hull and moves that cursor down a level, until both are single points: the bridge's ends
            a, aB, aS = 2 * x, 0, 0
            b, sb, bB, bS = 2 * x + 1, s - 1, 0, 0
            while True:
                while b < size and ((2 * b + 1) << (sb - 1)) - size >= m:  # nothing on b's right: b is its left child
                    bB += base[b]
                    bS += step[b]
                    b, sb = 2 * b, sb - 1
                if a >= size and b >= size:
                    break
                if a >= size:  # a's bridge (p1, y1) -> (p2, y2), on this side (a single point: itself twice)
                    p1 = p2 = a - size
                    y1 = y2 = sg * (val[p1] + aB + aS * p1)
                else:
                    p1, p2 = p[a], q[a]
                    y1, y2 = vp[a] + sg * (aB + aS * p1), vq[a] + sg * (aB + aS * p2)
                if b >= size:  # b's bridge (p3, y3) -> (p4, y4)
                    p3 = p4 = b - size
                    y3 = y4 = sg * (val[p3] + bB + bS * p3)
                else:
                    p3, p4 = p[b], q[b]
                    y3, y4 = vp[b] + sg * (bB + bS * p3), vq[b] + sg * (bB + bS * p4)
                gapX, gapY = p3 - p2, y3 - y2
                goA = goB = -1  # which child a cursor moves to: 0 left, 1 right, -1 stays
                if a < size:
                    dx1, dy1 = p2 - p1, y2 - y1
                    if gapY * dx1 >= dy1 * gapX:  # point 3 is on or above a's bridge line
                        goA = 0
                if goA == -1 and b < size:
                    dx2, dy2 = p4 - p3, y4 - y3
                    if gapY * dx2 <= dy2 * gapX:  # point 2 is on or above b's bridge line
                        goB = 1
                if goA == -1 and goB == -1:
                    if b >= size:
                        goA = 1
                    elif a >= size:
                        goB = 0
                    elif (y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1:
                        # (bridge lines at mid)
                        goA = 1
                    else:
                        goB = 0
                if goA != -1:
                    aB += base[a]
                    aS += step[a]
                    a = 2 * a + goA
                else:
                    bB += base[b]
                    bS += step[b]
                    b, sb = 2 * b + goB, sb - 1
            i, j = a - size, b - size
            p[x], q[x] = i, j
            vp[x] = sg * (val[i] + aB + aS * i + base[x] + step[x] * i)
            vq[x] = sg * (val[j] + bB + bS * j + base[x] + step[x] * j)

    def _update(self, x, s, l, r, B, S):  # every index i in l..r gains B + S * i
        st = (x << s) - self.size
        en = min(st + (1 << s) - 1, self.m - 1)
        if r < st or en < l:
            return
        if l <= st and en <= r:
            self._apply(x, B, S)
            return
        self._update(2 * x, s - 1, l, r, B, S)
        self._update(2 * x + 1, s - 1, l, r, B, S)
        if ((2 * x + 1) << (s - 1)) - self.size < self.m:
            self._pull(x, s)

    def _walk(self, t, s, aB, aS, side):  # the best value under node t (tags aB, aS above it), following the bridges
        sg, p, q, vp, vq = side
        size, m, base, step = self.size, self.m, self.base, self.step
        while t < size:
            if ((2 * t + 1) << (s - 1)) - size >= m:
                go = 0
            else:  # a rising bridge: the best is on the right
                go = 1 if vq[t] - vp[t] + sg * aS * (q[t] - p[t]) > 0 else 0
            aB += base[t]
            aS += step[t]
            t, s = 2 * t + go, s - 1
        i = t - size
        return self.val[i] + aB + aS * i

    def _query(self, x, s, l, r, aB, aS, side):  # the best value over l..r (max side: max, min side: min)
        st = (x << s) - self.size
        en = min(st + (1 << s) - 1, self.m - 1)
        if r < st or en < l:
            return None
        if l <= st and en <= r:
            return self._walk(x, s, aB, aS, side)
        aB += self.base[x]
        aS += self.step[x]
        u = self._query(2 * x, s - 1, l, r, aB, aS, side)
        v = self._query(2 * x + 1, s - 1, l, r, aB, aS, side)
        if u is None or v is None:
            return v if u is None else u
        return (u if u > v else v) if side[0] > 0 else (u if u < v else v)

    def _get(self, i):  # point i's value now
        base, step = self.base, self.step
        B = S = 0
        x = (i + self.size) >> 1
        while x:
            B += base[x]
            S += step[x]
            x >>= 1
        return self.val[i] + B + S * i

    def _values(self):  # every point's value now, O(m)
        out = self.val[:]
        size, m, base, step = self.size, self.m, self.base, self.step

        def walk(x, s, B, S):
            st = (x << s) - size
            if st >= m:
                return
            if x >= size:
                out[st] += B + S * st
                return
            walk(2 * x, s - 1, B + base[x], S + step[x])
            walk(2 * x + 1, s - 1, B + base[x], S + step[x])

        if m:
            walk(1, self.log, 0, 0)
        return out

    def _at(self, i):  # P[i] now (P[-1] = 0)
        if i < 0:
            return 0
        return self.tot if i == self.m else self._get(i)

    def _best(self, lo, hi, side):
        # max (max side) / min (min side) of P[i] now over lo <= i <= hi, -1 <= lo <= hi <= n - 1
        vals = []
        if lo < 0:  # P[-1] = 0
            vals.append(0)
            lo = 0
        if hi == self.m:  # P[n - 1] = tot
            vals.append(self.tot)
            hi -= 1
        if lo <= hi:
            vals.append(self._query(1, self.log, lo, hi, 0, 0, side))
        return max(vals) if side[0] > 0 else min(vals)

    # O(log^2 N) -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        m = self.m
        self.tot += v * (r - l + 1)
        if l < m:
            self._update(1, self.log, l, min(r, m - 1), v * (1 - l), v)  # P[i] += v * (i - l + 1) on l..r
            if r + 1 < m:
                self._update(1, self.log, r + 1, m - 1, v * (r - l + 1), 0)  # and v * (r - l + 1) after r

    # O(1) -- a[i] += v for every i (any sign)
    def addAll(self, v):
        self.tot += v * self.n
        if self.m:
            self._apply(1, v, v)  # P[i] += v * (i + 1)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._at(i) - self._at(i - 1)

    # O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._at(l - 1)

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.tot

    # O(log^2 N) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._best(l, r, self.sides[0]) - self._at(l - 1)

    # O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    def maxPrefixSumStartingAtIdx0(self):
        return self._best(0, self.n - 1, self.sides[0])

    # O(log^2 N) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._best(l - 1, r - 1, self.sides[0])

    # O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def minSuffixSumEndingAtLastIdx(self):
        return self.tot - self._best(-1, self.n - 2, self.sides[0])

    # O(log^2 N) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._best(l, r, self.sides[-1]) - self._at(l - 1)

    # O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    def minPrefixSumStartingAtIdx0(self):
        return self._best(0, self.n - 1, self.sides[-1])

    # O(log^2 N) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._best(l - 1, r - 1, self.sides[-1])

    # O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def maxSuffixSumEndingAtLastIdx(self):
        return self.tot - self._best(-1, self.n - 2, self.sides[-1])

    # O(N) -- the whole array as it is now
    def getAll(self):
        P = self._values() + [self.tot]
        return [P[i] - (P[i - 1] if i else 0) for i in range(self.n)]
