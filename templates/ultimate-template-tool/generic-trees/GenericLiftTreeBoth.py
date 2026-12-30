# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-trees/GenericLiftTreeBoth.py
from bisect import bisect_left

# a node's raw value, e.g. int, str, tuple, ...
NodeVal = int

# what a stretch of nodes is summed up as. Can replace this tuple with an entire class and it works
NodeData = tuple


# the data of one node (node: its label)
def nodeLeaf(v: NodeVal, node: int) -> NodeData:
    # return (v, v, v, 1)  # (tot, the value at the first end, at the last end, len)
    pass


# two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
# after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
# any two neighbouring stretches: in its tables, which keep every block read upward and read downward, and when it puts
# the blocks of a path together
def nodeCombine(left: NodeData, right: NodeData) -> NodeData:
    # return (left[0] + right[0], left[1], right[2], left[3] + right[3])
    pass


# ---- walks: nodeOk, the condition nodeFirstFailOnPath / nodeFirstFailUp test (the site's walks checkbox) ----
# The condition the walks test. data: the combined NodeData of the nodes a walk has passed so far (from where it
# started, in walking order), the same NodeData nodePathQuery returns. x: what you passed to the walk (a bound, a k, a
# budget, ...). As the path grows, nodeOk must hold for a while and then fail for good.
def nodeOk(data: NodeData, x) -> bool:
    # return data[3] <= x  # (at most x nodes so far: the walks stop at the (x + 1)-th)
    pass
# ---- end of walks ----


# an edge's raw weight, e.g. int, str, tuple, ...
EdgeVal = int

# what a stretch of edges is summed up as. Can replace this tuple with an entire class and it works
EdgeData = tuple


# the data of one edge (a and b: its two ends, a the one nearer the root)
def edgeLeaf(w: EdgeVal, a: int, b: int) -> EdgeData:
    # return (w, w, w, 1)  # (tot, the weight at the first end, at the last end, len)
    pass


# two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
# after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
# any two neighbouring stretches: in its tables, which keep every block read upward and read downward, and when it puts
# the blocks of a path together
def edgeCombine(left: EdgeData, right: EdgeData) -> EdgeData:
    # return (left[0] + right[0], left[1], right[2], left[3] + right[3])
    pass


# ---- walks: edgeOk, the condition edgeFirstFailOnPath / edgeFirstFailUp test (the site's walks checkbox) ----
# The condition the walks test. data: the combined EdgeData of the edges a walk has passed so far (from where it
# started, in walking order), the same EdgeData edgePathQuery returns. x: what you passed to the walk (a bound, a k, a
# budget, ...). As the path grows, edgeOk must hold for a while and then fail for good.
def edgeOk(data: EdgeData, x) -> bool:
    # return data[3] <= x  # (at most x edges so far: the walks stop at the (x + 1)-th)
    pass
