# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin/template.py
# The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin/template.py
# @operations: countAtDepthInSubtree depth edgeAdd edgeAssign edgeChmax edgeChmin edgeGet edgeGetAll edgePathAdd edgePathAddArithSeq edgePathAssign edgePathMax edgePathMin edgeSubtreeAdd edgeSubtreeAssign edgeSubtreeMax edgeSubtreeMin isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeAdd nodeAssign nodeChmax nodeChmin nodeGet nodeGetAll nodePathAdd nodePathAddArithSeq nodePathAssign nodePathMax nodePathMin nodeSubtreeAdd nodeSubtreeAssign nodeSubtreeMax nodeSubtreeMin parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
# @data-structure-type: hull-bridge-tree
# @complexities:
#   countAtDepthInSubtree: log(N)
#   depth: 1
#   edgeAdd: log^2(N)
#   edgeAssign: log^2(N)
#   edgeChmax: log^2(N)
#   edgeChmin: log^2(N)
#   edgeGet: log(N)
#   edgeGetAll: N
#   edgePathAdd: log^3(N)
#   edgePathAddArithSeq: log^3(N)
#   edgePathAssign: log^3(N)
#   edgePathMax: log^3(N)
#   edgePathMin: log^3(N)
#   edgeSubtreeAdd: log^2(N)
#   edgeSubtreeAssign: log^2(N)
#   edgeSubtreeMax: log^2(N)
#   edgeSubtreeMin: log^2(N)
#   isAncestor: 1
#   isOnPath: log(N)
#   kthAncestor: log(N)
#   kthNodeOnPath: log(N)
#   lca: log(N)
#   lcaRootedAt: log(N)
#   median: log(N)
#   nextNodeOnPath: log(N)
#   nodeAdd: log^2(N)
#   nodeAssign: log^2(N)
#   nodeChmax: log^2(N)
#   nodeChmin: log^2(N)
#   nodeGet: log(N)
#   nodeGetAll: N
#   nodePathAdd: log^3(N)
#   nodePathAddArithSeq: log^3(N)
#   nodePathAssign: log^3(N)
#   nodePathMax: log^3(N)
#   nodePathMin: log^3(N)
#   nodeSubtreeAdd: log^2(N)
#   nodeSubtreeAssign: log^2(N)
#   nodeSubtreeMax: log^2(N)
#   nodeSubtreeMin: log^2(N)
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
#   layout: pow2-iterative
#   node: val[2*N] maxP[4*N] maxQ[4*N] maxVP[4*N] maxVQ[4*N] minP[4*N] minQ[4*N] minVP[4*N] minVQ[4*N]
#   tags: base[4*N] step[4*N] asg[4*N]
#   other: par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
#   note: per internal node and side: the bridge of its upper hull (two indices and their values); val: the leaves; tags: a progression per internal node, shared by both sides; asg marks a node whose values are all on its tag's line (rangeAssign)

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
# (ArithSeqBridgeTree) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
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
        self.nodeSeg = ArithSeqBridgeTree([vals[v] for v in order])  # the node values, in position order
        self.edgeSeg = ArithSeqBridgeTree(arr)  # each edge's weight, at its lower end's position

    # O(log n) -- val(node)
    def nodeGet(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeGet", node)
        return self.nodeSeg.pointGet(self.pos[node])

    # O(log^2 n) -- val(node) = x
    def nodeAssign(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeAssign", node)
        self.nodeSeg.pointAssign(self.pos[node], x)

    # O(log^2 n) -- val(node) += x
    def nodeAdd(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeAdd", node)
        self.nodeSeg.pointAdd(self.pos[node], x)

    # O(log^2 n) -- val(node) = max(val, x)
    def nodeChmax(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeChmax", node)
        self.nodeSeg.pointChmax(self.pos[node], x)

    # O(log^2 n) -- val(node) = min(val, x)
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

    # O(log^3 n) -- val = x for every node on the path a..b
    def nodePathAssign(self, a, b, x):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathAssign", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.nodeSeg.rangeAssign
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            apply(pos[head[a]], pos[a], x)
            a = par[head[a]]
        l, r = pos[a], pos[b]
        apply(l, r, x) if l <= r else apply(r, l, x)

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

    # O(log^3 n) -- min node value on the path a..b
    def nodePathMin(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathMin", a, b)
        head, par, dep, pos, query = self.head, self.par, self.dep, self.pos, self.nodeSeg.rangeMin
        res = float("inf")
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            v = query(pos[head[a]], pos[a])
            if v < res:
                res = v
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        v = query(l, r)
        if v < res:
            res = v
        return res

    # O(log^3 n) -- max node value on the path a..b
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

    # O(log^3 n) -- walking a -> b, the nodes get start, start + step, start + 2 * step, ... added
    def nodePathAddArithSeq(self, a, b, start, step):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathAddArithSeq", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.nodeSeg.rangeAddArithSeq
        done = 0  # how many nodes of the walk already have their term
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                apply(l, r, start + (done + r - l) * step, -step)
                done += r - l + 1
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] >= pos[b]:  # the piece holding the lca: b is the top
            l, r = pos[b], pos[a]
            apply(l, r, start + (done + r - l) * step, -step)
            done += r - l + 1
        else:
            l, r = pos[a], pos[b]
            apply(l, r, start + done * step, step)
            done += r - l + 1
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            apply(l, r, start + done * step, step)
            done += r - l + 1

    # O(log^2 n) -- val = x for every node in node's subtree
    def nodeSubtreeAssign(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeAssign", node)
        l = self.pos[node]
        self.nodeSeg.rangeAssign(l, l + self.sz[node] - 1, x)

    # O(log^2 n) -- val += x for every node in node's subtree
    def nodeSubtreeAdd(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeAdd", node)
        l = self.pos[node]
        self.nodeSeg.rangeAdd(l, l + self.sz[node] - 1, x)

    # O(log^2 n) -- min node value in node's subtree
    def nodeSubtreeMin(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeMin", node)
        l = self.pos[node]
        return self.nodeSeg.rangeMin(l, l + self.sz[node] - 1)

    # O(log^2 n) -- max node value in node's subtree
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

    # O(log^2 n) -- weight(a - b) = w; a and b are the edge's two ends, in either order
    def edgeAssign(self, a, b, w):
        self.edgeSeg.pointAssign(self._edge("edgeAssign", a, b), w)

    # O(log^2 n) -- weight(a - b) += w; a and b are the edge's two ends, in either order
    def edgeAdd(self, a, b, w):
        self.edgeSeg.pointAdd(self._edge("edgeAdd", a, b), w)

    # O(log^2 n) -- weight(a - b) = max(weight, w); a and b are the edge's two ends, in either order
    def edgeChmax(self, a, b, w):
        self.edgeSeg.pointChmax(self._edge("edgeChmax", a, b), w)

    # O(log^2 n) -- weight(a - b) = min(weight, w); a and b are the edge's two ends, in either order
    def edgeChmin(self, a, b, w):
        self.edgeSeg.pointChmin(self._edge("edgeChmin", a, b), w)

    # O(n) -- every edge as (parent, child, weight), sorted by child
    def edgeGetAll(self):
        a, par, pos = self.edgeSeg.getAll(), self.par, self.pos
        return [(par[v], v, a[pos[v]]) for v in range(self.lo, self.hi + 1) if par[v] >= 0]

    # O(log^3 n) -- weight = w for every edge on the path a..b
    def edgePathAssign(self, a, b, w):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathAssign", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.edgeSeg.rangeAssign
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            apply(pos[head[a]], pos[a], w)
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l != r:  # (the lca's own position is the edge above it)
            apply(l + 1, r, w) if l < r else apply(r + 1, l, w)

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

    # O(log^3 n) -- min edge weight on the path a..b; inf when a == b (no edges)
    def edgePathMin(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathMin", a, b)
        head, par, dep, pos, query = self.head, self.par, self.dep, self.pos, self.edgeSeg.rangeMin
        res = float("inf")
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            v = query(pos[head[a]], pos[a])
            if v < res:
                res = v
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        if l < r:  # (the lca's own position is the edge above it)
            v = query(l + 1, r)
            if v < res:
                res = v
        return res

    # O(log^3 n) -- max edge weight on the path a..b; -inf when a == b (no edges)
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

    # O(log^3 n) -- walking a -> b, the edges get start, start + step, start + 2 * step, ... added
    def edgePathAddArithSeq(self, a, b, start, step):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathAddArithSeq", a, b)
        head, par, dep, pos, apply = self.head, self.par, self.dep, self.pos, self.edgeSeg.rangeAddArithSeq
        done = 0  # how many edges of the walk already have their term
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                apply(l, r, start + (done + r - l) * step, -step)
                done += r - l + 1
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] > pos[b]:  # the piece holding the lca (b): its edges sit after the lca's position
            l, r = pos[b] + 1, pos[a]
            apply(l, r, start + (done + r - l) * step, -step)
            done += r - l + 1
        elif pos[a] < pos[b]:
            l, r = pos[a] + 1, pos[b]
            apply(l, r, start + done * step, step)
            done += r - l + 1
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            apply(l, r, start + done * step, step)
            done += r - l + 1

    # O(log^2 n) -- weight = w for every edge in node's subtree
    def edgeSubtreeAssign(self, node, w):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeAssign", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return
        self.edgeSeg.rangeAssign(l, r, w)

    # O(log^2 n) -- weight += w for every edge in node's subtree
    def edgeSubtreeAdd(self, node, w):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeAdd", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return
        self.edgeSeg.rangeAdd(l, r, w)

    # O(log^2 n) -- min edge weight in node's subtree; inf when node is a leaf (no edges)
    def edgeSubtreeMin(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeMin", node)
        l, r = self.pos[node] + 1, self.pos[node] + self.sz[node] - 1
        if l > r:  # a leaf: no edges below it
            return float("inf")
        return self.edgeSeg.rangeMin(l, r)

    # O(log^2 n) -- max edge weight in node's subtree; -inf when node is a leaf (no edges)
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
