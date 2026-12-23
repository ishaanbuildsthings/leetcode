# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin/template.py

# @operations: addAll addArithSeqAll getAll maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAddArithSeq rangeAssign rangeMax rangeMin
# @data-structure-type: hull-bridge-tree
# @complexities:
#   addAll: 1
#   addArithSeqAll: 1
#   getAll: N
#   maxAll: log(N)
#   minAll: log(N)
#   pointAdd: log^2(N)
#   pointAssign: log^2(N)
#   pointChmax: log^2(N)
#   pointChmin: log^2(N)
#   pointGet: log(N)
#   rangeAdd: log^2(N)
#   rangeAddArithSeq: log^2(N)
#   rangeAssign: log^2(N)
#   rangeMax: log^2(N)
#   rangeMin: log^2(N)
#   build: N
# @memory:
#   layout: pow2-iterative
#   node: val[1*N] maxP[2*N] maxQ[2*N] maxVP[2*N] maxVQ[2*N] minP[2*N] minQ[2*N] minVP[2*N] minVQ[2*N]
#   tags: base[2*N] step[2*N] asg[2*N]
#   other: none
#   note: per internal node and side: the bridge of its upper hull (two indices and their values); val: the leaves; tags: a progression per internal node, shared by both sides; asg marks a node whose values are all on its tag's line (rangeAssign)

# Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
# addAll, addArithSeqAll, rangeAssign and point updates, steps of any sign in any order.
# Why: view a[i] as the point (i, a[i]). Adding a progression to a whole node tilts all its points together, so the
# same points stay on its upper hull. Each node keeps only the bridge of its upper hull (the hull edge crossing from
# the left child to the right one, see _pull) and a tag "index i gains base + step * i", so only the O(log N) nodes an
# update cuts get a new bridge, O(log N) each. A max walks down the bridges (a rising one: the max is on the right);
# the min uses the upper hull of -a. rangeAssign marks whole nodes "every value is on the line base + step * i": their
# hull is just their two ends, so walks stop there, and the nodes below catch up only when a later update cuts them.
# Values: any numbers (Python ints never overflow). For faster queries while your steps keep one sign, see the kinetic
# template.


