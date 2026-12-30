# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-trees/GenericLazyTreeBoth.py
from bisect import bisect_left

# a node's raw value, e.g. int, str, tuple, ...
NodeVal = int

# what a stretch of nodes is summed up as. Can replace this tuple with an entire class and it works
NodeData = tuple

# a pending update to every node of a stretch, e.g. add
# We never need to worry about initializing empty tags or anything, these tags come in via the update calls or when
# pushed down from parents
NodeTag = int


# the data of one node (node: its label)
def nodeLeaf(v: NodeVal, node: int) -> NodeData:
    # return (v, v, v, 1)  # (tot, the value at the first end, at the last end, len)
    pass


# two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
# after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
# any two neighbouring stretches (inside its segment tree, and when it puts the pieces of a path together), and where a
# path walks up a stretch it has already turned that stretch around with nodeReverse
def nodeCombine(left: NodeData, right: NodeData) -> NodeData:
    # return (left[0] + right[0], left[1], right[2], left[3] + right[3])
    pass


# the data of the same stretch read backwards
def nodeReverse(data: NodeData) -> NodeData:
    # return (data[0], data[2], data[1], data[3])  # (read backwards, the two ends trade places)
    pass


# return new data: this data after tag is applied to it. This function is never called with a tag that never existed,
# but tags can have things like pending false values or pending no-ops (for instance two lazy bools canceling) and we
# still need to check for this and no-op (could just return the original data)
def nodeApply(data: NodeData, tag: NodeTag) -> NodeData:
    # return (data[0] + tag * data[3], data[1] + tag, data[2] + tag, data[3])
    pass


# one tag that does what old does and then what newer does. Only ever called with two real tags: old is already waiting
# at a slot when newer arrives there (the first tag to reach a slot is just stored as it is)
def nodeCompose(old: NodeTag, newer: NodeTag) -> NodeTag:
    # return old + newer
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

# a pending update to every edge of a stretch, e.g. add
# We never need to worry about initializing empty tags or anything, these tags come in via the update calls or when
# pushed down from parents
EdgeTag = int


# the data of one edge (a and b: its two ends, a the one nearer the root)
def edgeLeaf(w: EdgeVal, a: int, b: int) -> EdgeData:
    # return (w, w, w, 1)  # (tot, the weight at the first end, at the last end, len)
    pass


# two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
# after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
# any two neighbouring stretches (inside its segment tree, and when it puts the pieces of a path together), and where a
# path walks up a stretch it has already turned that stretch around with edgeReverse
def edgeCombine(left: EdgeData, right: EdgeData) -> EdgeData:
    # return (left[0] + right[0], left[1], right[2], left[3] + right[3])
    pass


# the data of the same stretch read backwards
def edgeReverse(data: EdgeData) -> EdgeData:
    # return (data[0], data[2], data[1], data[3])  # (read backwards, the two ends trade places)
    pass


# return new data: this data after tag is applied to it. This function is never called with a tag that never existed,
# but tags can have things like pending false values or pending no-ops (for instance two lazy bools canceling) and we
# still need to check for this and no-op (could just return the original data)
def edgeApply(data: EdgeData, tag: EdgeTag) -> EdgeData:
    # return (data[0] + tag * data[3], data[1] + tag, data[2] + tag, data[3])
    pass


# one tag that does what old does and then what newer does. Only ever called with two real tags: old is already waiting
# at a slot when newer arrives there (the first tag to reach a slot is just stored as it is)
def edgeCompose(old: EdgeTag, newer: EdgeTag) -> EdgeTag:
    # return old + newer
    pass


# ---- walks: edgeOk, the condition edgeFirstFailOnPath / edgeFirstFailUp test (the site's walks checkbox) ----
# The condition the walks test. data: the combined EdgeData of the edges a walk has passed so far (from where it
# started, in walking order), the same EdgeData edgePathQuery returns. x: what you passed to the walk (a bound, a k, a
# budget, ...). As the path grows, edgeOk must hold for a while and then fail for good.
def edgeOk(data: EdgeData, x) -> bool:
    # return data[3] <= x  # (at most x edges so far: the walks stop at the (x + 1)-th)
    pass
# ---- end of walks ----


