# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum__kinetic-seg-tree/template.py
# The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum__kinetic-seg-tree/template.py
# @operations: countAtDepthInSubtree depth edgeGet edgeGetAll edgePathAdd edgePathMaxPrefixSum edgePathMaxSuffixSum edgePathMinPrefixSum edgePathMinSuffixSum edgePathSum edgeSubtreeAdd edgeSubtreeSum isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeGet nodeGetAll nodePathAdd nodePathMaxPrefixSum nodePathMaxSuffixSum nodePathMinPrefixSum nodePathMinSuffixSum nodePathSum nodeSubtreeAdd nodeSubtreeSum parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
# @data-structure-type: kinetic-seg-tree
# @complexities:
#   countAtDepthInSubtree: log(N)
#   depth: 1
#   edgeGet: log(N)
#   edgeGetAll: N
#   edgePathAdd: log^3(N) amortized †
#   edgePathMaxPrefixSum: log^2(N)
#   edgePathMaxSuffixSum: log^2(N)
#   edgePathMinPrefixSum: log^2(N)
#   edgePathMinSuffixSum: log^2(N)
#   edgePathSum: log^2(N)
#   edgeSubtreeAdd: log^2(N) amortized †
#   edgeSubtreeSum: log(N)
#   isAncestor: 1
#   isOnPath: log(N)
#   kthAncestor: log(N)
#   kthNodeOnPath: log(N)
#   lca: log(N)
#   lcaRootedAt: log(N)
#   median: log(N)
#   nextNodeOnPath: log(N)
#   nodeGet: log(N)
#   nodeGetAll: N
#   nodePathAdd: log^3(N) amortized †
#   nodePathMaxPrefixSum: log^2(N)
#   nodePathMaxSuffixSum: log^2(N)
#   nodePathMinPrefixSum: log^2(N)
#   nodePathMinSuffixSum: log^2(N)
#   nodePathSum: log^2(N)
#   nodeSubtreeAdd: log^2(N) amortized †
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
#   note: from the range structure inside: † only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each switch of sign rebuilds the whole tree, O(N), so signs that switch often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bound is proven: a range add tilts the prefix sums with slopes rising left to right, so a node's winner only moves one way under adds that cover it, and an add on part of the array can undo that only in the O(log N) nodes it cuts. With only addAll it is O(N log N) in total over the whole run
# @memory:
#   layout: 4n-recursive
#   node: mxI[8*N] mxV[8*N] mxM[8*N] mnI[8*N] mnV[8*N] mnM[8*N]
#   tags: heat[8*N] add[8*N]
#   other: par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
#   note: per node and per side: the winner's index, its prefix sum now, and its melt (the heat left before a winner below changes); tags: pending heat and constant; the whole sum is kept apart

# @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx pointGet rangeAdd rangeSum sumAll
# @data-structure-type: kinetic-seg-tree
# @complexities:
#   addAll: log^2(N) amortized †
#   getAll: N
#   maxPrefixSum: log(N)
#   maxPrefixSumStartingAtIdx0: 1
#   maxSuffixSum: log(N)
#   maxSuffixSumEndingAtLastIdx: 1
#   minPrefixSum: log(N)
#   minPrefixSumStartingAtIdx0: 1
#   minSuffixSum: log(N)
#   minSuffixSumEndingAtLastIdx: 1
#   pointGet: log(N)
#   rangeAdd: log^2(N) amortized †
#   rangeSum: log(N)
#   sumAll: 1
#   build: N
#   note: † only while your adds keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each switch of sign rebuilds the whole tree, O(N), so signs that switch often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bound is proven: a range add tilts the prefix sums with slopes rising left to right, so a node's winner only moves one way under adds that cover it, and an add on part of the array can undo that only in the O(log N) nodes it cuts. With only addAll it is O(N log N) in total over the whole run
# @memory:
#   layout: 4n-recursive
#   node: mxI[4*N] mxV[4*N] mxM[4*N] mnI[4*N] mnV[4*N] mnM[4*N]
#   tags: heat[4*N] add[4*N]
#   other: none
#   note: per node and per side: the winner's index, its prefix sum now, and its melt (the heat left before a winner below changes); tags: pending heat and constant; the whole sum is kept apart

# Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
# rangeAdd(l, r, v) and addAll(v).
# Speed depends on the SIGNS of your adds (any sign is allowed and always correct):
#   - adds that keep one sign (all >= 0, or all <= 0; 0 is free): O(log^2 N) amortized each
#   - each switch of sign (an add < 0 after adds > 0, or the other way): one extra O(N) rebuild
#   - signs that switch often (worst: alternating): O(N) per add, so use the hull bridge template instead
# The tree starts set up for adds >= 0, so a first add < 0 counts as a switch.
# Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
# best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
# one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
# suffix sums the min side. Treat P[i] as a line with slope i + 1: an add raises the lines on l..r by v times their
# slope ("heat") plus a constant. Each node keeps its winner (the index of its max / min P now) and melt = how much more
# heat it takes before some winner below it changes; heat below a node's melt is just a lazy tag. Two lines cross once,
# so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for adds of the other
# sign the tree is rebuilt with slopes -(i + 1). The tree holds P[0..n-2] and tot = P[n - 1] (the whole sum) is kept
# apart, so the whole-array queries read only the root and tot. Values: any numbers (Python ints never overflow).


class KineticPrefixSumTree:
    __slots__ = ("n", "m", "sgn", "tot", "heat", "add", "mxI", "mxV", "mxM", "mnI", "mnV", "mnM")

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
        self._reset(P, 1)

    def _reset(self, P, sgn):  # build over the prefix sums P[0..m-1], for adds of sign sgn (slopes sgn * (i + 1))
        m = self.m
        self.sgn = sgn
        self.heat = [0] * (4 * m)  # pending heat for the children (each line rises by heat * its slope) ...
        self.add = [0] * (4 * m)  # ... and pending constant
        self.mxI, self.mxV, self.mxM = [0] * (4 * m), [0] * (4 * m), [0] * (4 * m)  # winner index, its P now, melt
        self.mnI, self.mnV, self.mnM = [0] * (4 * m), [0] * (4 * m), [0] * (4 * m)  # the same for the min
        if m:
            self._build(1, 0, m - 1, P)

    def _build(self, x, tl, tr, P):
        if tl == tr:
            self.mxI[x], self.mxV[x], self.mxM[x] = tl, P[tl], INF
            self.mnI[x], self.mnV[x], self.mnM[x] = tl, P[tl], INF
            return
        tm = (tl + tr) // 2
        self._build(2 * x, tl, tm, P)
        self._build(2 * x + 1, tm + 1, tr, P)
        self._pull(x)

    def _apply(self, x, h, c):  # every line under x rises by h * slope + c
        sgn = self.sgn
        self.mxV[x] += sgn * (self.mxI[x] + 1) * h + c
        self.mxM[x] -= h
        self.mnV[x] += sgn * (self.mnI[x] + 1) * h + c
        self.mnM[x] -= h
        self.heat[x] += h
        self.add[x] += c

    def _push(self, x):
        h, c = self.heat[x], self.add[x]
        if h or c:
            self._apply(2 * x, h, c)
            self._apply(2 * x + 1, h, c)
            self.heat[x] = self.add[x] = 0

    def _pull(self, x):
        sgn, L, R = self.sgn, 2 * x, 2 * x + 1
        mxI, mxV, mxM = self.mxI, self.mxV, self.mxM
        i, j = mxI[L], mxI[R]  # max: the larger P wins, on a tie the steeper line (it stays ahead as heat grows)
        ki, kj = sgn * (i + 1), sgn * (j + 1)
        w, o = (L, R) if mxV[L] > mxV[R] or mxV[L] == mxV[R] and ki >= kj else (R, L)
        kw, ko = sgn * (mxI[w] + 1), sgn * (mxI[o] + 1)
        mxI[x], mxV[x] = mxI[w], mxV[w]
        melt = mxM[L] if mxM[L] < mxM[R] else mxM[R]
        if ko > kw:  # the loser is steeper: it catches up after (gap / slope difference) more heat, rounded up
            catch = (mxV[w] - mxV[o] + ko - kw - 1) // (ko - kw)
            melt = catch if catch < melt else melt
        mxM[x] = melt
        mnI, mnV, mnM = self.mnI, self.mnV, self.mnM
        i, j = mnI[L], mnI[R]  # min: the smaller P wins, on a tie the flatter line
        ki, kj = sgn * (i + 1), sgn * (j + 1)
        w, o = (L, R) if mnV[L] < mnV[R] or mnV[L] == mnV[R] and ki <= kj else (R, L)
        kw, ko = sgn * (mnI[w] + 1), sgn * (mnI[o] + 1)
        mnI[x], mnV[x] = mnI[w], mnV[w]
        melt = mnM[L] if mnM[L] < mnM[R] else mnM[R]
        if ko < kw:  # the loser is flatter: it drops below after (gap / slope difference) more heat, rounded up
            catch = (mnV[o] - mnV[w] + kw - ko - 1) // (kw - ko)
            melt = catch if catch < melt else melt
        mnM[x] = melt

    def _heat(self, x, tl, tr, l, r, h, c):  # lines on l..r rise by h * slope + c (h >= 0)
        if r < tl or tr < l:
            return
        if l <= tl and tr <= r and h < self.mxM[x] and h < self.mnM[x]:  # (no winner below x changes)
            self._apply(x, h, c)
            return
        self._push(x)  # (a leaf never gets here: its melt is infinite)
        tm = (tl + tr) // 2
        self._heat(2 * x, tl, tm, l, r, h, c)
        self._heat(2 * x + 1, tm + 1, tr, l, r, h, c)
        self._pull(x)

    def _query(self, x, tl, tr, l, r, V, sign):  # max (sign 1) / min (sign -1) of P[i] now over l..r, V = mxV / mnV
        if l <= tl and tr <= r:
            return V[x]
        self._push(x)
        tm = (tl + tr) // 2
        if r <= tm:
            return self._query(2 * x, tl, tm, l, r, V, sign)
        if l > tm:
            return self._query(2 * x + 1, tm + 1, tr, l, r, V, sign)
        a = self._query(2 * x, tl, tm, l, r, V, sign)
        b = self._query(2 * x + 1, tm + 1, tr, l, r, V, sign)
        return a if sign * (a - b) >= 0 else b

    def _at(self, i):  # P[i] now (P[-1] = 0)
        if i < 0:
            return 0
        if i == self.m:
            return self.tot
        return self._query(1, 0, self.m - 1, i, i, self.mxV, 1)

    def _best(self, lo, hi, V, sign):
        # max (sign 1) / min (sign -1) of P[i] now over lo <= i <= hi, -1 <= lo <= hi <= n - 1
        vals = []
        if lo < 0:  # P[-1] = 0
            vals.append(0)
            lo = 0
        if hi == self.m:  # P[n - 1] = tot
            vals.append(self.tot)
            hi -= 1
        if lo <= hi:
            vals.append(self._query(1, 0, self.m - 1, lo, hi, V, sign))
        return max(vals) if sign > 0 else min(vals)

    def _prefixes(self):  # P[0..m-1] now (pushes every tag down)
        out = []

        def walk(x, tl, tr):
            if tl == tr:
                out.append(self.mxV[x])
                return
            self._push(x)
            tm = (tl + tr) // 2
            walk(2 * x, tl, tm)
            walk(2 * x + 1, tm + 1, tr)

        if self.m:
            walk(1, 0, self.m - 1)
        return out

    def _add(self, l, r, v):
        if v == 0:
            return
        m = self.m
        self.tot += v * (r - l + 1)
        if l >= m:  # (only P[n - 1] moves)
            return
        if (v > 0) != (self.sgn > 0):  # the other sign: rebuild with flipped slopes, O(N)
            self._reset(self._prefixes(), -self.sgn)
        self._heat(1, 0, m - 1, l, min(r, m - 1), v if v > 0 else -v, -v * l)  # P[i] += v * (i - l + 1) on l..r
        if r + 1 < m:
            self._heat(1, 0, m - 1, r + 1, m - 1, 0, v * (r - l + 1))  # and v * (r - l + 1) after r

    # O(log^2 N) amortized -- a[i] += v for l <= i <= r, while your adds keep one sign; a switch of sign rebuilds,
    # O(N); needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        self._add(l, r, v)

    # O(log^2 N) amortized -- a[i] += v for every i, while your adds keep one sign; a switch of sign rebuilds, O(N)
    def addAll(self, v):
        self._add(0, self.n - 1, v)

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

    # O(logN) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def maxPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._best(l, r, self.mxV, 1) - self._at(l - 1)

    # O(1) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    def maxPrefixSumStartingAtIdx0(self):
        return self._best(0, self.n - 1, self.mxV, 1)

    # O(logN) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def minSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._best(l - 1, r - 1, self.mxV, 1)

    # O(1) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def minSuffixSumEndingAtLastIdx(self):
        return self.tot - self._best(-1, self.n - 2, self.mxV, 1)

    # O(logN) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else IndexError
    def minPrefixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"minPrefixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._best(l, r, self.mnV, -1) - self._at(l - 1)

    # O(1) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    def minPrefixSumStartingAtIdx0(self):
        return self._best(0, self.n - 1, self.mnV, -1)

    # O(logN) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else IndexError
    def maxSuffixSum(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"maxSuffixSum: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        return self._at(r) - self._best(l - 1, r - 1, self.mnV, -1)

    # O(1) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    def maxSuffixSumEndingAtLastIdx(self):
        return self.tot - self._best(-1, self.n - 2, self.mnV, -1)

    # O(N) -- the whole array as it is now
    def getAll(self):
        P = self._prefixes() + [self.tot]
        return [P[i] - (P[i - 1] if i else 0) for i in range(self.n)]


INF = float("inf")  # a leaf's melt: no heat changes a single line's winner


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
# (KineticPrefixSumTree) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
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
        self.nodeSeg = KineticPrefixSumTree([vals[v] for v in order])  # the node values, in position order
        self.edgeSeg = KineticPrefixSumTree(arr)  # each edge's weight, at its lower end's position

    # O(log n) -- val(node)
    def nodeGet(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeGet", node)
        return self.nodeSeg.pointGet(self.pos[node])

    # O(n) -- every node's value, shaped like vals: res[node] is node's value (res[0] unused when nodes are 1..n)
    def nodeGetAll(self):
        a = self.nodeSeg.getAll()
        res = [a[p] for p in self.pos]
        if self.lo:
            res[0] = None  # no node 0
        return res

    # O(log^3 n) -- val += x for every node on the path a..b
    def nodePathAdd(self, a, b, x):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathAdd", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.nodeSeg.rangeAdd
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

    # O(log^2 n) -- val += x for every node in node's subtree
    def nodeSubtreeAdd(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeAdd", node)
        l = self.pos[node]
        self.nodeSeg.rangeAdd(l, l + self.sz[node] - 1, x)

    # O(log n) -- sum of the node values in node's subtree
    def nodeSubtreeSum(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeSum", node)
        l = self.pos[node]
        return self.nodeSeg.rangeSum(l, l + self.sz[node] - 1)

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

    # O(n) -- every edge as (parent, child, weight), sorted by child
    def edgeGetAll(self):
        a, par, pos = self.edgeSeg.getAll(), self.par, self.pos
        return [(par[v], v, a[pos[v]]) for v in range(self.lo, self.hi + 1) if par[v] >= 0]

    # O(log^3 n) -- weight += w for every edge on the path a..b
    def edgePathAdd(self, a, b, w):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathAdd", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.edgeSeg.rangeAdd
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

    # O(log^2 n) -- weight += w for every edge in node's subtree
    def edgeSubtreeAdd(self, node, w):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeAdd", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return
        self.edgeSeg.rangeAdd(l, r, w)

    # O(log n) -- sum of the edge weights in node's subtree; 0 when node is a leaf (no edges)
    def edgeSubtreeSum(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeSum", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return 0
        return self.edgeSeg.rangeSum(l, r)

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