class ArithSeqBridgeTree:
    __slots__ = ("n", "m", "size", "log", "val", "base", "step", "asg", "sides")

    # O(N)
    def __init__(self, arr):
        self.n = self.m = len(arr)
        self._build(list(arr))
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
        self.base = [0] * size  # an internal node's tag: every index i below it gains base + step * i ...
        self.step = [0] * size
        # ... or, if asg: every index i below it IS base + step * i (the nodes below are stale)
        self.asg = [False] * size

    def _bridges(self):  # every bridge, bottom up, O(m)
        size, m = self.size, self.m
        for s in range(1, self.log + 1):
            for x in range(size >> s, size >> (s - 1)):
                if ((2 * x + 1) << (s - 1)) - size < m:  # (a node with nothing on its right is just its left child)
                    self._pull(x, s)

    def _span(self, t, s):  # the first and last index under node t (level s)
        st = (t << s) - self.size
        return st, min(st + (1 << s) - 1, self.m - 1)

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

    def _setLine(self, t, s, B, S):  # every index i under node t becomes B + S * i (plus its ancestors' tags)
        size = self.size
        if t >= size:
            self.val[t - size] = B + S * (t - size)
            return
        self.asg[t] = True
        self.base[t], self.step[t] = B, S
        mid = ((2 * t + 1) << (s - 1)) - size
        if mid < self.m:  # its bridge: any edge crossing the middle (the points are collinear)
            for sg, p, q, vp, vq in self.sides:
                p[t], q[t] = mid - 1, mid
                vp[t], vq[t] = sg * (B + S * (mid - 1)), sg * (B + S * mid)

    def _push(self, x, s):  # an assigned node about to be cut: its children take its line, its tag stays as an add
        if self.asg[x]:
            self.asg[x] = False
            for c in (2 * x, 2 * x + 1):
                if (c << (s - 1)) - self.size < self.m:
                    self._setLine(c, s - 1, 0, 0)

    def _ends(self, t, s, B, S, side):  # cursor t's two hull points (p1, y1), (p2, y2) on this side; one point?
        sg, p, q, vp, vq = side
        if t >= self.size:
            i = t - self.size
            y = sg * (self.val[i] + B + S * i)
            return i, y, i, y, True
        if self.asg[t]:  # collinear: the hull is the two ends
            i, j = self._span(t, s)
            B, S = B + self.base[t], S + self.step[t]
            return i, sg * (B + S * i), j, sg * (B + S * j), i == j
        i, j = p[t], q[t]
        return i, vp[t] + sg * (B + S * i), j, vq[t] + sg * (B + S * j), False

    def _down(self, t, s, B, S, go):  # a cursor moves to child go (0 left, 1 right); off an assigned node, to that end
        if self.asg[t]:
            i, j = self._span(t, s)
            k = j if go else i
            line = B + self.base[t] + (S + self.step[t]) * k
            return self.size + k, 0, line - self.val[k], 0  # (point k's leaf, with tags that give the line's value)
        return 2 * t + go, s - 1, B + self.base[t], S + self.step[t]

    def _pull(self, x, s):  # node x's bridges (x at level s has points on both sides), O(s)
        size, m, base, step, asg = self.size, self.m, self.base, self.step, self.asg
        mid = ((2 * x + 1) << (s - 1)) - size  # the first index in the right child
        for side in self.sides:
            sg, p, q, vp, vq = side
            # one cursor in each child, each with the tags it passed on the way down; each step rules out part of one
            # cursor's hull and moves that cursor down a level, until both are single points: the bridge's ends
            a, sa, aB, aS = 2 * x, s - 1, 0, 0
            b, sb, bB, bS = 2 * x + 1, s - 1, 0, 0
            while True:
                while b < size and not asg[b] and ((2 * b + 1) << (sb - 1)) - size >= m:  # b is just its left child
                    b, sb, bB, bS = 2 * b, sb - 1, bB + base[b], bS + step[b]
                p1, y1, p2, y2, oneA = self._ends(a, sa, aB, aS, side)
                p3, y3, p4, y4, oneB = self._ends(b, sb, bB, bS, side)
                if oneA and oneB:
                    break
                gapX, gapY = p3 - p2, y3 - y2
                goA = goB = -1  # which child a cursor moves to: 0 left, 1 right, -1 stays
                if not oneA:
                    dx1, dy1 = p2 - p1, y2 - y1
                    if gapY * dx1 >= dy1 * gapX:  # point 3 is on or above a's bridge line
                        goA = 0
                if goA == -1 and not oneB:
                    dx2, dy2 = p4 - p3, y4 - y3
                    if gapY * dx2 <= dy2 * gapX:  # point 2 is on or above b's bridge line
                        goB = 1
                if goA == -1 and goB == -1:
                    if oneB:
                        goA = 1
                    elif oneA:
                        goB = 0
                    elif (y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1:
                        # (bridge lines at mid)
                        goA = 1
                    else:
                        goB = 0
                if goA != -1:
                    a, sa, aB, aS = self._down(a, sa, aB, aS, goA)
                else:
                    b, sb, bB, bS = self._down(b, sb, bB, bS, goB)
            p[x], q[x] = p2, p3
            vp[x] = y2 + sg * (base[x] + step[x] * p2)
            vq[x] = y3 + sg * (base[x] + step[x] * p3)

    def _update(self, x, s, l, r, B, S):  # every index i in l..r gains B + S * i
        st, en = self._span(x, s)
        if r < st or en < l:
            return
        if l <= st and en <= r:
            self._apply(x, B, S)
            return
        self._push(x, s)
        self._update(2 * x, s - 1, l, r, B, S)
        self._update(2 * x + 1, s - 1, l, r, B, S)
        if ((2 * x + 1) << (s - 1)) - self.size < self.m:
            self._pull(x, s)

    def _assign(self, x, s, l, r, v, aB, aS):  # every index in l..r becomes v (aB, aS: the tags above x)
        st, en = self._span(x, s)
        if r < st or en < l:
            return
        if l <= st and en <= r:
            self._setLine(x, s, v - aB, -aS)
            return
        self._push(x, s)
        aB, aS = aB + self.base[x], aS + self.step[x]
        self._assign(2 * x, s - 1, l, r, v, aB, aS)
        self._assign(2 * x + 1, s - 1, l, r, v, aB, aS)
        if ((2 * x + 1) << (s - 1)) - self.size < self.m:
            self._pull(x, s)

    def _lineBest(self, i, j, B, S, sg):  # the best of B + S * k over i <= k <= j: one of the ends
        u, v = B + S * i, B + S * j
        return (u if u > v else v) if sg > 0 else (u if u < v else v)

    def _walk(self, t, s, aB, aS, side):  # the best value under node t (tags aB, aS above it), following the bridges
        sg, p, q, vp, vq = side
        size, m, base, step, asg = self.size, self.m, self.base, self.step, self.asg
        while t < size:
            if asg[t]:
                i, j = self._span(t, s)
                return self._lineBest(i, j, aB + base[t], aS + step[t], sg)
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
        st, en = self._span(x, s)
        if r < st or en < l:
            return None
        if l <= st and en <= r:
            return self._walk(x, s, aB, aS, side)
        if self.asg[x]:
            return self._lineBest(max(l, st), min(r, en), aB + self.base[x], aS + self.step[x], side[0])
        aB += self.base[x]
        aS += self.step[x]
        u = self._query(2 * x, s - 1, l, r, aB, aS, side)
        v = self._query(2 * x + 1, s - 1, l, r, aB, aS, side)
        if u is None or v is None:
            return v if u is None else u
        return (u if u > v else v) if side[0] > 0 else (u if u < v else v)

    def _get(self, i):  # point i's value now: down from the root, stopping at an assigned node
        size, base, step, asg = self.size, self.base, self.step, self.asg
        B = S = 0
        for s in range(self.log, 0, -1):
            x = (i + size) >> s
            B += base[x]
            S += step[x]
            if asg[x]:
                return B + S * i
        return self.val[i] + B + S * i

    def _values(self):  # every point's value now, O(m)
        out = self.val[:]
        size, m, base, step, asg = self.size, self.m, self.base, self.step, self.asg

        def walk(x, s, B, S):
            st = (x << s) - size
            if st >= m:
                return
            if x >= size:
                out[st] += B + S * st
                return
            B, S = B + base[x], S + step[x]
            if asg[x]:
                for i in range(st, min(st + (1 << s), m)):
                    out[i] = B + S * i
                return
            walk(2 * x, s - 1, B, S)
            walk(2 * x + 1, s - 1, B, S)

        if m:
            walk(1, self.log, 0, 0)
        return out

    # O(log^2 N) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs); needs
    # 0 <= l <= r < n, else IndexError
    def rangeAddArithSeq(self, l, r, start, step):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAddArithSeq: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._update(1, self.log, l, r, start - step * l, step)

    # O(log^2 N) -- a[i] += v for l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._update(1, self.log, l, r, v, 0)

    # O(1) -- a[i] += v for every i
    def addAll(self, v):
        self._apply(1, v, 0)

    # O(1) -- a[i] += start + step * i for every i
    def addArithSeqAll(self, start, step):
        self._apply(1, start, step)

    # O(log^2 N) -- a[i] = v for l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def rangeAssign(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAssign: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._assign(1, self.log, l, r, v, 0, 0)

    # O(log^2 N) -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._update(1, self.log, i, i, v, 0)

    # O(log^2 N) -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._update(1, self.log, i, i, v - self._get(i), 0)

    # O(log^2 N) -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self._get(i)
        if v > cur:
            self._update(1, self.log, i, i, v - cur, 0)

    # O(log^2 N) -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        cur = self._get(i)
        if v < cur:
            self._update(1, self.log, i, i, v - cur, 0)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._get(i)

    # O(log^2 N) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(1, self.log, l, r, 0, 0, self.sides[0])

    # O(logN) -- max of the whole array
    def maxAll(self):
        return self._walk(1, self.log, 0, 0, self.sides[0])

    # O(log^2 N) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(1, self.log, l, r, 0, 0, self.sides[-1])

    # O(logN) -- min of the whole array
    def minAll(self):
        return self._walk(1, self.log, 0, 0, self.sides[-1])

    # O(N) -- the whole array as it is now
    def getAll(self):
        return self._values()
