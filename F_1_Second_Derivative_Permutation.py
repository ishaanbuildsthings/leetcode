# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/leftmostPrefixSumLtX-leftmostPrefixSumLteX-minPrefixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeSum/template.py
# @operations: getAll leftmostPrefixSumLtX leftmostPrefixSumLteX minPrefixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeSum sumAll
# @data-structure-type: seg-tree
# @letters: same
# @complexities:
#   getAll: N
#   leftmostPrefixSumLtX: log(N)
#   leftmostPrefixSumLteX: log(N)
#   minPrefixSum: log(N)
#   pointAdd: log(N)
#   pointAssign: log(N)
#   pointChmax: log(N)
#   pointChmin: log(N)
#   pointGet: log(N)
#   rangeSum: log(N)
#   sumAll: log(N)
#   build: N
# @memory:
#   layout: 2n-iterative
#   node: sm[2*N] npre[2*N]
#   tags: none
#   other: none
#   note: leaves [n, 2n) hold each value's own aggregates

# Segment tree with composable aggregates (2N iterative): point updates and range queries in O(logN); each node keeps
# its sum, its min prefix sum over its range. All indices 0-based, ranges inclusive [l, r]; searches return -1 when
# nothing qualifies. Leaves tree[n..2n); a node used by a query or update is a perfect subtree of 2^s leaves (s = its
# level); an update rewrites a leaf, then its ancestors.

class SegTree:
    __slots__ = ('n', 'h', 'sm', 'npre')


    # O(N) -- arr: the initial array (non-empty)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.h = n.bit_length()
        self.sm = [0] * n + list(arr)
        self.npre = [0] * n + list(arr)
        for x in range(n - 1, 0, -1):
            self._pull(x)

    # O(N) -- the whole array
    def getAll(self):
        return self.sm[self.n:]

    # O(logN) -- first i in [l, r] with a[l] + ... + a[i] < x, or -1 (a walk pruned by min prefix sums); needs
    # 0 <= l <= r < n, else IndexError
    def leftmostPrefixSumLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"leftmostPrefixSumLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, sm, P = self.n, self.sm, self.npre
        acc = 0
        for t, s in self._nodes(l, r):
            if acc + P[t] < x:
                while t < n:
                    if acc + P[2 * t] < x:
                        t = 2 * t
                    else:
                        acc += sm[2 * t]
                        t = 2 * t + 1
                return t - n
            acc += sm[t]
        return -1

    # O(logN) -- first i in [l, r] with a[l] + ... + a[i] <= x, or -1 (a walk pruned by min prefix sums); needs
    # 0 <= l <= r < n, else IndexError
    def leftmostPrefixSumLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"leftmostPrefixSumLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, sm, P = self.n, self.sm, self.npre
        acc = 0
        for t, s in self._nodes(l, r):
            if acc + P[t] <= x:
                while t < n:
                    if acc + P[2 * t] <= x:
                        t = 2 * t
                    else:
                        acc += sm[2 * t]
                        t = 2 * t + 1
                return t - n
            acc += sm[t]
        return -1

    # O(logN) -- min of a[l] + ... + a[i] over i in [l, r]; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        sm, npre = self.sm, self.npre
        ns = self._nodes(l, r)
        t = ns[0][0]
        res, acc = npre[t], sm[t]
        for t, _ in ns[1:]:
            if acc + npre[t] < res:
                res = acc + npre[t]
            acc += sm[t]
        return res

    # O(logN) -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._setLeaf(p, self._leaf(p) + v)
        self._rebuild(p)

    # O(logN) -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._setLeaf(p, v)
        self._rebuild(p)

    # O(logN) -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._setLeaf(p, max(self._leaf(p), v))
        self._rebuild(p)

    # O(logN) -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._setLeaf(p, min(self._leaf(p), v))
        self._rebuild(p)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        return self._leaf(p)

    # O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, sm = self.n, self.sm
        res, lo, hi = 0, l + n, r + n + 1
        while lo < hi:
            if lo & 1:
                res += sm[lo]
                lo += 1
            if hi & 1:
                hi -= 1
                res += sm[hi]
            lo >>= 1
            hi >>= 1
        return res

    # O(log(N)) -- sum of the whole array a[0..n-1] (rangeSum(0, n - 1)); needs n >= 1, else raises IndexError
    def sumAll(self):
        if self.n < 1:
            raise IndexError("sumAll: needs n >= 1")
        return self.rangeSum(0, self.n - 1)

    # ---- internals ----

    def _setLeaf(self, p, v):  # leaf p holds v alone
        self.sm[p] = v
        self.npre[p] = v

    def _leaf(self, p):  # the value at leaf p
        return self.sm[p]

    def _pull(self, x):  # recompute node x from its children
        a, b = 2 * x, 2 * x + 1
        sm = self.sm
        self.npre[x] = min(self.npre[a], sm[a] + self.npre[b])
        sm[x] = sm[a] + sm[b]

    def _rebuild(self, p):  # recompute every ancestor of leaf p
        while p > 1:
            p >>= 1
            self._pull(p)

    def _nodes(self, l, r):  # the O(logN) nodes covering a[l..r], left to right, each with its level
        n = self.n
        lo, hi, s, left, right = l + n, r + n + 1, 0, [], []
        while lo < hi:
            if lo & 1:
                left.append((lo, s))
                lo += 1
            if hi & 1:
                hi -= 1
                right.append((hi, s))
            lo >>= 1
            hi >>= 1
            s += 1
        return left + right[::-1]














