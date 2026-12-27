# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeChmin-rangeMax-rangeSum/template.py
# The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeChmin-rangeMax-rangeSum/template.py
# @operations: countAtDepthInSubtree depth edgeAdd edgeAssign edgeChmax edgeChmin edgeGet edgeGetAll edgePathChmin edgePathMax edgePathMaxPrefixSum edgePathMaxSubarraySum edgePathMaxSuffixSum edgePathMinPrefixSum edgePathMinSubarraySum edgePathMinSuffixSum edgePathSum edgeSubtreeChmin edgeSubtreeMax edgeSubtreeSum isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeAdd nodeAssign nodeChmax nodeChmin nodeGet nodeGetAll nodePathChmin nodePathMax nodePathMaxPrefixSum nodePathMaxSubarraySum nodePathMaxSuffixSum nodePathMinPrefixSum nodePathMinSubarraySum nodePathMinSuffixSum nodePathSum nodeSubtreeChmin nodeSubtreeMax nodeSubtreeSum parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
# @data-structure-type: beats
# @complexities:
#   countAtDepthInSubtree: log(N)
#   depth: 1
#   edgeAdd: log^3(N) amortized
#   edgeAssign: log^3(N) amortized
#   edgeChmax: log^3(N) amortized
#   edgeChmin: log^3(N) amortized
#   edgeGet: log(N)
#   edgeGetAll: N
#   edgePathChmin: log^3(N)*log(N) amortized
#   edgePathMax: log^2(N)
#   edgePathMaxPrefixSum: log^2(N)
#   edgePathMaxSubarraySum: log^2(N)
#   edgePathMaxSuffixSum: log^2(N)
#   edgePathMinPrefixSum: log^2(N)
#   edgePathMinSubarraySum: log^2(N)
#   edgePathMinSuffixSum: log^2(N)
#   edgePathSum: log^2(N)
#   edgeSubtreeChmin: log^3(N) amortized
#   edgeSubtreeMax: log(N)
#   edgeSubtreeSum: log(N)
#   isAncestor: 1
#   isOnPath: log(N)
#   kthAncestor: log(N)
#   kthNodeOnPath: log(N)
#   lca: log(N)
#   lcaRootedAt: log(N)
#   median: log(N)
#   nextNodeOnPath: log(N)
#   nodeAdd: log^3(N) amortized
#   nodeAssign: log^3(N) amortized
#   nodeChmax: log^3(N) amortized
#   nodeChmin: log^3(N) amortized
#   nodeGet: log(N)
#   nodeGetAll: N
#   nodePathChmin: log^3(N)*log(N) amortized
#   nodePathMax: log^2(N)
#   nodePathMaxPrefixSum: log^2(N)
#   nodePathMaxSubarraySum: log^2(N)
#   nodePathMaxSuffixSum: log^2(N)
#   nodePathMinPrefixSum: log^2(N)
#   nodePathMinSubarraySum: log^2(N)
#   nodePathMinSuffixSum: log^2(N)
#   nodePathSum: log^2(N)
#   nodeSubtreeChmin: log^3(N) amortized
#   nodeSubtreeMax: log(N)
#   nodeSubtreeSum: log(N)
#   parent: 1
#   parentRootedAt: log(N)
#   pathIntersection: log(N)
#   pathNodes: K+log(N)
#   subtreeSize: 1
#   subtreeSizeRootedAt: log(N)
#   unweightedDist: log(N)
#   unweightedDistBetweenPaths: log(N)
#   unweightedDistToPath: log(N)
#   build: N
# @memory:
#   layout: 4n-recursive
#   node: e[8*N] e2[8*N] cnt[8*N] sm[8*N] melt[8*N] maxPreV[8*N] maxPreK[8*N] maxSufV[8*N] maxSufK[8*N] maxBestV[8*N] maxBestK[8*N] minPreV[8*N] minPreK[8*N] minSufV[8*N] minSufK[8*N] minBestV[8*N] minBestK[8*N]
#   tags: none
#   other: par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
#   note: per node: b's minimum, second minimum and their count (a pending raise is read off a child's minimum being below its parent's), the sum, the melt, and per side the best prefix / suffix / subarray sums with how many minimums each holds

# @operations: getAll maxAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeChmin rangeMax rangeSum sumAll
# @data-structure-type: beats
# @complexities:
#   getAll: N
#   maxAll: 1
#   maxPrefixSum: log(N)
#   maxSubarraySum: log(N)
#   maxSuffixSum: log(N)
#   minPrefixSum: log(N)
#   minSubarraySum: log(N)
#   minSuffixSum: log(N)
#   pointAdd: log^3(N) amortized
#   pointAssign: log^3(N) amortized
#   pointChmax: log^3(N) amortized
#   pointChmin: log^3(N) amortized
#   pointGet: log(N)
#   rangeChmin: log^3(N) amortized
#   rangeMax: log(N)
#   rangeSum: log(N)
#   sumAll: 1
#   build: N
#   note: log^3(N) amortized is the bound cited for this beats + kinetic tree (Luogu P6792, SNOI2020): beats pays for the nodes a chmax walks past with the drop in distinct values, and the kinetic part pays for the overtakes, which never undo since raises only grow; in practice it runs near log^2(N). A point update does O(log N) work itself; its amortized cost counts what it can set up for later chmaxes
# @memory:
#   layout: 4n-recursive
#   node: e[4*N] e2[4*N] cnt[4*N] sm[4*N] melt[4*N] maxPreV[4*N] maxPreK[4*N] maxSufV[4*N] maxSufK[4*N] maxBestV[4*N] maxBestK[4*N] minPreV[4*N] minPreK[4*N] minSufV[4*N] minSufK[4*N] minBestV[4*N] minBestK[4*N]
#   tags: none
#   other: none
#   note: per node: b's minimum, second minimum and their count (a pending raise is read off a child's minimum being below its parent's), the sum, the melt, and per side the best prefix / suffix / subarray sums with how many minimums each holds