# ---- end of walks ----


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
# nodes, a path a..b includes both a and b. An edge is named by its two ends in either order: (a, b) and (b, a) are the
# same edge. For edges, a path a..b covers the edges between a and b, and a subtree covers the edges below node. A query
# with no edges to join (the path from a node to itself, the edges below a leaf) raises IndexError: there is no identity
# value to return. Nodes go in and come out with your labels, -1 means "none", and a label that is not in the tree
# raises IndexError. Nothing recurses, so a 10^6-node chain is fine.
#
# How it works: lift tables. jump[k][node] is node's 2^k-th ancestor, and node / edgeUp[k][node] the data of the 2^k
# nodes (or edges) from node upward, read upward, and node / edgeDown[k][node] the same read downward. A path a..b is
# its lca (from a heavy-light layout, which also answers the shape ops) and O(log n) blocks on each side of it. The
# walks take the biggest blocks that still pass, biggest first, then split the one block where node / edgeOk fails in
# half, top half first, until one node or edge is left: O(log n) calls to node / edgeOk and node / edgeCombine, against
# O(log^2 n) in the heavy-light templates. The price: nothing can change after the build (no assign, no update), and the
# tables hold n log n data. Nothing needs an identity value: a path's blocks are joined starting from the first one.
class Tree:
    # O(n log n) -- builds the layout and the lift tables; raises ValueError when the edges are not one tree on nodes
    # 0..n-1 or 1..n, or vals has the wrong length or an edge has no weight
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
        # jump[k][node]: node's 2^k-th ancestor (-1 past the root)
        LOG = max(1, (maxDep + 1).bit_length())
        jump = [[p if p >= 0 else -1 for p in par]]
        for k in range(1, LOG):
            j = jump[-1]
            jump.append([j[j[v]] if j[v] >= 0 else -1 for v in range(hi + 1)])
        self.jump = jump
        if len(vals) != hi + 1:
            raise ValueError(f"Tree: vals[node] is node's value, so nodes {lo}..{hi} need len(vals) = {hi + 1}"
                             f"{' (vals[0] is ignored)' if lo else ''}, got {len(vals)}")
        # nodeUp[k][node]: the data of the 2^k nodes from node upward, read upward; nodeDown[k][node]: the same read
        # downward (None where there are fewer)
        up = [[None] * (hi + 1) for _ in range(LOG)]
        down = [[None] * (hi + 1) for _ in range(LOG)]
        for v in bfs:
            up[0][v] = nodeLeaf(vals[v], v)
            down[0][v] = up[0][v]
        for k in range(1, LOG):
            j, h, u = jump[k - 1], 1 << k, up[k - 1]
            d = down[k - 1]
            for v in bfs:
                if dep[v] + 1 >= h:
                    up[k][v] = nodeCombine(u[v], u[j[v]])
                    down[k][v] = nodeCombine(d[j[v]], d[v])
        self.nodeUp = up
        self.nodeDown = down
        for e in edges:
            if len(e) != 3:
                raise ValueError(f"Tree: every edge needs its weight here, (a, b, w), got {e}")
        above = [None] * (hi + 1)  # above[v]: the weight of the edge above v (the root has none)
        for e in edges:
            above[e[0] if par[e[0]] == e[1] else e[1]] = e[2]
        # edgeUp[k][node]: the data of the 2^k edges from node upward (the edge above it first), read upward;
        # edgeDown[k][node]: the same read downward (None where there are fewer)
        up = [[None] * (hi + 1) for _ in range(LOG)]
        down = [[None] * (hi + 1) for _ in range(LOG)]
        for v in bfs[1:]:
            up[0][v] = edgeLeaf(above[v], par[v], v)
            down[0][v] = up[0][v]
        for k in range(1, LOG):
            j, h, u = jump[k - 1], 1 << k, up[k - 1]
            d = down[k - 1]
            for v in bfs:
                if dep[v] >= h:
                    up[k][v] = edgeCombine(u[v], u[j[v]])
                    down[k][v] = edgeCombine(d[j[v]], d[v])
        self.edgeUp = up
        self.edgeDown = down

    # O(1) -- the data of node alone
    def nodeGet(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeGet", node)
        return self.nodeUp[0][node]

    # O(log n) -- the data of the nodes on the path a..b, read a -> b
    def nodePathQuery(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathQuery", a, b)
        l, dep, jump, up, down = self.lca(a, b), self.dep, self.jump, self.nodeUp, self.nodeDown
        res, v, cnt, k = None, a, dep[a] - dep[l] + 1, 0
        while cnt:  # a up to the lca: blocks read upward, from a
            if cnt & 1:
                res = up[k][v] if res is None else nodeCombine(res, up[k][v])
                v = jump[k][v]
            cnt >>= 1
            k += 1
        blocks, v, cnt, k = [], b, dep[b] - dep[l], 0
        while cnt:  # the rest down to b: blocks found from b up, joined top first, each read downward
            if cnt & 1:
                blocks.append(down[k][v])
                v = jump[k][v]
            cnt >>= 1
            k += 1
        for d in reversed(blocks):
            res = d if res is None else nodeCombine(res, d)
        return res

    # ---- walks: nodeFirstFailOnPath / nodeFirstFailUp (the site's walks checkbox) ----
    # O(log n) -- returns v, the first failing node walking from a to b (a itself first): the first v where
    # nodeOk(nodePathQuery(a, v), x) is false (nodeOk: the condition you fill in at the top). -1 when no node fails
    def nodeFirstFailOnPath(self, a, b, x):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodeFirstFailOnPath", a, b)
        l, dep, jump, up, down = self.lca(a, b), self.dep, self.jump, self.nodeUp, self.nodeDown
        acc, v, cnt = None, a, dep[a] - dep[l] + 1  # acc: everything passed so far, in walking order
        for k in range(len(jump) - 1, -1, -1):  # a up to the lca: the biggest blocks that still pass, biggest first
            if 1 << k <= cnt:
                cand = up[k][v] if acc is None else nodeCombine(acc, up[k][v])
                if nodeOk(cand, x):
                    acc, v, cnt = cand, jump[k][v], cnt - (1 << k)
        if cnt:  # stopped before the lca: v is where it fails
            return v
        # the rest down to b, as blocks (2^k nodes, v the bottom one): found from b up, walked top first
        blocks, v, cnt, k = [], b, dep[b] - dep[l], 0
        while cnt:
            if cnt & 1:
                blocks.append((k, v))
                v = jump[k][v]
            cnt >>= 1
            k += 1
        for k, v in reversed(blocks):
            cand = down[k][v] if acc is None else nodeCombine(acc, down[k][v])
            if nodeOk(cand, x):  # the whole block passes
                acc = cand
                continue
            while k:  # it fails inside this block: its top half first
                k -= 1
                top = jump[k][v]  # (the bottom one of the top half)
                cand = down[k][top] if acc is None else nodeCombine(acc, down[k][top])
                if nodeOk(cand, x):  # the top half passes: the failure is in the bottom half
                    acc = cand
                else:
                    v = top
            return v
        return -1

    # O(log n) -- returns v, the first failing node going up from node (node itself first; the same as
    # nodeFirstFailOnPath(node, root, x)). -1 when no node up to the root fails. The highest node you can reach is the
    # one just below v (none when v is node itself), or the root when -1
    def nodeFirstFailUp(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("nodeFirstFailUp", node)
        return self.nodeFirstFailOnPath(node, self.root, x)
    # ---- end of walks ----

    # the lower end of the edge a - b, the node its weight is kept under (a and b in either order)
    def _edge(self, name, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad(name, a, b)
        if self.par[a] == b:
            return a
        if self.par[b] == a:
            return b
        raise IndexError(f"{name}: needs an edge between a and b, got {a} and {b}")

    # O(1) -- the data of the edge a - b alone; a and b are the edge's two ends, in either order
    def edgeGet(self, a, b):
        return self.edgeUp[0][self._edge("edgeGet", a, b)]

    # O(log n) -- the data of the edges on the path a..b, read a -> b; raises IndexError when a == b (no edges)
    def edgePathQuery(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathQuery", a, b)
        l, dep, jump, up, down = self.lca(a, b), self.dep, self.jump, self.edgeUp, self.edgeDown
        res, v, cnt, k = None, a, dep[a] - dep[l], 0
        while cnt:  # a up to the lca: blocks read upward, from a
            if cnt & 1:
                res = up[k][v] if res is None else edgeCombine(res, up[k][v])
                v = jump[k][v]
            cnt >>= 1
            k += 1
        blocks, v, cnt, k = [], b, dep[b] - dep[l], 0
        while cnt:  # the rest down to b: blocks found from b up, joined top first, each read downward
            if cnt & 1:
                blocks.append(down[k][v])
                v = jump[k][v]
            cnt >>= 1
            k += 1
        for d in reversed(blocks):
            res = d if res is None else edgeCombine(res, d)
        if res is None:
            raise IndexError(f"edgePathQuery: needs a != b (a path from a node to itself has no edges), "
                             f"got a = b = {a}")
        return res

    # ---- walks: edgeFirstFailOnPath / edgeFirstFailUp (the site's walks checkbox) ----
    # O(log n) -- returns (node1, node2), the first failing edge as its two end nodes: node1 is the end nearer a, node2
    # the end nearer b. Walking from a to b, edges are joined on one at a time; the first edge that makes edgeOk(the
    # edges joined so far, x) false is the answer (edgeOk: the condition you fill in at the top). (-1, -1) when no edge
    # fails (and when a == b: no edges)
    def edgeFirstFailOnPath(self, a, b, x):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgeFirstFailOnPath", a, b)
        l, dep, jump, up, down = self.lca(a, b), self.dep, self.jump, self.edgeUp, self.edgeDown
        acc, v, cnt = None, a, dep[a] - dep[l]  # acc: everything passed so far, in walking order
        for k in range(len(jump) - 1, -1, -1):  # a up to the lca: the biggest blocks that still pass, biggest first
            if 1 << k <= cnt:
                cand = up[k][v] if acc is None else edgeCombine(acc, up[k][v])
                if edgeOk(cand, x):
                    acc, v, cnt = cand, jump[k][v], cnt - (1 << k)
        if cnt:  # stopped before the lca: v is the lower end of the edge where it fails
            return v, self.par[v]
        # the rest down to b, as blocks (2^k edges, v the bottom one): found from b up, walked top first
        blocks, v, cnt, k = [], b, dep[b] - dep[l], 0
        while cnt:
            if cnt & 1:
                blocks.append((k, v))
                v = jump[k][v]
            cnt >>= 1
            k += 1
        for k, v in reversed(blocks):
            cand = down[k][v] if acc is None else edgeCombine(acc, down[k][v])
            if edgeOk(cand, x):  # the whole block passes
                acc = cand
                continue
            while k:  # it fails inside this block: its top half first
                k -= 1
                top = jump[k][v]  # (the bottom one of the top half)
                cand = down[k][top] if acc is None else edgeCombine(acc, down[k][top])
                if edgeOk(cand, x):  # the top half passes: the failure is in the bottom half
                    acc = cand
                else:
                    v = top
            return self.par[v], v
        return (-1, -1)

    # O(log n) -- returns (node1, node2), the first failing edge going up from node: node1 is its lower end, node2 its
    # upper end (node1's parent). The same as edgeFirstFailOnPath(node, root, x). (-1, -1) when no edge up to the root
    # fails. The highest node you can reach is node1 (node itself when the edge above node fails), or the root when (-1,
    # -1)
    def edgeFirstFailUp(self, node, x):
        if not self.lo <= node <= self.hi:
            self._bad("edgeFirstFailUp", node)
        return self.edgeFirstFailOnPath(node, self.root, x)
    # ---- end of walks ----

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
