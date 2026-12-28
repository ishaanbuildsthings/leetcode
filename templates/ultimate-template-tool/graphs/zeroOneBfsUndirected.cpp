// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/graphs/zeroOneBfsUndirected.cpp
#include <bits/stdc++.h>
using namespace std;

// auto [dist, prev] = zeroOneBfsUndirected(edges, numNodes, oneIndexed, source);
//   edges is a list of undirected weighted edges {{node1, node2, weight}, ...}, usable both ways, every weight 0 or 1
//   numNodes is how many nodes there are (it has to be passed since a node with no edges never shows up otherwise)
//   oneIndexed is true when the nodes are 1..numNodes, false when they're 0..numNodes-1
//   source is the node every distance is measured from
//   For example: zeroOneBfsUndirected({{1, 2, 1}, {1, 3, 0}, {3, 2, 0}, {2, 4, 1}}, 5, true, 1)   (node 5 has no edges)
//
// dist -> the cheapest total weight from source to every node, e.g. {-1, 0, 0, 0, 1, -1}
//   dist[node] is -1 if node can't be reached from source, like 5 here. With oneIndexed, dist[0]
//   isn't a node and is always -1. Here the cheapest route to 4 costs 1
//
// prev -> the node right before each node on a shortest route from source, e.g. {-1, -1, 3, 1, 2, -1}
//   Only needed to rebuild the route itself: start at the target and keep stepping to prev until
//   you reach source, then reverse. Here the route to 4 is 1 -> 3 -> 2 -> 4.
//   -1 for source itself and for nodes that can't be reached
//
// O(V + E) time and space. A weight other than 0 or 1 throws invalid_argument (use Dijkstra for those)
pair<vector<int>, vector<int>> zeroOneBfsUndirected(const vector<array<int, 3>>& edges, int numNodes, bool oneIndexed, int source) {
    int firstNode = oneIndexed ? 1 : 0, size = firstNode + numNodes;
    if (source < firstNode || source >= size) throw out_of_range("zeroOneBfsUndirected: source is outside the nodes");
    vector<vector<pair<int, int>>> adj(size);
    for (auto [a, b, w] : edges) {
        if (a < firstNode || a >= size || b < firstNode || b >= size)
            throw out_of_range("zeroOneBfsUndirected: an edge is outside the nodes 0..numNodes-1 (or 1..numNodes)");
        if (w != 0 && w != 1) throw invalid_argument("zeroOneBfsUndirected: every edge weight must be 0 or 1");
        adj[a].push_back({b, w});
        adj[b].push_back({a, w});
    }
    vector<int> dist(size, -1), prev(size, -1);
    deque<pair<int, int>> queue = {{0, source}};
    dist[source] = 0;
    while (!queue.empty()) {
        auto [d, node] = queue.front();
        queue.pop_front();
        if (d > dist[node]) continue;  // an older entry for a node that was reached cheaper since
        for (auto [nxt, w] : adj[node]) {
            int nd = d + w;
            if (dist[nxt] == -1 || nd < dist[nxt]) {
                dist[nxt] = nd;
                prev[nxt] = node;
                if (w == 0) queue.push_front({nd, nxt});  // same distance: goes first
                else queue.push_back({nd, nxt});
            }
        }
    }
    return {dist, prev};
}
