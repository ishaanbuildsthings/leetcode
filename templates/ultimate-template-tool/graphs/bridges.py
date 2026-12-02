# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/graphs/bridges.py

# info = buildBridges(edges)
#   A bridge is an edge that, if removed, splits its connected piece of the graph in two
#   edges is a list of undirected edges [[node1, node2], ...]; repeated edges and
#   self-loops are fine
#   The nodes are 0..n-1 or 1..n, sized from the largest label, so nothing else has to be passed
#   (a node with no edges can't affect any answer, so how many nodes there are doesn't matter)
#   For example: buildBridges([[1, 2], [2, 3], [3, 1], [3, 4], [4, 5], [5, 6], [5, 6]])
#
# info.bridgeEdges -> every bridge, e.g. [[3, 4], [4, 5]]
#   Each edge is written exactly as you gave it, in the order you gave them
#
#   Here 1, 2, 3 form a triangle, so removing any one of those edges still leaves another way
#   around. 5 - 6 is listed twice, so neither copy is a bridge: the other copy still connects them
#
# info.isBridge[i] -> whether edges[i] is a bridge, e.g. [False, False, False, True, True, False, False]
#
# info.sides(i) -> once edges[i] is removed, how many nodes are left on node1's side and how many
#   on node2's side
#   info.sides(3) -> (3, 3)    removing 3 - 4 leaves 1, 2, 3 on one side and 4, 5, 6 on the other
#   info.sides(4) -> (4, 2)    removing 4 - 5 leaves 1, 2, 3, 4 on one side and 5, 6 on the other
#   info.sides(0) -> (6, 6)    1 - 2 isn't a bridge, so nothing splits: both are the whole piece
#   Only nodes connected to that edge are counted, not the rest of the graph
#
# info.separates(i, a, b) -> whether removing edges[i] cuts a off from b
#   info.separates(3, 1, 6) -> True     1 and 6 are on opposite sides of 3 - 4
#   info.separates(3, 1, 2) -> False    3 - 4 is a bridge, but 1 and 2 are on the same side of it
#   info.separates(0, 1, 2) -> False    1 - 2 isn't a bridge
#   Also False when a and b weren't connected to begin with
#
# O(V + E) time and space to build, V = number of nodes, E = number of edges. Every call after that is O(1)


class Bridges:
    def __init__(self, edges, isBridge, lowerEnd, tin, subtreeSize, rootOf):
        self.isBridge = isBridge
        self.bridgeEdges = [list(edges[i]) for i in range(len(edges)) if isBridge[i]]
        self._firstEnd = [node1 for node1, _ in edges]
        self._lowerEnd = lowerEnd
        self._tin = tin  # the search enters a subtree's nodes one after another: tin[top] .. tin[top] + size - 1
        self._subtreeSize = subtreeSize
        self._rootOf = rootOf

    def _checkEdge(self, i):
        if not 0 <= i < len(self.isBridge):
            raise IndexError(f"Bridges: edge index {i} is outside 0..{len(self.isBridge) - 1}")

    def sides(self, i):
        self._checkEdge(i)
        node1 = self._firstEnd[i]
        whole = self._subtreeSize[self._rootOf[node1]]
        if not self.isBridge[i]:
            return (whole, whole)
        lower = self._lowerEnd[i]
        below = self._subtreeSize[lower]
        return (below, whole - below) if lower == node1 else (whole - below, below)

    def separates(self, i, a, b):
        self._checkEdge(i)
        if a < 0 or b < 0:
            raise ValueError(f"Bridges: separates({i}, {a}, {b}) has a negative label")
        size = len(self._tin)
        # a label past the largest one is a node with no edges; an edge only separates nodes of its own piece
        if not self.isBridge[i] or a >= size or b >= size or self._rootOf[a] != self._rootOf[b]:
            return False
        start = self._tin[self._lowerEnd[i]]
        end = start + self._subtreeSize[self._lowerEnd[i]]
        return (start <= self._tin[a] < end) != (start <= self._tin[b] < end)


def buildBridges(edges):
    size = 0
    for node1, node2 in edges:
        if node1 < 0 or node2 < 0:
            raise ValueError(f"buildBridges: edge ({node1}, {node2}) has a negative label")
        size = max(size, node1 + 1, node2 + 1)
    adj = [[] for _ in range(size)]
    for edgeId, (node1, node2) in enumerate(edges):
        adj[node1].append((node2, edgeId))
        adj[node2].append((node1, edgeId))

    # depth-first search: low[node] = the earliest entry time reachable from node's subtree using one back edge.
    # The edge into a child is a bridge when nothing below the child reaches back above it
    tin = [-1] * size
    low = [0] * size
    nextIdx = [0] * size
    parentEdge = [-1] * size
    subtreeSize = [1] * size  # nodes in node's subtree of the search, itself included
    rootOf = [-1] * size  # the node its search started from, so subtreeSize[rootOf[node]] = its whole piece
    lowerEnd = [-1] * len(edges)  # for a bridge, its end farther from the root
    isBridge = [False] * len(edges)
    timer = 0
    for root in range(size):
        if tin[root] != -1:
            continue
        tin[root] = low[root] = timer
        timer += 1
        rootOf[root] = root
        stack = [root]
        while stack:
            node = stack[-1]
            if nextIdx[node] < len(adj[node]):
                nxt, edgeId = adj[node][nextIdx[node]]
                nextIdx[node] += 1
                if edgeId == parentEdge[node]:  # skip only that one edge, so a repeated edge counts as a way back
                    continue
                if tin[nxt] == -1:
                    parentEdge[nxt] = edgeId
                    rootOf[nxt] = root
                    tin[nxt] = low[nxt] = timer
                    timer += 1
                    stack.append(nxt)
                elif tin[nxt] < low[node]:
                    low[node] = tin[nxt]
            else:
                stack.pop()
                if stack:
                    par = stack[-1]
                    subtreeSize[par] += subtreeSize[node]
                    if low[node] < low[par]:
                        low[par] = low[node]
                    if low[node] > tin[par]:
                        isBridge[parentEdge[node]] = True
                        lowerEnd[parentEdge[node]] = node
    return Bridges(edges, isBridge, lowerEnd, tin, subtreeSize, rootOf)
