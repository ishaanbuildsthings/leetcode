// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/graphs/bridges.cpp
#include <bits/stdc++.h>
using namespace std;

// Bridges info = buildBridges(edges);
//   A bridge is an edge that, if removed, splits its connected piece of the graph in two
//   edges is a list of undirected edges {{node1, node2}, ...}; repeated edges and
//   self-loops are fine
//   The nodes are 0..n-1 or 1..n, sized from the largest label, so nothing else has to be passed
//   (a node with no edges can't affect any answer, so how many nodes there are doesn't matter)
//   For example: buildBridges({{1, 2}, {2, 3}, {3, 1}, {3, 4}, {4, 5}, {5, 6}, {5, 6}})
//
// info.bridgeEdges -> every bridge, e.g. {{3, 4}, {4, 5}}
//   Each edge is written exactly as you gave it, in the order you gave them
//
//   Here 1, 2, 3 form a triangle, so removing any one of those edges still leaves another way
//   around. 5 - 6 is listed twice, so neither copy is a bridge: the other copy still connects them
//
// info.isBridge[i] -> whether edges[i] is a bridge, e.g. {false, false, false, true, true, false, false}
//
// info.sides(i) -> once edges[i] is removed, how many nodes are left on node1's side and how many
//   on node2's side
//   info.sides(3) -> {3, 3}    removing 3 - 4 leaves 1, 2, 3 on one side and 4, 5, 6 on the other
//   info.sides(4) -> {4, 2}    removing 4 - 5 leaves 1, 2, 3, 4 on one side and 5, 6 on the other
//   info.sides(0) -> {6, 6}    1 - 2 isn't a bridge, so nothing splits: both are the whole piece
//   Only nodes connected to that edge are counted, not the rest of the graph
//
// info.separates(i, a, b) -> whether removing edges[i] cuts a off from b
//   info.separates(3, 1, 6) -> true     1 and 6 are on opposite sides of 3 - 4
//   info.separates(3, 1, 2) -> false    3 - 4 is a bridge, but 1 and 2 are on the same side of it
//   info.separates(0, 1, 2) -> false    1 - 2 isn't a bridge
//   Also false when a and b weren't connected to begin with
//
// O(V + E) time and space to build, V = number of nodes, E = number of edges. Every call after that is O(1)
struct Bridges {
    vector<bool> isBridge;
    vector<pair<int, int>> bridgeEdges;

    pair<int, int> sides(int i) const {
        checkEdge(i);
        int node1 = firstEnd[i], whole = subtreeSize[rootOf[node1]];
        if (!isBridge[i]) return {whole, whole};
        int lower = lowerEnd[i], below = subtreeSize[lower];
        return lower == node1 ? pair<int, int>{below, whole - below} : pair<int, int>{whole - below, below};
    }

    bool separates(int i, int a, int b) const {
        checkEdge(i);
        if (a < 0 || b < 0) throw invalid_argument("Bridges: separates has a negative label");
        int size = tin.size();
        // a label past the largest one is a node with no edges; an edge only separates nodes of its own piece
        if (!isBridge[i] || a >= size || b >= size || rootOf[a] != rootOf[b]) return false;
        int start = tin[lowerEnd[i]], end = start + subtreeSize[lowerEnd[i]];
        return (start <= tin[a] && tin[a] < end) != (start <= tin[b] && tin[b] < end);
    }

    // filled in by buildBridges
    vector<int> firstEnd, lowerEnd, subtreeSize, rootOf;
    vector<int> tin;  // the search enters a subtree's nodes one after another: tin[top] .. tin[top] + size - 1

    void checkEdge(int i) const {
        if (i < 0 || i >= (int)isBridge.size()) throw out_of_range("Bridges: edge index is outside 0..len(edges)-1");
    }
};

Bridges buildBridges(const vector<pair<int, int>>& edges) {
    int size = 0;
    for (auto [node1, node2] : edges) {
        if (node1 < 0 || node2 < 0) throw invalid_argument("buildBridges: an edge has a negative label");
        size = max({size, node1 + 1, node2 + 1});
    }
    vector<vector<pair<int, int>>> adj(size);  // (neighbor, edge id)
    for (int edgeId = 0; edgeId < (int)edges.size(); edgeId++) {
        auto [node1, node2] = edges[edgeId];
        adj[node1].push_back({node2, edgeId});
        adj[node2].push_back({node1, edgeId});
    }

    // depth-first search: low[node] = the earliest entry time reachable from node's subtree using one back edge.
    // The edge into a child is a bridge when nothing below the child reaches back above it
    vector<int> tin(size, -1), low(size, 0), nextIdx(size, 0), parentEdge(size, -1);
    vector<int> subtreeSize(size, 1);  // nodes in node's subtree of the search, itself included
    vector<int> rootOf(size, -1);  // the node its search started from, so subtreeSize[rootOf[node]] = its whole piece
    vector<int> lowerEnd(edges.size(), -1);  // for a bridge, its end farther from the root
    vector<bool> isBridge(edges.size(), false);
    int timer = 0;
    vector<int> stack;
    for (int root = 0; root < size; root++) {
        if (tin[root] != -1) continue;
        tin[root] = low[root] = timer++;
        rootOf[root] = root;
        stack.push_back(root);
        while (!stack.empty()) {
            int node = stack.back();
            if (nextIdx[node] < (int)adj[node].size()) {
                auto [nxt, edgeId] = adj[node][nextIdx[node]++];
                if (edgeId == parentEdge[node]) continue;  // skip only that one edge, so a repeated edge counts as a way back
                if (tin[nxt] == -1) {
                    parentEdge[nxt] = edgeId;
                    rootOf[nxt] = root;
                    tin[nxt] = low[nxt] = timer++;
                    stack.push_back(nxt);
                } else {
                    low[node] = min(low[node], tin[nxt]);
                }
            } else {
                stack.pop_back();
                if (!stack.empty()) {
                    int par = stack.back();
                    subtreeSize[par] += subtreeSize[node];
                    low[par] = min(low[par], low[node]);
                    if (low[node] > tin[par]) {
                        isBridge[parentEdge[node]] = true;
                        lowerEnd[parentEdge[node]] = node;
                    }
                }
            }
        }
    }
    Bridges info;
    for (int i = 0; i < (int)edges.size(); i++) {
        if (isBridge[i]) info.bridgeEdges.push_back(edges[i]);
        info.firstEnd.push_back(edges[i].first);
    }
    info.isBridge = move(isBridge);
    info.lowerEnd = move(lowerEnd);
    info.tin = move(tin);
    info.subtreeSize = move(subtreeSize);
    info.rootOf = move(rootOf);
    return info;
}
