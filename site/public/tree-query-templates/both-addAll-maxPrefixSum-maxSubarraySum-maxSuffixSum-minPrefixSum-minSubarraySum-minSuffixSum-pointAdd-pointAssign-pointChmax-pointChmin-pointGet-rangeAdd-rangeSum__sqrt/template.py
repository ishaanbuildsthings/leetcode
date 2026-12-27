# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeSum__sqrt/template.py
# The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeSum__sqrt/template.py
# @operations: countAtDepthInSubtree depth edgeAdd edgeAssign edgeChmax edgeChmin edgeGet edgeGetAll edgePathAdd edgePathMaxPrefixSum edgePathMaxSubarraySum edgePathMaxSuffixSum edgePathMinPrefixSum edgePathMinSubarraySum edgePathMinSuffixSum edgePathSum edgeSubtreeAdd edgeSubtreeSum isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeAdd nodeAssign nodeChmax nodeChmin nodeGet nodeGetAll nodePathAdd nodePathMaxPrefixSum nodePathMaxSubarraySum nodePathMaxSuffixSum nodePathMinPrefixSum nodePathMinSubarraySum nodePathMinSuffixSum nodePathSum nodeSubtreeAdd nodeSubtreeSum parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
# @data-structure-type: sqrt
# @complexities:
#   countAtDepthInSubtree: log(N)
#   depth: 1
#   edgeAdd: sqrt(N)*log(N)
#   edgeAssign: sqrt(N)*log(N)
#   edgeChmax: sqrt(N)*log(N)
#   edgeChmin: sqrt(N)*log(N)
#   edgeGet: 1
#   edgeGetAll: N
#   edgePathAdd: sqrt(N)*log^2(N)
#   edgePathMaxPrefixSum: sqrt(N)*log^2(N)
#   edgePathMaxSubarraySum: sqrt(N)*log^2(N)
#   edgePathMaxSuffixSum: sqrt(N)*log^2(N)
#   edgePathMinPrefixSum: sqrt(N)*log^2(N)
#   edgePathMinSubarraySum: sqrt(N)*log^2(N)
#   edgePathMinSuffixSum: sqrt(N)*log^2(N)
#   edgePathSum: sqrt(N)*log(N)
#   edgeSubtreeAdd: sqrt(N)*log(N)
#   edgeSubtreeSum: sqrt(N)
#   isAncestor: 1
#   isOnPath: log(N)
#   kthAncestor: log(N)
#   kthNodeOnPath: log(N)
#   lca: log(N)
#   lcaRootedAt: log(N)
#   median: log(N)
#   nextNodeOnPath: log(N)
#   nodeAdd: sqrt(N)*log(N)
#   nodeAssign: sqrt(N)*log(N)
#   nodeChmax: sqrt(N)*log(N)
#   nodeChmin: sqrt(N)*log(N)
#   nodeGet: 1
#   nodeGetAll: N
#   nodePathAdd: sqrt(N)*log^2(N)
#   nodePathMaxPrefixSum: sqrt(N)*log^2(N)
#   nodePathMaxSubarraySum: sqrt(N)*log^2(N)
#   nodePathMaxSuffixSum: sqrt(N)*log^2(N)
#   nodePathMinPrefixSum: sqrt(N)*log^2(N)
#   nodePathMinSubarraySum: sqrt(N)*log^2(N)
#   nodePathMinSuffixSum: sqrt(N)*log^2(N)
#   nodePathSum: sqrt(N)*log(N)
#   nodeSubtreeAdd: sqrt(N)*log(N)
#   nodeSubtreeSum: sqrt(N)
#   parent: 1
#   parentRootedAt: log(N)
#   pathIntersection: log(N)
#   pathNodes: K+log(N)
#   subtreeSize: 1
#   subtreeSizeRootedAt: log(N)
#   unweightedDist: log(N)
#   unweightedDistBetweenPaths: log(N)
#   unweightedDistToPath: log(N)
#   build: N*log(N)
# @memory:
#   layout: none
#   node: A[2*N] maxPre[4*N] maxSuf[4*N] maxBest[4*N] minPre[4*N] minSuf[4*N] minBest[4*N]
#   tags: tag[8*sqrt(N)]
#   other: bsum[8*sqrt(N)] maxLen[24*sqrt(N)] minLen[24*sqrt(N)] par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
#   note: blocks of about sqrt(N) / 4 values; per side, each block's prefix / suffix / subarray hulls as (length, sum) points, at most one per value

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
# (SqrtSubarraySums) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
# weight at its lower end's position (the root's holds no edge). A subtree is one range, and a path a..b is O(log n)
# ranges, one per chain it crosses.
class Tree:
    # O(n * log n) -- builds the layout and the two range structures; raises ValueError when the edges are not one tree
    # on nodes 0..n-1 or 1..n, an edge has no weight, or vals has the wrong length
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
        self.nodeSeg = SqrtSubarraySums([vals[v] for v in order])  # the node values, in position order
        self.edgeSeg = SqrtSubarraySums(arr)  # each edge's weight, at its lower end's position

    # O(1) -- val(node)
    def nodeGet(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeGet", node)
        return self.nodeSeg.pointGet(self.pos[node])

    # O(sqrt(n) * log n) -- val(node) = x
    def nodeAssign(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeAssign", node)
        self.nodeSeg.pointAssign(self.pos[node], x)

    # O(sqrt(n) * log n) -- val(node) += x
    def nodeAdd(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeAdd", node)
        self.nodeSeg.pointAdd(self.pos[node], x)

    # O(sqrt(n) * log n) -- val(node) = max(val, x)
    def nodeChmax(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeChmax", node)
        self.nodeSeg.pointChmax(self.pos[node], x)

    # O(sqrt(n) * log n) -- val(node) = min(val, x)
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

    # O(sqrt(n) * log^2 n) -- val += x for every node on the path a..b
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

    # O(sqrt(n) * log n) -- sum of the node values on the path a..b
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

    # O(sqrt(n) * log^2 n) -- max sum of a non-empty stretch of the path a..b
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

    # O(sqrt(n) * log^2 n) -- min sum of a non-empty stretch of the path a..b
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

    # O(sqrt(n) * log^2 n) -- max sum of a prefix of the path a -> b (a stretch starting at a)
    def nodePathMaxPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMaxPrefixSum", a, b)
        return self._nodeMaxPrefixSum(a, b)

    # O(sqrt(n) * log^2 n) -- max sum of a suffix of the path a -> b (a stretch ending at b)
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

    # O(sqrt(n) * log^2 n) -- min sum of a prefix of the path a -> b (a stretch starting at a)
    def nodePathMinPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMinPrefixSum", a, b)
        return self._nodeMinPrefixSum(a, b)

    # O(sqrt(n) * log^2 n) -- min sum of a suffix of the path a -> b (a stretch ending at b)
    def nodePathMinSuffixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMinSuffixSum", a, b)
        return self._nodeMinPrefixSum(b, a)

    # O(sqrt(n) * log n) -- val += x for every node in node's subtree
    def nodeSubtreeAdd(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeAdd", node)
        l = self.pos[node]
        self.nodeSeg.rangeAdd(l, l + self.sz[node] - 1, x)

    # O(sqrt(n)) -- sum of the node values in node's subtree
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

    # O(1) -- weight(a - b); a and b are the edge's two ends, in either order
    def edgeGet(self, a, b):
        return self.edgeSeg.pointGet(self._edge("edgeGet", a, b))

    # O(sqrt(n) * log n) -- weight(a - b) = w; a and b are the edge's two ends, in either order
    def edgeAssign(self, a, b, w):
        self.edgeSeg.pointAssign(self._edge("edgeAssign", a, b), w)

    # O(sqrt(n) * log n) -- weight(a - b) += w; a and b are the edge's two ends, in either order
    def edgeAdd(self, a, b, w):
        self.edgeSeg.pointAdd(self._edge("edgeAdd", a, b), w)

    # O(sqrt(n) * log n) -- weight(a - b) = max(weight, w); a and b are the edge's two ends, in either order
    def edgeChmax(self, a, b, w):
        self.edgeSeg.pointChmax(self._edge("edgeChmax", a, b), w)

    # O(sqrt(n) * log n) -- weight(a - b) = min(weight, w); a and b are the edge's two ends, in either order
    def edgeChmin(self, a, b, w):
        self.edgeSeg.pointChmin(self._edge("edgeChmin", a, b), w)

    # O(n) -- every edge as (parent, child, weight), sorted by child
    def edgeGetAll(self):
        a, par, pos = self.edgeSeg.getAll(), self.par, self.pos
        return [(par[v], v, a[pos[v]]) for v in range(self.lo, self.hi + 1) if par[v] >= 0]

    # O(sqrt(n) * log^2 n) -- weight += w for every edge on the path a..b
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

    # O(sqrt(n) * log n) -- sum of the edge weights on the path a..b; 0 when a == b (no edges)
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

    # O(sqrt(n) * log^2 n) -- max sum of a non-empty stretch of the path a..b; -inf when a == b (no edges)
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

    # O(sqrt(n) * log^2 n) -- min sum of a non-empty stretch of the path a..b; inf when a == b (no edges)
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

    # O(sqrt(n) * log^2 n) -- max sum of a prefix of the path a -> b (a stretch starting at a); -inf when a == b (no
    # edges)
    def edgePathMaxPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMaxPrefixSum", a, b)
        return self._edgeMaxPrefixSum(a, b)

    # O(sqrt(n) * log^2 n) -- max sum of a suffix of the path a -> b (a stretch ending at b); -inf when a == b (no
    # edges)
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

    # O(sqrt(n) * log^2 n) -- min sum of a prefix of the path a -> b (a stretch starting at a); inf when a == b (no
    # edges)
    def edgePathMinPrefixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMinPrefixSum", a, b)
        return self._edgeMinPrefixSum(a, b)

    # O(sqrt(n) * log^2 n) -- min sum of a suffix of the path a -> b (a stretch ending at b); inf when a == b (no edges)
    def edgePathMinSuffixSum(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMinSuffixSum", a, b)
        return self._edgeMinPrefixSum(b, a)

    # O(sqrt(n) * log n) -- weight += w for every edge in node's subtree
    def edgeSubtreeAdd(self, node, w):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeAdd", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return
        self.edgeSeg.rangeAdd(l, r, w)

    # O(sqrt(n)) -- sum of the edge weights in node's subtree; 0 when node is a leaf (no edges)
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
