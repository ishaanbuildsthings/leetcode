// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/graphs/bfsUndirected.cpp
#include <bits/stdc++.h>
using namespace std;

// auto [dist, prev] = bfsUndirected(edges, numNodes, oneIndexed, source);
//   edges is a list of undirected edges {{node1, node2}, ...}, usable both ways, each one step
//   numNodes is how many nodes there are (it has to be passed since a node with no edges never shows up otherwise)
//   oneIndexed is true when the nodes are 1..numNodes, false when they're 0..numNodes-1
//   source is the node every distance is measured from
//   For example: bfsUndirected({{1, 2}, {1, 3}, {3, 4}, {2, 4}, {4, 5}}, 6, true, 1)   (node 6 has no edges)
//
// dist -> the fewest edges from source to every node, e.g. {-1, 0, 1, 1, 2, 3, -1}
//   dist[node] is -1 if node can't be reached from source, like 6 here. With oneIndexed, dist[0]
//   isn't a node and is always -1. Here 5 is 3 edges away
//
// prev -> the node right before each node on a shortest route from source, e.g. {-1, -1, 1, 1, 2, 4, -1}
//   Only needed to rebuild the route itself: start at the target and keep stepping to prev until
//   you reach source, then reverse. Here the route to 5 is 1 -> 2 -> 4 -> 5.
//   -1 for source itself and for nodes that can't be reached
//
// O(V + E) time and space
pair<vector<int>, vector<int>> bfsUndirected(const vector<pair<int, int>>& edges, int numNodes, bool oneIndexed, int source) {
    int firstNode = oneIndexed ? 1 : 0, size = firstNode + numNodes;
    if (source < firstNode || source >= size) throw out_of_range("bfsUndirected: source is outside the nodes");
    vector<vector<int>> adj(size);
    for (auto [a, b] : edges) {
        if (a < firstNode || a >= size || b < firstNode || b >= size)
            throw out_of_range("bfsUndirected: an edge is outside the nodes 0..numNodes-1 (or 1..numNodes)");
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    vector<int> dist(size, -1), prev(size, -1);
    deque<int> queue = {source};
    dist[source] = 0;
    while (!queue.empty()) {
        int node = queue.front();
        queue.pop_front();
        for (int nxt : adj[node]) {
            if (dist[nxt] == -1) {  // the first time a node is reached is the fewest edges
                dist[nxt] = dist[node] + 1;
                prev[nxt] = node;
                queue.push_back(nxt);
            }
        }
    }
    return {dist, prev};
}