# Best subarray / prefix / suffix sum of any range with rangeChmin(l, r, x) (a[i] = min(a[i], x)) and point updates.
# Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = -1: b = -a, so rangeChmin on a raises
# the small values of b). Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax
# with e < x < e2 on a whole node just raises those minimums by d = x - e (beats; otherwise it goes down). Raising them
# by d raises each sum of a by D * d times how many of them it holds, so the node keeps its total and its best prefix,
# suffix and subarray sums as lines (value, count of minimums) and its melt: the raise it can take before some best
# below it is overtaken by one holding more minimums. A raise below the melt stays at the node; otherwise the tree goes
# down and re-picks. Raises only grow, so a winner never comes back, which bounds the work. The min side keeps every
# sum negated, so it takes maxes too. Values: any numbers (Python ints never overflow).


class ChminSubarraySums:
    D = -1  # b = D * a: rangeChmin on a is a chmax on b
    __slots__ = ("n", "e", "e2", "cnt", "sm", "melt", "sides")

    # O(N)
    def __init__(self, arr):
        n = self.n = len(arr)
        n4 = 4 * n
        self.e = [0] * n4  # per node: b's minimum ...
        self.e2 = [INF] * n4  # ... its second minimum (INF if every b is e) ...
        self.cnt = [0] * n4  # ... how many b equal e ...
        self.sm = [0] * n4  # ... the sum of a ...
        self.melt = [INF] * n4  # ... and the raise it can take before some best below it changes
        self.sides = [self._side(1), self._side(-1)]  # the max side, then the min side (kept negated)
        self._build(1, 0, n - 1, list(arr))

    def _side(self, sg):  # (sg, preV, preK, sufV, sufK, bestV, bestK): each best's sum (times sg), minimums held
        n4 = 4 * self.n
        return (sg, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4, [0] * n4)

    @staticmethod
    def _win(v1, k1, v2, k2, c):
        # the larger line now (a tie: the one that grows faster), and when the other catches up
        if v1 < v2 or v1 == v2 and c * k1 < c * k2:
            v1, k1, v2, k2 = v2, k2, v1, k1
        d = c * (k2 - k1)  # how much faster the loser grows per unit of raise
        return v1, k1, ((v1 - v2 + d - 1) // d if d > 0 else INF)

    def _leaf(self, x, v):  # a[i] = v
        self.e[x], self.e2[x], self.cnt[x], self.sm[x], self.melt[x] = self.D * v, INF, 1, v, INF
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            pV[x] = sV[x] = bV[x] = sg * v
            pK[x] = sK[x] = bK[x] = 1

    def _build(self, x, tl, tr, vals):
        if tl == tr:
            self._leaf(x, vals[tl])
            return
        tm = (tl + tr) // 2
        self._build(2 * x, tl, tm, vals)
        self._build(2 * x + 1, tm + 1, tr, vals)
        self._pull(x)

    def _apply(self, x, d):  # raise node x's minimums of b by d (d < its melt, and e + d < e2)
        self.e[x] += d
        self.sm[x] += self.D * d * self.cnt[x]
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            c = sg * self.D * d
            pV[x] += c * pK[x]
            sV[x] += c * sK[x]
            bV[x] += c * bK[x]
        self.melt[x] -= d

    def _push(self, x):  # a child whose minimum is below x's was raised along with x: catch it up
        e = self.e
        for c in (2 * x, 2 * x + 1):
            if e[c] < e[x]:
                self._apply(c, e[x] - e[c])

    def _pull(self, x):
        L, R, e, sm, win = 2 * x, 2 * x + 1, self.e, self.sm, self._win
        lo = e[L] if e[L] < e[R] else e[R]
        mL, mR = int(e[L] == lo), int(e[R] == lo)  # does the child hold x's minimum? (its counts only count then)
        e[x] = lo
        e2 = [v for v in (e[L], e[R], self.e2[L], self.e2[R]) if v > lo]
        self.e2[x] = min(e2) if e2 else INF
        self.cnt[x] = self.cnt[L] * mL + self.cnt[R] * mR
        sm[x] = sm[L] + sm[R]
        melt = min(self.melt[L] if mL else INF, self.melt[R] if mR else INF)
        for sg, pV, pK, sV, sK, bV, bK in self.sides:
            c = sg * self.D
            # best prefix: one inside L, or all of L then a prefix of R
            pV[x], pK[x], t1 = win(pV[L], pK[L] * mL, sg * sm[L] + pV[R], self.cnt[L] * mL + pK[R] * mR, c)
            # best suffix: one inside R, or a suffix of L then all of R
            sV[x], sK[x], t2 = win(sV[R], sK[R] * mR, sg * sm[R] + sV[L], self.cnt[R] * mR + sK[L] * mL, c)
            # best subarray: inside L, inside R, or a suffix of L then a prefix of R
            v, k, t3 = win(bV[L], bK[L] * mL, bV[R], bK[R] * mR, c)
            bV[x], bK[x], t4 = win(v, k, sV[L] + pV[R], sK[L] * mL + pK[R] * mR, c)
            melt = min(melt, t1, t2, t3, t4)
        self.melt[x] = melt

    def _chmax(self, x, tl, tr, l, r, v):  # b[i] = max(b[i], v) on l..r
        if r < tl or tr < l or v <= self.e[x]:
            return
        # covered, only the minimums rise (beats), and no best below changes (kinetic): stop here
        if l <= tl and tr <= r and v < self.e2[x] and v - self.e[x] < self.melt[x]:
            self._apply(x, v - self.e[x])
            return
        self._push(x)  # (a leaf never gets here: its e2 and melt are infinite)
        tm = (tl + tr) // 2
        self._chmax(2 * x, tl, tm, l, r, v)
        self._chmax(2 * x + 1, tm + 1, tr, l, r, v)
        self._pull(x)

    def _set(self, x, tl, tr, i, v):  # a[i] = v
        if tl == tr:
            self._leaf(x, v)
            return
        self._push(x)
        tm = (tl + tr) // 2
        if i <= tm:
            self._set(2 * x, tl, tm, i, v)
        else:
            self._set(2 * x + 1, tm + 1, tr, i, v)
        self._pull(x)

    def _agg(self, x, tl, tr, l, r, side):  # (sum, best prefix, best suffix, best subarray on this side) of l..r
        sg, pV, pK, sV, sK, bV, bK = side
        if l <= tl and tr <= r:
            return self.sm[x], pV[x], sV[x], bV[x]
        self._push(x)
        tm = (tl + tr) // 2
        if r <= tm:
            return self._agg(2 * x, tl, tm, l, r, side)
        if l > tm:
            return self._agg(2 * x + 1, tm + 1, tr, l, r, side)
        a = self._agg(2 * x, tl, tm, l, r, side)
        b = self._agg(2 * x + 1, tm + 1, tr, l, r, side)
        return (a[0] + b[0], max(a[1], sg * a[0] + b[1]), max(b[2], sg * b[0] + a[2]), max(a[3], b[3], a[2] + b[1]))

    def _query(self, l, r, side, k):  # field k of the aggregate (1 prefix, 2 suffix, 3 subarray)
        return self._agg(1, 0, self.n - 1, l, r, side)[k]

    def _low(self, x, tl, tr, l, r):  # min of b over l..r
        if l <= tl and tr <= r:
            return self.e[x]
        self._push(x)
        tm = (tl + tr) // 2
        if r <= tm:
            return self._low(2 * x, tl, tm, l, r)
        if l > tm:
            return self._low(2 * x + 1, tm + 1, tr, l, r)
        return min(self._low(2 * x, tl, tm, l, r), self._low(2 * x + 1, tm + 1, tr, l, r))

    # O(log^3 N) amortized -- a[i] = min(a[i], x) for l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def rangeChmin(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeChmin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._chmax(1, 0, self.n - 1, l, r, self.D * x)

    # O(log^3 N) amortized -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._set(1, 0, self.n - 1, i, self.pointGet(i) + v)

    # O(log^3 N) amortized -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        self._set(1, 0, self.n - 1, i, v)

    # O(log^3 N) amortized -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if v > self.pointGet(i):
            self._set(1, 0, self.n - 1, i, v)

    # O(log^3 N) amortized -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        if v < self.pointGet(i):
            self._set(1, 0, self.n - 1, i, v)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self._agg(1, 0, self.n - 1, i, i, self.sides[0])[0]

    # O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def rangeSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._agg(1, 0, self.n - 1, l, r, self.sides[0])[0]

    # O(1) -- a[0] + ... + a[n - 1]
    def sumAll(self):
        return self.sm[1]

    # O(logN) -- max of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMax(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMax: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self.D * self._low(1, 0, self.n - 1, l, r)

    # O(1) -- max of the whole array
    def maxAll(self):
        return self.D * self.e[1]

    # O(logN) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def maxSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 3)

    # O(logN) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 1)

    # O(logN) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._query(l, r, self.sides[0], 2)

    # O(logN) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def minSubarraySum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSubarraySum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 3)

    # O(logN) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 1)

    # O(logN) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return -self._query(l, r, self.sides[-1], 2)

    # O(N) -- the whole array as it is now
    def getAll(self):
        out = []

        def walk(x, tl, tr):
            if tl == tr:
                out.append(self.sm[x])
                return
            self._push(x)
            tm = (tl + tr) // 2
            walk(2 * x, tl, tm)
            walk(2 * x + 1, tm + 1, tr)

        walk(1, 0, self.n - 1)
        return out


INF = float("inf")  # a leaf's second minimum and melt


from bisect import bisect_left


# tree = Tree(edges, root, vals)
#
# edges: the tree's n - 1 edges with their weights. Whether nodes are 0..n-1 or 1..n is detected automatically from
#        the edge list (smallest label is 0 -> 0..n-1, otherwise 1..n; with no edges, from root)
#   [(a, b, w), ...]     e.g. [(0, 1, 5), (1, 2, 7)]
# root: the root node (required), e.g. 0 or 1.
# vals: the node values, vals[node] is node's value
#   nodes 0..n-1: length n        e.g. n = 3: [10, 20, 30]         node 0 -> 10
#   nodes 1..n:   length n + 1    e.g. n = 3: [0, 10, 20, 30]      vals[0] is ignored, node 1 -> 10
#
#   Tree([(0, 1, 5), (1, 2, 7)], 0, [10, 20, 30])       # nodes 0..2, rooted at 0
#   Tree([(1, 2, 5), (2, 3, 7)], 1, [0, 10, 20, 30])    # nodes 1..3, rooted at 1
#
# The node... ops act on the node values and the edge... ops on the edge weights: the two never affect each other. For
# nodes, a path a..b includes both a and b. For edges, a path a..b covers the edges between a and b and a subtree the
# edges below node; an edge is named by its two ends in either order, a search that finds an edge returns its lower end
# (the end farther from the root), and a query with no edges to look at (a path a..a, a leaf's subtree) says what it
# returns. Nodes go in and come out with your labels, -1 means "none", and a label that is not in the tree raises
# IndexError. Nothing recurses, so a 10^6-node chain is fine.
#
# How it works: one heavy-light pass gives every node a position, so that each heavy chain and each subtree is one
# stretch of positions (pos[node] .. pos[node] + sz[node] - 1). Two copies of the range structure above
# (ChminSubarraySums) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
# weight at its lower end's position (the root's holds no edge). A subtree is one range, and a path a..b is O(log n)
# ranges, one per chain it crosses.
class Tree:
    # O(n) -- builds the layout and the two range structures; raises ValueError when the edges are not one tree on nodes
    # 0..n-1 or 1..n, an edge has no weight, or vals has the wrong length
    def __init__(self, edges, root, vals):
        n = len(edges) + 1
        lo = float("inf")
        for e in edges:
            if len(e) != 2 and len(e) != 3:
                raise ValueError(f"Tree: every edge needs 2 or 3 numbers, (a, b) or (a, b, w), got {e}")
            if e[0] < lo:
                lo = e[0]
            if e[1] < lo:
                lo = e[1]
        if not edges:
            lo = root
        if lo != 0 and lo != 1:
            raise ValueError(f"Tree: nodes must be labeled 0..n-1 or 1..n, but the smallest label is {lo}")
        hi = lo + n - 1
        if not lo <= root <= hi:
            raise ValueError(f"Tree: root must be one of the nodes {lo}..{hi}, got {root}")
        adj = [[] for _ in range(hi + 1)]
        for e in edges:
            a, b = e[0], e[1]
            if a > hi or b > hi:
                raise ValueError(f"Tree: {n - 1} edges means the nodes are {lo}..{hi}, got the edge ({a}, {b})")
            adj[a].append(b)
            adj[b].append(a)

        # parents and depths, top down (par is -2 until a node is reached)
        par = [-2] * (hi + 1)
        dep = [0] * (hi + 1)
        par[root] = -1
        bfs = [root]
        for v in bfs:
            d = dep[v] + 1
            for u in adj[v]:
                if par[u] == -2:
                    par[u] = v
                    dep[u] = d
                    bfs.append(u)
        if len(bfs) != n:
            raise ValueError("Tree: the edges do not form one tree (some node cannot be reached from root)")

        # subtree sizes bottom up, then each node's heavy child (the one with the biggest subtree)
        sz = [1] * (hi + 1)
        for i in range(n - 1, 0, -1):
            v = bfs[i]
            sz[par[v]] += sz[v]
        heavy = [-1] * (hi + 1)
        for i in range(1, n):
            v = bfs[i]
            p = par[v]
            if heavy[p] == -1 or sz[v] > sz[heavy[p]]:
                heavy[p] = v

        # positions: a preorder that always steps into the heavy child first, so a heavy chain is one stretch
        head = [0] * (hi + 1)  # the top node of each node's chain
        pos = [0] * (hi + 1)
        order = [0] * n  # order[pos[v]] = v
        head[root] = root
        stack = [root]
        t = 0
        while stack:
            v = stack.pop()
            pos[v] = t
            order[t] = v
            t += 1
            h = heavy[v]
            p = par[v]
            for u in adj[v]:
                if u != p and u != h:
                    head[u] = u
                    stack.append(u)
            if h != -1:  # pushed last, so it is popped next
                head[h] = head[v]
                stack.append(h)

        # depthPos[depthStart[d] : depthStart[d + 1]] = the positions of the nodes at depth d, increasing
        maxDep = dep[bfs[-1]]
        depthStart = [0] * (maxDep + 2)
        for v in bfs:
            depthStart[dep[v] + 1] += 1
        for d in range(maxDep + 1):
            depthStart[d + 1] += depthStart[d]
        at = depthStart[:]
        depthPos = [0] * n
        for i in range(n):
            d = dep[order[i]]
            depthPos[at[d]] = i
            at[d] += 1

        self.n, self.lo, self.hi, self.root = n, lo, hi, root
        self.par, self.dep, self.sz, self.head, self.pos, self.order = par, dep, sz, head, pos, order
        self.depthStart, self.depthPos = depthStart, depthPos
        if len(vals) != hi + 1:
            raise ValueError(f"Tree: vals[node] is node's value, so nodes {lo}..{hi} need len(vals) = {hi + 1}"
                             f"{' (vals[0] is ignored)' if lo else ''}, got {len(vals)}")
        for e in edges:
            if len(e) != 3:
                raise ValueError(f"Tree: every edge needs its weight here, (a, b, w), got {e}")
        arr = [edges[0][2] if edges else 0] * n  # (position 0 is the root's: it holds no edge, never read)
        for e in edges:
            a, b = e[0], e[1]
            arr[pos[a] if par[a] == b else pos[b]] = e[2]
        self.nodeSeg = ChminSubarraySums([vals[v] for v in order])  # the node values, in position order
        self.edgeSeg = ChminSubarraySums(arr)  # each edge's weight, at its lower end's position

    # O(log n) -- val(node)
    def nodeGet(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeGet", node)
        return self.nodeSeg.pointGet(self.pos[node])

    # O(log^3 n) -- val(node) = x
    def nodeAssign(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeAssign", node)
        self.nodeSeg.pointAssign(self.pos[node], x)

    # O(log^3 n) -- val(node) += x
    def nodeAdd(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeAdd", node)
        self.nodeSeg.pointAdd(self.pos[node], x)

    # O(log^3 n) -- val(node) = max(val, x)
    def nodeChmax(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeChmax", node)
        self.nodeSeg.pointChmax(self.pos[node], x)

    # O(log^3 n) -- val(node) = min(val, x)
    def nodeChmin(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeChmin", node)
        self.nodeSeg.pointChmin(self.pos[node], x)

    # O(n) -- every node's value, shaped like vals: res[node] is node's value (res[0] unused when nodes are 1..n)
    def nodeGetAll(self):
        a = self.nodeSeg.getAll()
        res = [a[p] for p in self.pos]
        if self.lo:
            res[0] = None  # no node 0
        return res

    # O(log^3 n * log n) -- val = min(val, x) for every node on the path a..b
    def nodePathChmin(self, a, b, x):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathChmin", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.nodeSeg.rangeChmin
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            apply(pos[head[a]], pos[a], x)
            a = par[head[a]]
        l, r = pos[a], pos[b]
        apply(l, r, x) if l <= r else apply(r, l, x)

    # O(log^2 n) -- sum of the node values on the path a..b
    def nodePathSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathSum", a, b)
        head, par, dep, pos, query = self.head, self.par, self.dep, self.pos, self.nodeSeg.rangeSum
        res = 0
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            res += query(pos[head[a]], pos[a])
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        res += query(l, r)
        return res

    # O(log^2 n) -- max node value on the path a..b
    def nodePathMax(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMax", a, b)
        head, par, dep, pos, query = self.head, self.par, self.dep, self.pos, self.nodeSeg.rangeMax
        res = float("-inf")
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            v = query(pos[head[a]], pos[a])
            if v > res:
                res = v
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        v = query(l, r)
        if v > res:
            res = v
        return res

    # O(log^2 n) -- max sum of a non-empty stretch of the path a..b
    def nodePathMaxSubarraySum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMaxSubarraySum", a, b)
        head, par, dep, pos, seg = self.head, self.par, self.dep, self.pos, self.nodeSeg
        total, starting, ending, inside = seg.rangeSum, seg.maxPrefixSum, seg.maxSuffixSum, seg.maxSubarraySum
        best = tail = float("-inf")  # the best stretch so far; the best one ending at the last node walked
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                s, inner = total(l, r), inside(l, r)
                if inner > best:
                    best = inner
                v = tail + ending(l, r)
                if v > best:
                    best = v
                v = starting(l, r)
                tail = v if v > tail + s else tail + s
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] >= pos[b]:  # the piece holding the lca: b is the top
            l, r = pos[b], pos[a]
            s, inner = total(l, r), inside(l, r)
            if inner > best:
                best = inner
            v = tail + ending(l, r)
            if v > best:
                best = v
            v = starting(l, r)
            tail = v if v > tail + s else tail + s
        else:
            l, r = pos[a], pos[b]
            s, inner = total(l, r), inside(l, r)
            if inner > best:
                best = inner
            v = tail + starting(l, r)
            if v > best:
                best = v
            v = ending(l, r)
            tail = v if v > tail + s else tail + s
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            s, inner = total(l, r), inside(l, r)
            if inner > best:
                best = inner
            v = tail + starting(l, r)
            if v > best:
                best = v
            v = ending(l, r)
            tail = v if v > tail + s else tail + s
        return best

    # O(log^2 n) -- min sum of a non-empty stretch of the path a..b
    def nodePathMinSubarraySum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMinSubarraySum", a, b)
        head, par, dep, pos, seg = self.head, self.par, self.dep, self.pos, self.nodeSeg
        total, starting, ending, inside = seg.rangeSum, seg.minPrefixSum, seg.minSuffixSum, seg.minSubarraySum
        best = tail = float("inf")  # the best stretch so far; the best one ending at the last node walked
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                s, inner = total(l, r), inside(l, r)
                if inner < best:
                    best = inner
                v = tail + ending(l, r)
                if v < best:
                    best = v
                v = starting(l, r)
                tail = v if v < tail + s else tail + s
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] >= pos[b]:  # the piece holding the lca: b is the top
            l, r = pos[b], pos[a]
            s, inner = total(l, r), inside(l, r)
            if inner < best:
                best = inner
            v = tail + ending(l, r)
            if v < best:
                best = v
            v = starting(l, r)
            tail = v if v < tail + s else tail + s
        else:
            l, r = pos[a], pos[b]
            s, inner = total(l, r), inside(l, r)
            if inner < best:
                best = inner
            v = tail + starting(l, r)
            if v < best:
                best = v
            v = ending(l, r)
            tail = v if v < tail + s else tail + s
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            s, inner = total(l, r), inside(l, r)
            if inner < best:
                best = inner
            v = tail + starting(l, r)
            if v < best:
                best = v
            v = ending(l, r)
            tail = v if v < tail + s else tail + s
        return best

    def _nodeMaxPrefixSum(self, a, b):
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        starting, ending, total = self.nodeSeg.maxPrefixSum, self.nodeSeg.maxSuffixSum, self.nodeSeg.rangeSum
        run, best = 0, float("-inf")  # the sum of the pieces already walked; the best prefix so far
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                v = run + ending(l, r)
                if v > best:
                    best = v
                run += total(l, r)
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] >= pos[b]:  # the piece holding the lca: b is the top
            l, r = pos[b], pos[a]
            v = run + ending(l, r)
            if v > best:
                best = v
            run += total(l, r)
        else:
            l, r = pos[a], pos[b]
            v = run + starting(l, r)
            if v > best:
                best = v
            run += total(l, r)
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            v = run + starting(l, r)
            if v > best:
                best = v
            run += total(l, r)
        return best

    # O(log^2 n) -- max sum of a prefix of the path a -> b (a stretch starting at a)
    def nodePathMaxPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMaxPrefixSum", a, b)
        return self._nodeMaxPrefixSum(a, b)

    # O(log^2 n) -- max sum of a suffix of the path a -> b (a stretch ending at b)
    def nodePathMaxSuffixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMaxSuffixSum", a, b)
        return self._nodeMaxPrefixSum(b, a)

    def _nodeMinPrefixSum(self, a, b):
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        starting, ending, total = self.nodeSeg.minPrefixSum, self.nodeSeg.minSuffixSum, self.nodeSeg.rangeSum
        run, best = 0, float("inf")  # the sum of the pieces already walked; the best prefix so far
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                v = run + ending(l, r)
                if v < best:
                    best = v
                run += total(l, r)
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] >= pos[b]:  # the piece holding the lca: b is the top
            l, r = pos[b], pos[a]
            v = run + ending(l, r)
            if v < best:
                best = v
            run += total(l, r)
        else:
            l, r = pos[a], pos[b]
            v = run + starting(l, r)
            if v < best:
                best = v
            run += total(l, r)
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            v = run + starting(l, r)
            if v < best:
                best = v
            run += total(l, r)
        return best

    # O(log^2 n) -- min sum of a prefix of the path a -> b (a stretch starting at a)
    def nodePathMinPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMinPrefixSum", a, b)
        return self._nodeMinPrefixSum(a, b)

    # O(log^2 n) -- min sum of a suffix of the path a -> b (a stretch ending at b)
    def nodePathMinSuffixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMinSuffixSum", a, b)
        return self._nodeMinPrefixSum(b, a)

    # O(log^3 n) -- val = min(val, x) for every node in node's subtree
    def nodeSubtreeChmin(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeChmin", node)
        l = self.pos[node]
        self.nodeSeg.rangeChmin(l, l + self.sz[node] - 1, x)

    # O(log n) -- sum of the node values in node's subtree
    def nodeSubtreeSum(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeSum", node)
        l = self.pos[node]
        return self.nodeSeg.rangeSum(l, l + self.sz[node] - 1)

    # O(log n) -- max node value in node's subtree
    def nodeSubtreeMax(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeMax", node)
        l = self.pos[node]
        return self.nodeSeg.rangeMax(l, l + self.sz[node] - 1)

    # the position that holds the edge a - b: its lower end's (a and b in either order)
    def _edge(self, name, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad(name, a, b)
        if self.par[a] == b:
            return self.pos[a]
        if self.par[b] == a:
            return self.pos[b]
        raise IndexError(f"{name}: needs an edge between a and b, got {a} and {b}")

    # O(log n) -- weight(a - b); a and b are the edge's two ends, in either order
    def edgeGet(self, a, b):
        return self.edgeSeg.pointGet(self._edge("edgeGet", a, b))

    # O(log^3 n) -- weight(a - b) = w; a and b are the edge's two ends, in either order
    def edgeAssign(self, a, b, w):
        self.edgeSeg.pointAssign(self._edge("edgeAssign", a, b), w)

    # O(log^3 n) -- weight(a - b) += w; a and b are the edge's two ends, in either order
    def edgeAdd(self, a, b, w):
        self.edgeSeg.pointAdd(self._edge("edgeAdd", a, b), w)

    # O(log^3 n) -- weight(a - b) = max(weight, w); a and b are the edge's two ends, in either order
    def edgeChmax(self, a, b, w):
        self.edgeSeg.pointChmax(self._edge("edgeChmax", a, b), w)

    # O(log^3 n) -- weight(a - b) = min(weight, w); a and b are the edge's two ends, in either order
    def edgeChmin(self, a, b, w):
        self.edgeSeg.pointChmin(self._edge("edgeChmin", a, b), w)

    # O(n) -- every edge as (parent, child, weight), sorted by child
    def edgeGetAll(self):
        a, par, pos = self.edgeSeg.getAll(), self.par, self.pos
        return [(par[v], v, a[pos[v]]) for v in range(self.lo, self.hi + 1) if par[v] >= 0]

    # O(log^3 n * log n) -- weight = min(weight, w) for every edge on the path a..b
    def edgePathChmin(self, a, b, w):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathChmin", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.edgeSeg.rangeChmin
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            apply(pos[head[a]], pos[a], w)
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l != r:  # (the lca's own position is the edge above it)
            apply(l + 1, r, w) if l < r else apply(r + 1, l, w)

    # O(log^2 n) -- sum of the edge weights on the path a..b; 0 when a == b (no edges)
    def edgePathSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathSum", a, b)
        head, par, dep, pos, query = self.head, self.par, self.dep, self.pos, self.edgeSeg.rangeSum
        res = 0
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            res += query(pos[head[a]], pos[a])
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        if l < r:  # (the lca's own position is the edge above it)
            res += query(l + 1, r)
        return res

    # O(log^2 n) -- max edge weight on the path a..b; -inf when a == b (no edges)
    def edgePathMax(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMax", a, b)
        head, par, dep, pos, query = self.head, self.par, self.dep, self.pos, self.edgeSeg.rangeMax
        res = float("-inf")
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            v = query(pos[head[a]], pos[a])
            if v > res:
                res = v
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        if l < r:  # (the lca's own position is the edge above it)
            v = query(l + 1, r)
            if v > res:
                res = v
        return res

    # O(log^2 n) -- max sum of a non-empty stretch of the path a..b; -inf when a == b (no edges)
    def edgePathMaxSubarraySum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMaxSubarraySum", a, b)
        head, par, dep, pos, seg = self.head, self.par, self.dep, self.pos, self.edgeSeg
        total, starting, ending, inside = seg.rangeSum, seg.maxPrefixSum, seg.maxSuffixSum, seg.maxSubarraySum
        best = tail = float("-inf")  # the best stretch so far; the best one ending at the last edge walked
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                s, inner = total(l, r), inside(l, r)
                if inner > best:
                    best = inner
                v = tail + ending(l, r)
                if v > best:
                    best = v
                v = starting(l, r)
                tail = v if v > tail + s else tail + s
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] > pos[b]:  # the piece holding the lca (b): its edges sit after the lca's position
            l, r = pos[b] + 1, pos[a]
            s, inner = total(l, r), inside(l, r)
            if inner > best:
                best = inner
            v = tail + ending(l, r)
            if v > best:
                best = v
            v = starting(l, r)
            tail = v if v > tail + s else tail + s
        elif pos[a] < pos[b]:
            l, r = pos[a] + 1, pos[b]
            s, inner = total(l, r), inside(l, r)
            if inner > best:
                best = inner
            v = tail + starting(l, r)
            if v > best:
                best = v
            v = ending(l, r)
            tail = v if v > tail + s else tail + s
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            s, inner = total(l, r), inside(l, r)
            if inner > best:
                best = inner
            v = tail + starting(l, r)
            if v > best:
                best = v
            v = ending(l, r)
            tail = v if v > tail + s else tail + s
        return best

    # O(log^2 n) -- min sum of a non-empty stretch of the path a..b; inf when a == b (no edges)
    def edgePathMinSubarraySum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMinSubarraySum", a, b)
        head, par, dep, pos, seg = self.head, self.par, self.dep, self.pos, self.edgeSeg
        total, starting, ending, inside = seg.rangeSum, seg.minPrefixSum, seg.minSuffixSum, seg.minSubarraySum
        best = tail = float("inf")  # the best stretch so far; the best one ending at the last edge walked
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                s, inner = total(l, r), inside(l, r)
                if inner < best:
                    best = inner
                v = tail + ending(l, r)
                if v < best:
                    best = v
                v = starting(l, r)
                tail = v if v < tail + s else tail + s
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] > pos[b]:  # the piece holding the lca (b): its edges sit after the lca's position
            l, r = pos[b] + 1, pos[a]
            s, inner = total(l, r), inside(l, r)
            if inner < best:
                best = inner
            v = tail + ending(l, r)
            if v < best:
                best = v
            v = starting(l, r)
            tail = v if v < tail + s else tail + s
        elif pos[a] < pos[b]:
            l, r = pos[a] + 1, pos[b]
            s, inner = total(l, r), inside(l, r)
            if inner < best:
                best = inner
            v = tail + starting(l, r)
            if v < best:
                best = v
            v = ending(l, r)
            tail = v if v < tail + s else tail + s
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            s, inner = total(l, r), inside(l, r)
            if inner < best:
                best = inner
            v = tail + starting(l, r)
            if v < best:
                best = v
            v = ending(l, r)
            tail = v if v < tail + s else tail + s
        return best

    def _edgeMaxPrefixSum(self, a, b):
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        starting, ending, total = self.edgeSeg.maxPrefixSum, self.edgeSeg.maxSuffixSum, self.edgeSeg.rangeSum
        run, best = 0, float("-inf")  # the sum of the pieces already walked; the best prefix so far
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                v = run + ending(l, r)
                if v > best:
                    best = v
                run += total(l, r)
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] > pos[b]:  # the piece holding the lca (b): its edges sit after the lca's position
            l, r = pos[b] + 1, pos[a]
            v = run + ending(l, r)
            if v > best:
                best = v
            run += total(l, r)
        elif pos[a] < pos[b]:
            l, r = pos[a] + 1, pos[b]
            v = run + starting(l, r)
            if v > best:
                best = v
            run += total(l, r)
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            v = run + starting(l, r)
            if v > best:
                best = v
            run += total(l, r)
        return best

    # O(log^2 n) -- max sum of a prefix of the path a -> b (a stretch starting at a); -inf when a == b (no edges)
    def edgePathMaxPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMaxPrefixSum", a, b)
        return self._edgeMaxPrefixSum(a, b)

    # O(log^2 n) -- max sum of a suffix of the path a -> b (a stretch ending at b); -inf when a == b (no edges)
    def edgePathMaxSuffixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMaxSuffixSum", a, b)
        return self._edgeMaxPrefixSum(b, a)

    def _edgeMinPrefixSum(self, a, b):
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        starting, ending, total = self.edgeSeg.minPrefixSum, self.edgeSeg.minSuffixSum, self.edgeSeg.rangeSum
        run, best = 0, float("inf")  # the sum of the pieces already walked; the best prefix so far
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                v = run + ending(l, r)
                if v < best:
                    best = v
                run += total(l, r)
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] > pos[b]:  # the piece holding the lca (b): its edges sit after the lca's position
            l, r = pos[b] + 1, pos[a]
            v = run + ending(l, r)
            if v < best:
                best = v
            run += total(l, r)
        elif pos[a] < pos[b]:
            l, r = pos[a] + 1, pos[b]
            v = run + starting(l, r)
            if v < best:
                best = v
            run += total(l, r)
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            v = run + starting(l, r)
            if v < best:
                best = v
            run += total(l, r)
        return best

    # O(log^2 n) -- min sum of a prefix of the path a -> b (a stretch starting at a); inf when a == b (no edges)
    def edgePathMinPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMinPrefixSum", a, b)
        return self._edgeMinPrefixSum(a, b)

    # O(log^2 n) -- min sum of a suffix of the path a -> b (a stretch ending at b); inf when a == b (no edges)
    def edgePathMinSuffixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMinSuffixSum", a, b)
        return self._edgeMinPrefixSum(b, a)

    # O(log^3 n) -- weight = min(weight, w) for every edge in node's subtree
    def edgeSubtreeChmin(self, node, w):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeChmin", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return
        self.edgeSeg.rangeChmin(l, r, w)

    # O(log n) -- sum of the edge weights in node's subtree; 0 when node is a leaf (no edges)
    def edgeSubtreeSum(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeSum", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return 0
        return self.edgeSeg.rangeSum(l, r)

    # O(log n) -- max edge weight in node's subtree; -inf when node is a leaf (no edges)
    def edgeSubtreeMax(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeMax", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return float("-inf")
        return self.edgeSeg.rangeMax(l, r)

    def _bad(self, name, *nodes):
        raise IndexError(f"{name}: needs {self.lo} <= node <= {self.hi}, got {', '.join(map(str, nodes))}")

    def _lca(self, a, b):
        head, par, dep = self.head, self.par, self.dep
        while head[a] != head[b]:
            if dep[head[a]] > dep[head[b]]:
                a = par[head[a]]
            else:
                b = par[head[b]]
        return a if dep[a] < dep[b] else b

    # the node k steps above node (k <= its depth): a whole chain at a time
    def _kth(self, node, k):
        head, pos, par = self.head, self.pos, self.par
        while True:
            h = head[node]
            d = pos[node] - pos[h]
            if k <= d:
                return self.order[pos[node] - k]
            k -= d + 1
            node = par[h]

    def _dist(self, a, b):
        dep = self.dep
        return dep[a] + dep[b] - 2 * dep[self._lca(a, b)]

    # of the three pairwise lcas two are equal and the third, the deeper one, is the median
    def _median(self, a, b, c):
        dep = self.dep
        x, y, z = self._lca(a, b), self._lca(a, c), self._lca(b, c)
        if dep[y] > dep[x]:
            x = y
        return z if dep[z] > dep[x] else x

    def _isAncestor(self, a, b):
        return self.pos[a] <= self.pos[b] < self.pos[a] + self.sz[a]

    def _onPath(self, a, b, node):
        return self._isAncestor(self._lca(a, b), node) and (self._isAncestor(node, a) or self._isAncestor(node, b))

    # the neighbor of a on the way to b (a != b): the child holding b when b is below a, else a's parent
    def _next(self, a, b):
        if self._isAncestor(a, b):
            return self._kth(b, self.dep[b] - self.dep[a] - 1)
        return self.par[a]

    # O(log n) -- lowest common ancestor of a and b
    def lca(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("lca", a, b)
        return self._lca(a, b)

    # O(log n) -- number of edges on the path a..b
    def unweightedDist(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("unweightedDist", a, b)
        return self.dep[a] + self.dep[b] - 2 * self.dep[self._lca(a, b)]

    # O(1) -- edges from the root to node (the root is depth 0)
    def depth(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("depth", node)
        return self.dep[node]

    # O(1) -- node's parent (-1 for the root)
    def parent(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("parent", node)
        return self.par[node]

    # O(log n) -- the node k steps above node (k = 0 is node itself; -1 if that is past the root); needs k >= 0
    def kthAncestor(self, node, k):
        if not self.lo <= node <= self.hi:
            self._bad("kthAncestor", node)
        if k < 0:
            raise IndexError(f"kthAncestor: needs k >= 0, got {k}")
        return self._kth(node, k) if k <= self.dep[node] else -1

    # O(1) -- is a an ancestor of b? (True when a == b)
    def isAncestor(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("isAncestor", a, b)
        return self.pos[a] <= self.pos[b] < self.pos[a] + self.sz[a]

    # O(1) -- number of nodes in node's subtree (node included)
    def subtreeSize(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("subtreeSize", node)
        return self.sz[node]

    # O(log n) -- number of nodes in node's subtree at depth d (the root is depth 0); 0 when there are none
    def countAtDepthInSubtree(self, node, d):
        if not self.lo <= node <= self.hi:
            self._bad("countAtDepthInSubtree", node)
        if d < 0 or d + 1 >= len(self.depthStart):
            return 0
        s, e = self.depthStart[d], self.depthStart[d + 1]
        l = self.pos[node]
        return bisect_left(self.depthPos, l + self.sz[node], s, e) - bisect_left(self.depthPos, l, s, e)

    # O(log n) -- lca of a and b if the tree were rooted at r instead
    def lcaRootedAt(self, r, a, b):
        if not (self.lo <= r <= self.hi and self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("lcaRootedAt", r, a, b)
        return self._median(a, b, r)

    # O(log n) -- node's parent if the tree were rooted at r (-1 when node == r)
    def parentRootedAt(self, r, node):
        if not (self.lo <= r <= self.hi and self.lo <= node <= self.hi):
            self._bad("parentRootedAt", r, node)
        return -1 if node == r else self._next(node, r)

    # O(log n) -- size of node's subtree if the tree were rooted at r
    def subtreeSizeRootedAt(self, r, node):
        if not (self.lo <= r <= self.hi and self.lo <= node <= self.hi):
            self._bad("subtreeSizeRootedAt", r, node)
        if node == r:
            return self.n
        if self._isAncestor(node, r):  # r hangs below node: everything but the child holding r
            return self.n - self.sz[self._kth(r, self.dep[r] - self.dep[node] - 1)]
        return self.sz[node]

    # O(log n) -- the kth node walking a -> b (k = 0 is a, k = unweightedDist(a, b) is b; -1 if k is past b); needs
    # k >= 0
    def kthNodeOnPath(self, a, b, k):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("kthNodeOnPath", a, b)
        if k < 0:
            raise IndexError(f"kthNodeOnPath: needs k >= 0, got {k}")
        dep = self.dep
        c = self._lca(a, b)
        up = dep[a] - dep[c]
        total = up + dep[b] - dep[c]
        if k > total:
            return -1
        return self._kth(a, k) if k <= up else self._kth(b, total - k)

    # O(log n) -- the neighbor of a one step toward b (-1 if a == b)
    def nextNodeOnPath(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nextNodeOnPath", a, b)
        return -1 if a == b else self._next(a, b)

    # O(log n) -- does the path a..b pass through node? (a and b count)
    def isOnPath(self, a, b, node):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi and self.lo <= node <= self.hi):
            self._bad("isOnPath", a, b, node)
        return self._onPath(a, b, node)

    # O(log n) -- fewest edges from node to any node on the path a..b (0 if node is on it)
    def unweightedDistToPath(self, a, b, node):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi and self.lo <= node <= self.hi):
            self._bad("unweightedDistToPath", a, b, node)
        return self._dist(node, self._median(a, b, node))

    # O(log n) -- fewest edges between any node on path a..b and any node on path c..d (0 if they share a node)
    def unweightedDistBetweenPaths(self, a, b, c, d):
        lo, hi = self.lo, self.hi
        if not (lo <= a <= hi and lo <= b <= hi and lo <= c <= hi and lo <= d <= hi):
            self._bad("unweightedDistBetweenPaths", a, b, c, d)
        p = self._median(a, b, c)  # where c's side meets the path a..b
        if p != self._median(a, b, d):
            return 0  # c and d meet it at different nodes, so c..d runs along it
        return self._dist(p, self._median(c, d, p))

    # O(log n) -- the one node that lies on all three paths between a, b and c
    def median(self, a, b, c):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi and self.lo <= c <= self.hi):
            self._bad("median", a, b, c)
        return self._median(a, b, c)

    # O(log n) -- the shared part of paths a..b and c..d as its two end nodes (p, q), p first walking a -> b; p == q
    # if they share one node; (-1, -1) if they share none
    def pathIntersection(self, a, b, c, d):
        lo, hi = self.lo, self.hi
        if not (lo <= a <= hi and lo <= b <= hi and lo <= c <= hi and lo <= d <= hi):
            self._bad("pathIntersection", a, b, c, d)
        p, q = self._median(a, b, c), self._median(a, b, d)  # where c's side and d's side meet the path a..b
        if p == q:
            return (p, p) if self._onPath(c, d, p) else (-1, -1)
        return (p, q) if self._dist(a, p) < self._dist(a, q) else (q, p)

    # O(K + log n) -- every node on the path a..b, in order from a (K = how many)
    def pathNodes(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("pathNodes", a, b)
        par = self.par
        c = self._lca(a, b)
        out = []
        while a != c:
            out.append(a)
            a = par[a]
        out.append(c)
        tail = []
        while b != c:
            tail.append(b)
            b = par[b]
        tail.reverse()
        return out + tail