# Template by https://github.com/ishaanbuildsthings
# @operations: rangeAddAp rangeMax rangeMin
# @data-structure-type: seg-tree
# @letters: same
# @complexities:
#   rangeAddAp: log(N)^2
#   rangeMax: log(N)^2
#   rangeMin: log(N)^2
#   build: N
# @memory:
#   layout: 2n-iterative
#   node: 2 sides * (p[2*N] q[2*N] vp[2*N] vq[2*N])
#   tags: 2 sides * (base[2*N] step[2*N])
#   other: none
#   note: leaves [n, 2n) hold p = q = index, vp = vq = value

# Segment tree of convex hulls (2N iterative): add an arithmetic progression to a range, range max, range min, all in
# O(logN^2) worst case, with steps of any sign. All indices 0-based, ranges inclusive [l, r].
#
# View a[i] as the point (i, a[i]). Adding a progression to a whole node tilts and shifts all its points together, so the
# same points stay on its upper hull. Each node stores only its bridge: the hull edge that crosses from its left child to
# its right child, as two indices p < q and their values vp, vq. Only partially covered nodes need a new bridge.
#
# There are two sides: side 0 keeps the upper hull of a (for max), side 1 keeps the upper hull of -a (for min).
#
# Tags are never pushed down. A node's bridge values include its own tag but not its ancestors' tags, so anything walking
# the tree adds up the tags it passes. Values must be integers: hull comparisons are exact and floats could misjudge them.

