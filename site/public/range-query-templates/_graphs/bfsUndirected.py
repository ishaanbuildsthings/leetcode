# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/graphs/bfsUndirected.py

# dist, prev = bfsUndirected(edges, numNodes, oneIndexed, source)
#   edges is a list of undirected edges [[node1, node2], ...], usable both ways, each one step
#   numNodes is how many nodes there are (it has to be passed since a node with no edges never shows up otherwise)
#   oneIndexed is True when the nodes are 1..numNodes, False when they're 0..numNodes-1
#   source is the node every distance is measured from
#   For example: bfsUndirected([[1, 2], [1, 3], [3, 4], [2, 4], [4, 5]], 6, True, 1)   (node 6 has no edges)
#
# dist -> the fewest edges from source to every node, e.g. [None, 0, 1, 1, 2, 3, None]
#   dist[node] is None if node can't be reached from source, like 6 here. With oneIndexed, dist[0]
#   isn't a node and is always None. Here 5 is 3 edges away
#
# prev -> the node right before each node on a shortest route from source, e.g. [None, None, 1, 1, 2, 4, None]
#   Only needed to rebuild the route itself: start at the target and keep stepping to prev until
#   you reach source, then reverse. Here the route to 5 is 1 -> 2 -> 4 -> 5.
#   None for source itself and for nodes that can't be reached
#
# O(V + E) time and space
from collections import deque


def bfsUndirected(edges, numNodes, oneIndexed: bool, source):
    firstNode = 1 if oneIndexed else 0
    size = firstNode + numNodes
    if not firstNode <= source < size:
        raise ValueError(f"bfsUndirected: source {source} is outside the nodes {firstNode}..{size - 1}")
    adj = [[] for _ in range(size)]
    for a, b in edges:
        if not (firstNode <= a < size and firstNode <= b < size):
            raise ValueError(f"bfsUndirected: edge ({a}, {b}) is outside the nodes {firstNode}..{size - 1}")
        adj[a].append(b)
        adj[b].append(a)
    dist = [None] * size
    prev = [None] * size
    dist[source] = 0
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for nxt in adj[node]:
            if dist[nxt] is None:  # the first time a node is reached is the fewest edges
                dist[nxt] = dist[node] + 1
                prev[nxt] = node
                queue.append(nxt)
    return dist, prev