# A lazy segment tree with no identity value: a slot that covers nothing holds None, and a slot with no tag waiting
# holds _NO_TAG. data: one item per leaf, in order
class _LazySeg:
    _NO_TAG = object()  # (so any tag value works, None too)

    def __init__(self, data, combine, apply, compose):
        self.n = n = len(data)
        self.cap = cap = 1 << max(0, (n - 1).bit_length())
        self.lg = cap.bit_length() - 1
        self.combine, self.apply, self.compose = combine, apply, compose
        # (None: a slot over the padding past n only)
        self.t = t = [None] * cap + data + [None] * (cap - n)
        # lz[k]: the tag waiting for slot k's two children
        self.lz = [_LazySeg._NO_TAG] * cap
        for k in range(cap - 1, 0, -1):
            t[k] = t[2 * k] if t[2 * k + 1] is None else combine(t[2 * k], t[2 * k + 1])

    def _applyAt(self, k, tag):
        t = self.t
        if t[k] is None:
            return
        t[k] = self.apply(t[k], tag)
        if k < self.cap:
            lz = self.lz
            lz[k] = tag if lz[k] is _LazySeg._NO_TAG else self.compose(lz[k], tag)

    def _push(self, k):
        tag = self.lz[k]
        if tag is not _LazySeg._NO_TAG:
            self._applyAt(2 * k, tag)
            self._applyAt(2 * k + 1, tag)
            self.lz[k] = _LazySeg._NO_TAG

    def _pull(self, k):
        t = self.t
        t[k] = t[2 * k] if t[2 * k + 1] is None else self.combine(t[2 * k], t[2 * k + 1])

    # hands down the tags above the leaf range [l, r) (l and r already offset by cap)
    def _pushAbove(self, l, r):
        for i in range(self.lg, 0, -1):
            if (l >> i) << i != l:
                self._push(l >> i)
            if (r >> i) << i != r:
                self._push((r - 1) >> i)

    # the data of item i
    def get(self, i):
        k = self.cap + i
        for j in range(self.lg, 0, -1):
            self._push(k >> j)
        return self.t[k]

    # every item, in order (hands every waiting tag down first)
    def getAll(self):
        for k in range(1, self.cap):
            self._push(k)
        return self.t[self.cap:self.cap + self.n]

    # item i becomes data
    def set(self, i, data):
        k = self.cap + i
        for j in range(self.lg, 0, -1):
            self._push(k >> j)
        self.t[k] = data
        for j in range(1, self.lg + 1):
            self._pull(k >> j)

    # items l..r joined in order (needs l <= r)
    def query(self, l, r):
        l += self.cap
        r += self.cap + 1
        self._pushAbove(l, r)
        t, combine = self.t, self.combine
        sl = sr = None
        while l < r:
            if l & 1:
                sl = t[l] if sl is None else combine(sl, t[l])
                l += 1
            if r & 1:
                r -= 1
                sr = t[r] if sr is None else combine(t[r], sr)
            l >>= 1
            r >>= 1
        if sl is None:
            return sr
        if sr is None:
            return sl
        return combine(sl, sr)

    # tag applied to every one of items l..r (needs l <= r)
    def update(self, l, r, tag):
        l += self.cap
        r += self.cap + 1
        self._pushAbove(l, r)
        a, b = l, r
        while a < b:
            if a & 1:
                self._applyAt(a, tag)
                a += 1
            if b & 1:
                b -= 1
                self._applyAt(b, tag)
            a >>= 1
            b >>= 1
        for i in range(1, self.lg + 1):
            if (l >> i) << i != l:
                self._pull(l >> i)
            if (r >> i) << i != r:
                self._pull((r - 1) >> i)

    # ---- walks: walk, what the first-fail walks use (the site's walks checkbox) ----
    # Items l..r one at a time (r down to l when backwards, each read with flip then), joined onto acc (None: nothing
    # yet): (the first item where ok(acc joined with the items so far, x) is false, or -1; acc joined with every item
    # passed)
    def walk(self, l, r, acc, ok, x, backwards, flip=None):
        self._pushAbove(l + self.cap, r + self.cap + 1)
        t, combine, cap = self.t, self.combine, self.cap
        lo, hi, left, right = l + cap, r + cap + 1, [], []
        while lo < hi:  # the slots that exactly cover l..r, in position order
            if lo & 1:
                left.append(lo)
                lo += 1
            if hi & 1:
                hi -= 1
                right.append(hi)
            lo >>= 1
            hi >>= 1
        slots = left + right[::-1]
        if backwards:
            slots.reverse()
        for k in slots:
            piece = t[k] if flip is None else flip(t[k])
            cand = piece if acc is None else combine(acc, piece)
            if ok(cand, x):  # all of slot k passes: take it whole
                acc = cand
                continue
            while k < cap:  # ok fails somewhere inside slot k: find where
                self._push(k)
                k = 2 * k + 1 if backwards else 2 * k  # its first half, in walking order
                piece = t[k] if flip is None else flip(t[k])
                cand = piece if acc is None else combine(acc, piece)
                if ok(cand, x):  # the first half passes: the failure is in the second
                    acc = cand
                    k ^= 1
            return k - cap, acc
        return -1, acc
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
# value to return. An update there does nothing. Nodes go in and come out with your labels, -1 means "none", and a label
# that is not in the tree raises IndexError. Nothing recurses, so a 10^6-node chain is fine.
#
# How it works: one heavy-light pass gives every node a position, so that each heavy chain and each subtree is one
# stretch of positions (pos[node] .. pos[node] + sz[node] - 1). A segment tree over the positions keeps, for each of its
# slots, the data of the nodes (nodeSeg) or of the edges (edgeSeg) under it joined in position order (an edge sits at
# its lower end's position, so the root's position holds none and the edges are items 0 .. n - 2). A subtree is one
# stretch, and a path a..b is O(log n) stretches, one per chain it crosses: the ones on a's side are read backwards,
# which is what the reverse function is for. Nothing here needs an identity value: a slot that covers nothing is marked
# as such and left out, and a path's pieces are joined starting from the first one; a tag waits at the O(log n) slots
# that cover a stretch until something below one of them is needed, and a slot with no tag waiting is marked as such
# too.
class Tree:
    # O(n) -- builds the layout and the segment trees; raises ValueError when the edges are not one tree on nodes 0..n-1
    # or 1..n, or vals has the wrong length or an edge has no weight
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
        self.nodeSeg = _LazySeg([nodeLeaf(vals[v], v) for v in order], nodeCombine, nodeApply, nodeCompose)
        for e in edges:
            if len(e) != 3:
                raise ValueError(f"Tree: every edge needs its weight here, (a, b, w), got {e}")
        above = [None] * (hi + 1)  # above[v]: the weight of the edge above v (the root has none)
        for e in edges:
            above[e[0] if par[e[0]] == e[1] else e[1]] = e[2]
        # the edge above the node at position p is item p - 1 (position 0 is the root: no edge)
        self.edgeSeg = _LazySeg([edgeLeaf(above[v], par[v], v) for v in order[1:]], edgeCombine, edgeApply, edgeCompose)

    # O(log n) -- the data of node alone
    def nodeGet(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeGet", node)
        return self.nodeSeg.get(self.pos[node])

    # O(log n) -- the value of node becomes val
    def nodeAssign(self, node, val):
        if not self.lo <= node <= self.hi:
            self._bad("nodeAssign", node)
        self.nodeSeg.set(self.pos[node], nodeLeaf(val, node))

    # O(log n) -- tag applied to node
    def nodeUpdate(self, node, tag):
        if not self.lo <= node <= self.hi:
            self._bad("nodeUpdate", node)
        p = self.pos[node]
        self.nodeSeg.update(p, p, tag)

    # O(n) -- every node's data, shaped like vals: res[node] is node's data (res[0] unused when nodes are 1..n)
    def nodeGetAll(self):
        a = self.nodeSeg.getAll()
        res = [a[p] for p in self.pos]
        if self.lo:
            res[0] = None  # no node 0
        return res

    # O(log^2 n) -- the data of the nodes on the path a..b, read a -> b
    def nodePathQuery(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathQuery", a, b)
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        query = self.nodeSeg.query
        res = None
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                piece = nodeReverse(query(l, r))
                res = piece if res is None else nodeCombine(res, piece)
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] >= pos[b]:  # the piece holding the lca: b is the top
            l, r = pos[b], pos[a]
            piece = nodeReverse(query(l, r))
            res = piece if res is None else nodeCombine(res, piece)
        else:
            l, r = pos[a], pos[b]
            piece = query(l, r)
            res = piece if res is None else nodeCombine(res, piece)
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            piece = query(l, r)
            res = piece if res is None else nodeCombine(res, piece)
        return res

    # O(log^2 n) -- tag applied to every one of the nodes on the path a..b
    def nodePathUpdate(self, a, b, tag):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodePathUpdate", a, b)
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        update = self.nodeSeg.update
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            update(pos[head[a]], pos[a], tag)
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        update(l, r, tag)

    # O(log n) -- the data of the nodes in node's subtree (read in position order: a node, then its heavy child's
    # subtree, then the others'; only an answer that does not depend on the order means anything here)
    def nodeSubtreeQuery(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeQuery", node)
        l = self.pos[node]
        return self.nodeSeg.query(l, l + self.sz[node] - 1)

    # O(log n) -- tag applied to every node in node's subtree
    def nodeSubtreeUpdate(self, node, tag):
        if not self.lo <= node <= self.hi:
            self._bad("nodeSubtreeUpdate", node)
        l = self.pos[node]
        self.nodeSeg.update(l, l + self.sz[node] - 1, tag)

    # ---- walks: nodeFirstFailOnPath / nodeFirstFailUp (the site's walks checkbox) ----
    # O(log^2 n) -- returns v, the first failing node walking from a to b (a itself first): the first v where
    # nodeOk(nodePathQuery(a, v), x) is false (nodeOk: the condition you fill in at the top). -1 when no node fails
    def nodeFirstFailOnPath(self, a, b, x):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("nodeFirstFailOnPath", a, b)
        head, par, dep, pos, order = self.head, self.par, self.dep, self.pos, self.order
        walk = self.nodeSeg.walk
        acc = None  # everything passed so far, joined in walking order
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                i, acc = walk(l, r, acc, nodeOk, x, True, nodeReverse)
                if i >= 0:
                    return order[i]
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] >= pos[b]:  # the piece holding the lca: b is the top
            l, r = pos[b], pos[a]
            i, acc = walk(l, r, acc, nodeOk, x, True, nodeReverse)
            if i >= 0:
                return order[i]
        else:
            l, r = pos[a], pos[b]
            i, acc = walk(l, r, acc, nodeOk, x, False)
            if i >= 0:
                return order[i]
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            i, acc = walk(l, r, acc, nodeOk, x, False)
            if i >= 0:
                return order[i]
        return -1

    # O(log^2 n) -- returns v, the first failing node going up from node (node itself first; the same as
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

    # O(log n) -- the data of the edge a - b alone; a and b are the edge's two ends, in either order
    def edgeGet(self, a, b):
        v = self._edge("edgeGet", a, b)
        return self.edgeSeg.get(self.pos[v] - 1)

    # O(log n) -- the weight of the edge a - b becomes w; a and b are the edge's two ends, in either order
    def edgeAssign(self, a, b, w):
        v = self._edge("edgeAssign", a, b)
        self.edgeSeg.set(self.pos[v] - 1, edgeLeaf(w, self.par[v], v))

    # O(log n) -- tag applied to the edge a - b; a and b are the edge's two ends, in either order
    def edgeUpdate(self, a, b, tag):
        v = self._edge("edgeUpdate", a, b)
        p = self.pos[v] - 1
        self.edgeSeg.update(p, p, tag)

    # O(n) -- every edge as (parent, child, data), sorted by child
    def edgeGetAll(self):
        a, par, pos = self.edgeSeg.getAll(), self.par, self.pos
        return [(par[v], v, a[pos[v] - 1]) for v in range(self.lo, self.hi + 1) if par[v] >= 0]

    # O(log^2 n) -- the data of the edges on the path a..b, read a -> b; raises IndexError when a == b (no edges)
    def edgePathQuery(self, a, b):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathQuery", a, b)
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        query = self.edgeSeg.query
        res = None
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                piece = edgeReverse(query(l - 1, r - 1))
                res = piece if res is None else edgeCombine(res, piece)
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] > pos[b]:  # the piece holding the lca (b): its edges sit after the lca's position
            l, r = pos[b] + 1, pos[a]
            piece = edgeReverse(query(l - 1, r - 1))
            res = piece if res is None else edgeCombine(res, piece)
        elif pos[a] < pos[b]:
            l, r = pos[a] + 1, pos[b]
            piece = query(l - 1, r - 1)
            res = piece if res is None else edgeCombine(res, piece)
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            piece = query(l - 1, r - 1)
            res = piece if res is None else edgeCombine(res, piece)
        if res is None:
            raise IndexError(f"edgePathQuery: needs a != b (a path from a node to itself has no edges), "
                             f"got a = b = {a}")
        return res

    # O(log^2 n) -- tag applied to every one of the edges on the path a..b (nothing when a == b)
    def edgePathUpdate(self, a, b, tag):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgePathUpdate", a, b)
        head, par, dep, pos = self.head, self.par, self.dep, self.pos
        update = self.edgeSeg.update
        while head[a] != head[b]:
            if dep[head[a]] < dep[head[b]]:
                a, b = b, a
            update(pos[head[a]] - 1, pos[a] - 1, tag)
            a = par[head[a]]
        l, r = pos[a], pos[b]
        if l > r:
            l, r = r, l
        if l < r:  # (the lca's own position is the edge above it)
            update(l, r - 1, tag)

    # O(log n) -- the data of the edges below node (read in position order: a node, then its heavy child's subtree, then
    # the others'; only an answer that does not depend on the order means anything here); raises IndexError when node is
    # a leaf (no edges)
    def edgeSubtreeQuery(self, node):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeQuery", node)
        l = self.pos[node]
        if self.sz[node] == 1:
            raise IndexError(f"edgeSubtreeQuery: node {node} is a leaf, so there are no edges below it")
        return self.edgeSeg.query(l, l + self.sz[node] - 2)

    # O(log n) -- tag applied to every edge below node (nothing when node is a leaf)
    def edgeSubtreeUpdate(self, node, tag):
        if not self.lo <= node <= self.hi:
            self._bad("edgeSubtreeUpdate", node)
        l = self.pos[node]
        if self.sz[node] > 1:
            self.edgeSeg.update(l, l + self.sz[node] - 2, tag)

    # ---- walks: edgeFirstFailOnPath / edgeFirstFailUp (the site's walks checkbox) ----
    # O(log^2 n) -- returns (node1, node2), the first failing edge as its two end nodes: node1 is the end nearer a,
    # node2 the end nearer b. Walking from a to b, edges are joined on one at a time; the first edge that makes
    # edgeOk(the edges joined so far, x) false is the answer (edgeOk: the condition you fill in at the top). (-1, -1)
    # when no edge fails (and when a == b: no edges)
    def edgeFirstFailOnPath(self, a, b, x):
        if not (self.lo <= a <= self.hi and self.lo <= b <= self.hi):
            self._bad("edgeFirstFailOnPath", a, b)
        head, par, dep, pos, order = self.head, self.par, self.dep, self.pos, self.order
        walk = self.edgeSeg.walk
        acc = None  # everything passed so far, joined in walking order
        downs = []  # the chain pieces on b's side, bottom first (walked last, top first)
        while head[a] != head[b]:
            if dep[head[a]] >= dep[head[b]]:
                l, r = pos[head[a]], pos[a]
                i, acc = walk(l - 1, r - 1, acc, edgeOk, x, True, edgeReverse)
                if i >= 0:
                    v = order[i + 1]  # (item p - 1 is the edge above the node at position p)
                    return v, par[v]
                a = par[head[a]]
            else:
                downs.append(b)
                b = par[head[b]]
        if pos[a] > pos[b]:  # the piece holding the lca (b): its edges sit after the lca's position
            l, r = pos[b] + 1, pos[a]
            i, acc = walk(l - 1, r - 1, acc, edgeOk, x, True, edgeReverse)
            if i >= 0:
                v = order[i + 1]  # (item p - 1 is the edge above the node at position p)
                return v, par[v]
        elif pos[a] < pos[b]:
            l, r = pos[a] + 1, pos[b]
            i, acc = walk(l - 1, r - 1, acc, edgeOk, x, False)
            if i >= 0:
                v = order[i + 1]  # (item p - 1 is the edge above the node at position p)
                return par[v], v
        for d in reversed(downs):
            l, r = pos[head[d]], pos[d]
            i, acc = walk(l - 1, r - 1, acc, edgeOk, x, False)
            if i >= 0:
                v = order[i + 1]  # (item p - 1 is the edge above the node at position p)
                return par[v], v
        return (-1, -1)

    # O(log^2 n) -- returns (node1, node2), the first failing edge going up from node: node1 is its lower end, node2 its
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