class SegTree2:
    __slots__ = ('n', 'h', 'sides')


    # O(N) -- arr: the initial array (non-empty, integers)
    def __init__(self, arr):
        n = self.n = len(arr)
        if n < 1:
            raise ValueError("SegTree2: needs a non-empty array")
        self.h = n.bit_length()
        self.sides = []
        for vals in (list(arr), [-val for val in arr]):
            p = [0] * n + list(range(n))
            q = p[:]
            vp = [0] * n + vals
            vq = vp[:]
            base = [0] * (2 * n)
            step = [0] * (2 * n)
            self.sides.append((p, q, vp, vq, base, step))
        for s in range(1, self.h + 1):
            for x in range((n + (1 << s) - 1) >> s, (2 * n) >> s):
                self._pull(x, s)

    # O(logN^2) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l); step and start can have
    # any sign; needs 0 <= l <= r < n, else IndexError
    def rangeAddAp(self, l, r, step, start):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAddAp: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n = self.n
        base = start - step * l  # index i gains base + step * i
        for t in self._nodes(l, r):
            self._apply(t, base, step)

        # rebuild the bridges of nodes only partially covered by [l, r], bottom up
        first, last = l + n, r + n
        for s in range(1, self.h + 1):
            x, y = first >> s, last >> s
            if (x << s) < first or ((x + 1) << s) - 1 > last:
                self._pullIfPerfect(x, s)
            if y != x and ((y + 1) << s) - 1 > last:
                self._pullIfPerfect(y, s)

    # O(logN^2) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._best(0, l, r)

    # O(logN^2) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._best(1, l, r)

    # ---- internals ----

    def _apply(self, t, addBase, addStep):  # index i in node t gains addBase + addStep * i
        for p, q, vp, vq, base, step in self.sides:
            vp[t] += addBase + addStep * p[t]
            vq[t] += addBase + addStep * q[t]
            base[t] += addBase
            step[t] += addStep
            addBase, addStep = -addBase, -addStep  # side 1 stores -a

    def _best(self, side, l, r):  # max over a[l..r] of the values stored on this side
        n = self.n
        p, q, vp, vq, base, step = self.sides[side]
        res = None
        for t in self._nodes(l, r):
            # collect the tags waiting above t
            accBase = accStep = 0
            x = t >> 1
            while x:
                accBase += base[x]
                accStep += step[x]
                x >>= 1
            # a rising bridge means the max is in the right child, otherwise it is in the left child
            while t < n:
                accBaseBelow = accBase + base[t]
                accStepBelow = accStep + step[t]
                if vq[t] - vp[t] + accStep * (q[t] - p[t]) > 0:
                    t = 2 * t + 1
                else:
                    t = 2 * t
                accBase, accStep = accBaseBelow, accStepBelow
            val = vp[t] + accBase + accStep * p[t]
            if res is None or val > res:
                res = val
        return res

    def _pullIfPerfect(self, x, s):  # nodes that wrap around the array end are never used, so skip them
        n = self.n
        if (x << s) >= n and ((x + 1) << s) <= 2 * n:
            self._pull(x, s)

    # O(s) -- recompute the bridges of node x at level s. Start with one cursor on each child. Every step compares the two
    # cursors' own bridges, rules out half of one cursor's points, and moves that cursor down, until both are leaves
    def _pull(self, x, s):
        n = self.n
        mid = ((2 * x + 1) << (s - 1)) - n  # first index in the right child
        for p, q, vp, vq, base, step in self.sides:
            a, aBase, aStep = 2 * x, 0, 0
            b, bBase, bStep = 2 * x + 1, 0, 0
            while a < n or b < n:
                # left cursor's bridge is (p1, y1) -> (p2, y2), right cursor's bridge is (p3, y3) -> (p4, y4)
                p1, p2, p3, p4 = p[a], q[a], p[b], q[b]
                y2 = vq[a] + aBase + aStep * p2
                y3 = vp[b] + bBase + bStep * p3
                gapX, gapY = p3 - p2, y3 - y2

                goA = goB = -1  # which child to move to: 0 left, 1 right, -1 stay
                if a < n:
                    dx1 = p2 - p1
                    dy1 = y2 - (vp[a] + aBase + aStep * p1)
                    if gapY * dx1 >= dy1 * gapX:  # point 3 is on or above the left bridge's line
                        goA = 0
                if goA == -1 and b < n:
                    dx2 = p4 - p3
                    dy2 = vq[b] + bBase + bStep * p4 - y3
                    if gapY * dx2 <= dy2 * gapX:  # point 2 is on or above the right bridge's line
                        goB = 1
                if goA == -1 and goB == -1:
                    if b >= n:
                        goA = 1
                    elif a >= n:
                        goB = 0
                    # compare the heights of the two bridge lines at mid
                    elif (y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1:
                        goA = 1
                    else:
                        goB = 0

                if goA != -1:
                    aBase += base[a]
                    aStep += step[a]
                    a = 2 * a + goA
                else:
                    bBase += base[b]
                    bStep += step[b]
                    b = 2 * b + goB

            left, right = p[a], p[b]
            p[x], q[x] = left, right
            vp[x] = vp[a] + aBase + aStep * left + base[x] + step[x] * left
            vq[x] = vp[b] + bBase + bStep * right + base[x] + step[x] * right

    def _nodes(self, l, r):  # the O(logN) nodes covering a[l..r], in no particular order
        lo, hi, res = l + self.n, r + self.n + 1, []
        while lo < hi:
            if lo & 1:
                res.append(lo)
                lo += 1
            if hi & 1:
                hi -= 1
                res.append(hi)
            lo >>= 1
            hi >>= 1
        return res














DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None
t = int(input())

def solve():
    debug('===========')
    n = int(input())

    P = list(map(int, input().split()))
    D2 = list(map(int, input().split()))
    debug(f'{P=}')
    debug(f'{D2=}')

    minDiff = 1 - n
    maxDiff = n - 1

    # for each of the valid differences (no dupes) we want to know the min and max of the perm array
    # each max above is max PF sum of d1
    # max below is min PF sum of d1

    validDx = []

    bans = set()
    d1Arr = [minDiff]
    for v in D2:
        d1Arr.append(d1Arr[-1] + v)
    
    debug(f'{d1Arr=}')


    seg = SegTree(d1Arr)

    minPf = [None] * len(d1Arr)
    minIdx = [None] * len(d1Arr)
    for i in range(len(d1Arr)):
        minPf[i] = seg.minPrefixSum(i, len(d1Arr) - 1)
        minIdx[i] = seg.leftmostPrefixSumLteX(i, len(d1Arr) - 1, minPf[i])
    
    debug(f'{minPf=}')
    debug(f'{minIdx=}')
    
    
    maxW = 0
    for i, d in enumerate(d1Arr):
        idx = minIdx[i]
        width = idx - i + 1
        maxW = max(maxW, width)
        mn = minPf[i]
        if mn % width == 0:
            bans.add(-1 * (mn // width))
    
    debug(f'{bans=}')

    P2 = [0]
    for v in d1Arr:
        P2.append(P2[-1] + v)
    
    debug(f'{P2=}')


    seg2 = SegTree2(P2)

    answerD1 = None
    resInc = None

    dArrs = []

    for incs in range(0, maxDiff - minDiff + 1):
        debug(f'{incs=}')
        seg2.rangeAddAp(0, len(P2) - 1, incs, incs)
        if incs in bans:
            seg2.rangeAddAp(0, len(P2) - 1, -incs, -incs)
            continue
        # everything in d1 arr is raised by this
        mn = seg2.rangeMin(0, len(P2) - 1)
        mx = seg2.rangeMax(0, len(P2) - 1)
        if mx - mn + 1 == n:
            dArrs.append(incs)
        
        seg2.rangeAddAp(0, len(P2) - 1, -incs, -incs)
    
    s = list(range(1, n + 1))
    
    for inc in dArrs:
        darr = [x + inc for x in d1Arr] 
        p = [0]
        for d in darr:
            p.append(d + p[-1])
        mn = min(p)
        scale = -1 * mn + 1
        p = [x + scale for x in p]
        if sorted(p) == s:
            print(*p)
            return
    
    print(-1)

    










for _ in range(t):
    solve()