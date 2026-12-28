# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/graphs/zeroOneBfsUndirected.py

# dist, prev = zeroOneBfsUndirected(edges, numNodes, oneIndexed, source)
#   edges is a list of undirected weighted edges [[node1, node2, weight], ...], usable both ways, every weight 0 or 1
#   numNodes is how many nodes there are (it has to be passed since a node with no edges never shows up otherwise)
#   oneIndexed is True when the nodes are 1..numNodes, False when they're 0..numNodes-1
#   source is the node every distance is measured from
#   For example: zeroOneBfsUndirected([[1, 2, 1], [1, 3, 0], [3, 2, 0], [2, 4, 1]], 5, True, 1)   (node 5 has no edges)
#
# dist -> the cheapest total weight from source to every node, e.g. [None, 0, 0, 0, 1, None]
#   dist[node] is None if node can't be reached from source, like 5 here. With oneIndexed, dist[0]
#   isn't a node and is always None. Here the cheapest route to 4 costs 1
#
# prev -> the node right before each node on a shortest route from source, e.g. [None, None, 3, 1, 2, None]
#   Only needed to rebuild the route itself: start at the target and keep stepping to prev until
#   you reach source, then reverse. Here the route to 4 is 1 -> 3 -> 2 -> 4.
#   None for source itself and for nodes that can't be reached
#
# O(V + E) time and space. A weight other than 0 or 1 raises ValueError (use Dijkstra for those)
from collections import deque


def zeroOneBfsUndirected(edges, numNodes, oneIndexed: bool, source):
    firstNode = 1 if oneIndexed else 0
    size = firstNode + numNodes
    if not firstNode <= source < size:
        raise ValueError(f"zeroOneBfsUndirected: source {source} is outside the nodes {firstNode}..{size - 1}")
    adj = [[] for _ in range(size)]
    for a, b, w in edges:
        if not (firstNode <= a < size and firstNode <= b < size):
            raise ValueError(f"zeroOneBfsUndirected: edge ({a}, {b}) is outside the nodes {firstNode}..{size - 1}")
        if w != 0 and w != 1:
            raise ValueError(f"zeroOneBfsUndirected: edge ({a}, {b}) has weight {w}, but every weight must be 0 or 1")
        adj[a].append((b, w))
        adj[b].append((a, w))
    dist = [None] * size
    prev = [None] * size
    dist[source] = 0
    queue = deque([(0, source)])
    while queue:
        d, node = queue.popleft()
        if d > dist[node]:
            continue  # an older entry for a node that was reached cheaper since
        for nxt, w in adj[node]:
            nd = d + w
            if dist[nxt] is None or nd < dist[nxt]:
                dist[nxt] = nd
                prev[nxt] = node
                if w == 0:
                    queue.appendleft((nd, nxt))  # same distance: goes first
                else:
                    queue.append((nd, nxt))
    return dist, prev
