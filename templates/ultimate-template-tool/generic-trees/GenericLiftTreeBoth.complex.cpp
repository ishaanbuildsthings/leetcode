// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-trees/GenericLiftTreeBoth.complex.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// FAST MODE (this is the only C++ version): sanitizers are skipped inside this template, so a bad access in it goes
// unreported. To turn that off (say, when debugging with sanitizers), put this line above the template:
//   #define LEETCODE_NO_SANITIZE
// Without sanitizers (Codeforces, a plain -O2 build) it changes nothing. It needs GCC or Clang.
#ifdef __SSE2__
#include <immintrin.h>
#endif

// LEETCODE_NO_SANITIZE skips sanitizers in a function. It only changes anything where sanitizers run, like LeetCode: on
// Codeforces it compiles and does nothing.
// This template already uses it. To go further, put it on the one function with your hot loop:
//   LEETCODE_NO_SANITIZE long long maxSum(vector<int>& nums, int k) {
// A lambda needs its own: [&](int x) LEETCODE_NO_SANITIZE { ... }. It does not carry into anything that function calls.
// Inside a marked function use raw pointers and plain comparisons, not vector[] and min / max, or it can get slower.
// Bad memory accesses in a marked function go unreported.
#ifndef LEETCODE_NO_SANITIZE
#define LEETCODE_NO_SANITIZE __attribute__((no_sanitize("address"), no_sanitize("undefined")))
#endif
#define LEETCODE_NO_SANITIZE_INLINE LEETCODE_NO_SANITIZE __attribute__((always_inline)) inline

// A vector whose [] and size() always inline, even with sanitizers skipped (libstdc++ only; elsewhere a plain vector)
template <typename U>
struct HotVector : vector<U> {
    using vector<U>::vector;
#ifdef __GLIBCXX__
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::reference operator[](size_t i) { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::const_reference operator[](size_t i) const {
        return this->_M_impl._M_start[i];
    }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return size_t(this->_M_impl._M_finish - this->_M_impl._M_start); }
#endif
};

// WHAT YOU FILL IN. Fast mode covers these functions too (each one starts with LEETCODE_NO_SANITIZE): sanitizers are
// skipped in them, so a bad access in one goes unreported. The #define in the FAST MODE note above turns that off for
// them as well. Any helper they call needs LEETCODE_NO_SANITIZE too, and so does a constructor of your data or tag
// struct.

// a node's raw value, e.g. long long, char, pair, struct, ...
using NodeVal = char;

// what a stretch of nodes is summed up as
struct NodeData {
    // int cnt[26];  // how many of each letter
    // char first, last;  // the letters at the two ends
    // int len;
    // LEETCODE_NO_SANITIZE NodeData() {  // can make an empty constructor which runs every time one is made
    //     for (int c = 0; c < 26; c++) cnt[c] = 0;  // (the other fields are always set before they're read)
    // }
};

// the data of one node (node: its label)
LEETCODE_NO_SANITIZE NodeData nodeLeaf(const NodeVal& v, int node) {
    // NodeData res;
    // res.cnt[v - 'a'] = 1;
    // res.first = res.last = v;
    // res.len = 1;
    // return res;
}

// two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
// after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
// any two neighbouring stretches: in its tables, which keep every block read upward and read downward, and when it puts
// the blocks of a path together
LEETCODE_NO_SANITIZE NodeData nodeCombine(const NodeData& left, const NodeData& right) {
    // NodeData res;
    // for (int c = 0; c < 26; c++) res.cnt[c] = left.cnt[c] + right.cnt[c];
    // res.first = left.first, res.last = right.last;
    // res.len = left.len + right.len;
    // return res;
}

// ---- walks: nodeOk, the condition nodeFirstFailOnPath / nodeFirstFailUp test (the site's walks checkbox) ----
// What you pass to nodeFirstFailOnPath / nodeFirstFailUp as x (e.g. long long, pair, struct, ...).
using NodeOkArg = pair<char, int>;  // (the letter, k)

// The condition the walks test. data: the combined NodeData of the nodes a walk has passed so far (from where it
// started, in walking order), the same NodeData nodePathQuery returns. x: what you passed to the walk (a bound, a k, a
// budget, ...). As the path grows, nodeOk must hold for a while and then fail for good.
LEETCODE_NO_SANITIZE bool nodeOk(const NodeData& data, const NodeOkArg& x) {
    // return data.cnt[x.first - 'a'] < x.second;  // (fewer than k of the letter so far: the walks stop at the k-th)
}
// ---- end of walks ----

// an edge's raw weight, e.g. long long, char, pair, struct, ...
using EdgeVal = char;

// what a stretch of edges is summed up as
struct EdgeData {
    // int cnt[26];  // how many of each letter
    // char first, last;  // the letters at the two ends
    // int len;
    // LEETCODE_NO_SANITIZE EdgeData() {  // can make an empty constructor which runs every time one is made
    //     for (int c = 0; c < 26; c++) cnt[c] = 0;  // (the other fields are always set before they're read)
    // }
};

// the data of one edge (a and b: its two ends, a the one nearer the root)
LEETCODE_NO_SANITIZE EdgeData edgeLeaf(const EdgeVal& w, int a, int b) {
    // EdgeData res;
    // res.cnt[w - 'a'] = 1;
    // res.first = res.last = w;
    // res.len = 1;
    // return res;
}

// two stretches that sit next to each other, joined into one: left is the one read first, right the one read straight
// after it. Left and right are about reading order only, not about up or down in the tree. The template calls this on
// any two neighbouring stretches: in its tables, which keep every block read upward and read downward, and when it puts
// the blocks of a path together
LEETCODE_NO_SANITIZE EdgeData edgeCombine(const EdgeData& left, const EdgeData& right) {
    // EdgeData res;
    // for (int c = 0; c < 26; c++) res.cnt[c] = left.cnt[c] + right.cnt[c];
    // res.first = left.first, res.last = right.last;
    // res.len = left.len + right.len;
    // return res;
}

// ---- walks: edgeOk, the condition edgeFirstFailOnPath / edgeFirstFailUp test (the site's walks checkbox) ----
// What you pass to edgeFirstFailOnPath / edgeFirstFailUp as x (e.g. long long, pair, struct, ...).
using EdgeOkArg = pair<char, int>;  // (the letter, k)

// The condition the walks test. data: the combined EdgeData of the edges a walk has passed so far (from where it
// started, in walking order), the same EdgeData edgePathQuery returns. x: what you passed to the walk (a bound, a k, a
// budget, ...). As the path grows, edgeOk must hold for a while and then fail for good.
LEETCODE_NO_SANITIZE bool edgeOk(const EdgeData& data, const EdgeOkArg& x) {
    // return data.cnt[x.first - 'a'] < x.second;  // (fewer than k of the letter so far: the walks stop at the k-th)
}
// ---- end of walks ----

// Tree tree(edges, root, vals);
//
// edges: the tree's n - 1 edges with their weights, vector<vector<int>> (vector<vector<long long>> works too). Whether
//        nodes are 0..n-1 or 1..n is detected automatically from the edge list (smallest label is 0 -> 0..n-1,
//        otherwise 1..n; with no edges, from root)
//   {{a, b, w}, ...}     e.g. {{0, 1, 5}, {1, 2, 7}}
//        A weight is read from its edge's third number and kept as an EdgeVal.
// root: the root node (required), e.g. 0 or 1.
// vals: the node values, vector<NodeVal>, vals[node] is node's value
//   nodes 0..n-1: size n        e.g. n = 3: {10, 20, 30}         node 0 -> 10
//   nodes 1..n:   size n + 1    e.g. n = 3: {0, 10, 20, 30}      vals[0] is ignored, node 1 -> 10
//
//   Tree tree({{0, 1, 5}, {1, 2, 7}}, 0, {10, 20, 30});       // nodes 0..2, rooted at 0
//   Tree tree({{1, 2, 5}, {2, 3, 7}}, 1, {0, 10, 20, 30});    // nodes 1..3, rooted at 1
//
// The node... ops act on the node values and the edge... ops on the edge weights: the two never affect each other. For
// nodes, a path a..b includes both a and b. An edge is named by its two ends in either order: (a, b) and (b, a) are the
// same edge. For edges, a path a..b covers the edges between a and b, and a subtree covers the edges below node. A
// query with no edges to join (the path from a node to itself, the edges below a leaf) throws out_of_range: there is no
// identity value to return. Nodes go in and come out with your labels, -1 means "none", and a label that is not in the
// tree throws out_of_range. Nothing recurses, so a 10^6-node chain is fine.
//
// How it works: lift tables. jump[k][node] is node's 2^k-th ancestor, and node / edgeUp[k][node] the data of the 2^k
// nodes (or edges) from node upward, read upward, and node / edgeDown[k][node] the same read downward. A path a..b is
// its lca (from a heavy-light layout, which also answers the shape ops) and O(log n) blocks on each side of it. The
// walks take the biggest blocks that still pass, biggest first, then split the one block where node / edgeOk fails in
// half, top half first, until one node or edge is left: O(log n) calls to node / edgeOk and node / edgeCombine, against
// O(log^2 n) in the heavy-light templates. The price: nothing can change after the build (no assign, no update), and
// the tables hold n log n data. Nothing needs an identity value: a path's blocks are joined starting from the first
// one.
struct Tree {
    int n, lo, hi, root;  // nodes are lo..hi
    // by node label: parent (-1 for the root), depth, subtree size, top of its chain, position
    HotVector<int> par, dep, sz, head, pos;
    HotVector<int> order;  // order[pos[v]] = v
    // depthPos[depthStart[d] .. depthStart[d + 1]) = the positions of the nodes at depth d, increasing
    HotVector<int> depthStart, depthPos;
    vector<vector<int>> jump;  // jump[k][node]: node's 2^k-th ancestor (-1 past the root)
    // nodeUp[k][node]: the data of the 2^k nodes from node upward, read upward; nodeDown[k][node]: the same read
    // downward
    vector<vector<NodeData>> nodeUp, nodeDown;
    // edgeUp[k][node]: the data of the 2^k edges from node upward (the edge above it first), read upward;
    // edgeDown[k][node]: the same read downward
    vector<vector<EdgeData>> edgeUp, edgeDown;

    // O(n log n) -- builds the layout and the lift tables; throws invalid_argument when the edges are not one tree on
    // nodes 0..n-1 or 1..n, or vals has the wrong length or an edge has no weight
    template <typename E = int>
    Tree(const vector<vector<E>>& edges, int root, const vector<NodeVal>& vals) : root(root) {
        n = (int)edges.size() + 1;
        long long least = root;
        if (!edges.empty()) {
            least = LLONG_MAX;
            for (const auto& e : edges) {
                if (e.size() != 2 && e.size() != 3)
                    throw invalid_argument("Tree: every edge needs 2 or 3 numbers, {a, b} or {a, b, w}");
                least = min({least, (long long)e[0], (long long)e[1]});
            }
        }
        if (least != 0 && least != 1)
            throw invalid_argument("Tree: nodes must be labeled 0..n-1 or 1..n, but the smallest label is " +
                                   to_string(least));
        lo = (int)least, hi = lo + n - 1;
        string nodes = to_string(lo) + ".." + to_string(hi);
        if (root < lo || root > hi)
            throw invalid_argument("Tree: root must be one of the nodes " + nodes + ", got " + to_string(root));
        int size = hi + 1;

        // the neighbors of v are adj[start[v] .. start[v + 1])
        vector<int> start(size + 1, 0), adj(2 * (n - 1));
        for (const auto& e : edges) {
            if ((long long)e[0] > hi || (long long)e[1] > hi)
                throw invalid_argument("Tree: " + to_string(n - 1) + " edges means the nodes are " + nodes +
                                       ", got the edge (" + to_string(e[0]) + ", " + to_string(e[1]) + ")");
            start[e[0] + 1]++, start[e[1] + 1]++;
        }
        for (int v = 0; v < size; v++) start[v + 1] += start[v];
        vector<int> at(start.begin(), start.end() - 1);
        for (const auto& e : edges) {
            int a = (int)e[0], b = (int)e[1];
            adj[at[a]++] = b, adj[at[b]++] = a;
        }

        // parents and depths, top down (par is -2 until a node is reached)
        par.assign(size, -2), dep.assign(size, 0);
        vector<int> bfs(n);
        int reached = 0;
        par[root] = -1, bfs[reached++] = root;
        for (int i = 0; i < reached; i++) {
            int v = bfs[i];
            for (int k = start[v]; k < start[v + 1]; k++) {
                int u = adj[k];
                if (par[u] == -2) par[u] = v, dep[u] = dep[v] + 1, bfs[reached++] = u;
            }
        }
        if (reached != n)
            throw invalid_argument("Tree: the edges do not form one tree (some node cannot be reached from root)");

        // subtree sizes bottom up, then each node's heavy child (the one with the biggest subtree)
        sz.assign(size, 1);
        for (int i = n - 1; i > 0; i--) sz[par[bfs[i]]] += sz[bfs[i]];
        vector<int> heavy(size, -1);
        for (int i = 1; i < n; i++) {
            int v = bfs[i], p = par[v];
            if (heavy[p] == -1 || sz[v] > sz[heavy[p]]) heavy[p] = v;
        }

        // positions: a preorder that always steps into the heavy child first, so a heavy chain is one stretch
        head.assign(size, 0), pos.assign(size, 0), order.assign(n, 0);
        vector<int> todo = {root};
        todo.reserve(n);
        head[root] = root;
        int t = 0;
        while (!todo.empty()) {
            int v = todo.back();
            todo.pop_back();
            pos[v] = t, order[t++] = v;
            int h = heavy[v], p = par[v];
            for (int k = start[v]; k < start[v + 1]; k++) {
                int u = adj[k];
                if (u != p && u != h) head[u] = u, todo.push_back(u);
            }
            if (h != -1) head[h] = head[v], todo.push_back(h);  // pushed last, so it is popped next
        }

        int maxDep = dep[bfs[n - 1]];
        depthStart.assign(maxDep + 2, 0), depthPos.assign(n, 0);
        for (int i = 0; i < n; i++) depthStart[dep[bfs[i]] + 1]++;
        for (int d = 0; d <= maxDep; d++) depthStart[d + 1] += depthStart[d];
        vector<int> slot(depthStart.begin(), depthStart.end() - 1);
        for (int i = 0; i < n; i++) depthPos[slot[dep[order[i]]]++] = i;

        int LOG = 1;  // (levels 0 .. LOG - 1: enough for the deepest node's path to the root)
        while ((1 << LOG) <= maxDep + 1) LOG++;
        jump.assign(LOG, vector<int>(hi + 1, -1));
        for (int v = lo; v <= hi; v++) jump[0][v] = par[v];
        for (int k = 1; k < LOG; k++)
            for (int v = lo; v <= hi; v++) jump[k][v] = jump[k - 1][v] < 0 ? -1 : jump[k - 1][jump[k - 1][v]];
        if ((int)vals.size() != hi + 1)
            throw invalid_argument("Tree: vals[node] is node's value, so nodes " + nodes + " need vals.size() = " +
                                   to_string(hi + 1) + ", got " + to_string(vals.size()));
        nodeUp.assign(LOG, vector<NodeData>(hi + 1));
        for (int v = lo; v <= hi; v++)
            nodeUp[0][v] = nodeLeaf(vals[v], v);
        nodeDown = nodeUp;
        for (int k = 1; k < LOG; k++)
            for (int v = lo; v <= hi; v++)
                if (dep[v] + 1 >= (1 << k)) {
                    int j = jump[k - 1][v];
                    nodeUp[k][v] = nodeCombine(nodeUp[k - 1][v], nodeUp[k - 1][j]);
                    nodeDown[k][v] = nodeCombine(nodeDown[k - 1][j], nodeDown[k - 1][v]);
                }
        for (const auto& e : edges)
            if (e.size() != 3) throw invalid_argument("Tree: every edge needs its weight here, {a, b, w}");
        vector<EdgeVal> above(hi + 1);  // above[v]: the weight of the edge above v (the root has none)
        for (const auto& e : edges) {
            int a = (int)e[0], b = (int)e[1];
            above[par[a] == b ? a : b] = (EdgeVal)e[2];
        }
        edgeUp.assign(LOG, vector<EdgeData>(hi + 1));
        for (int v = lo; v <= hi; v++)
            if (v != root) edgeUp[0][v] = edgeLeaf(above[v], par[v], v);
        edgeDown = edgeUp;
        for (int k = 1; k < LOG; k++)
            for (int v = lo; v <= hi; v++)
                if (dep[v] >= (1 << k)) {
                    int j = jump[k - 1][v];
                    edgeUp[k][v] = edgeCombine(edgeUp[k - 1][v], edgeUp[k - 1][j]);
                    edgeDown[k][v] = edgeCombine(edgeDown[k - 1][j], edgeDown[k - 1][v]);
                }
    }

    // O(1) -- the data of node alone
    LEETCODE_NO_SANITIZE NodeData nodeGet(int node) {
        if (node < lo || node > hi) bad("nodeGet");
        return nodeUp[0][node];
    }

    // O(log n) -- the data of the nodes on the path a..b, read a -> b
    LEETCODE_NO_SANITIZE NodeData nodePathQuery(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathQuery");
        int l = lca(a, b);
        NodeData res = NodeData();  // (set before it is read: any says when)
        bool any = false;
        for (int v = a, cnt = dep[a] - dep[l] + 1, k = 0; cnt; cnt >>= 1, k++)  // a up to the lca: blocks read upward
            if (cnt & 1) res = any ? nodeCombine(res, nodeUp[k][v]) : nodeUp[k][v], any = true, v = jump[k][v];
        // the rest down to b: blocks found from b up (block i: 2^ks[i] of them, vs[i] the bottom one), joined top
        // first, each read downward
        int ks[32], vs[32], m = 0;
        for (int v = b, cnt = dep[b] - dep[l], k = 0; cnt; cnt >>= 1, k++)
            if (cnt & 1) ks[m] = k, vs[m++] = v, v = jump[k][v];
        while (m--) res = any ? nodeCombine(res, nodeDown[ks[m]][vs[m]]) : nodeDown[ks[m]][vs[m]], any = true;
        return res;
    }

    // ---- walks: nodeFirstFailOnPath / nodeFirstFailUp (the site's walks checkbox) ----
    // Joins block onto acc (everything passed so far; any: there is some) when the result still passes nodeOk
    LEETCODE_NO_SANITIZE bool nodeAbsorb(const NodeData& block, NodeData& acc, bool& any, const NodeOkArg& x) {
        NodeData cand = any ? nodeCombine(acc, block) : block;
        if (!nodeOk(cand, x)) return false;
        acc = cand, any = true;
        return true;
    }

    // O(log n) -- returns v, the first failing node walking from a to b (a itself first): the first v where
    // nodeOk(nodePathQuery(a, v), x) is false (nodeOk: the condition you fill in at the top). -1 when no node fails
    LEETCODE_NO_SANITIZE int nodeFirstFailOnPath(int a, int b, const NodeOkArg& x) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodeFirstFailOnPath");
        int l = lca(a, b), v = a, cnt = dep[a] - dep[l] + 1;
        NodeData acc = NodeData();  // everything passed so far, joined in walking order (any: there is some)
        bool any = false;
        for (int k = (int)jump.size() - 1; k >= 0; k--) {  // a up to the lca: the biggest blocks that still pass
            if ((1 << k) <= cnt && nodeAbsorb(nodeUp[k][v], acc, any, x)) v = jump[k][v], cnt -= 1 << k;
        }
        if (cnt) return v;  // stopped before the lca (v: where it fails)
        // the rest down to b, as blocks (2^ks[i] nodes, vs[i] the bottom one): found from b up, walked top first
        int ks[32], vs[32], m = 0;
        for (int u = b, c = dep[b] - dep[l], k = 0; c; c >>= 1, k++)
            if (c & 1) ks[m] = k, vs[m++] = u, u = jump[k][u];
        while (m--) {
            int k = ks[m];
            v = vs[m];
            if (nodeAbsorb(nodeDown[k][v], acc, any, x)) continue;  // the whole block passes
            while (k--) {  // it fails inside this block: its top half first
                int top = jump[k][v];  // (the bottom one of the top half)
                if (!nodeAbsorb(nodeDown[k][top], acc, any, x)) v = top;  // (the top half passes: the failure is below)
            }
            return v;
        }
        return -1;
    }

    // O(log n) -- returns v, the first failing node going up from node (node itself first; the same as
    // nodeFirstFailOnPath(node, root, x)). -1 when no node up to the root fails. The highest node you can reach is the
    // one just below v (none when v is node itself), or the root when -1
    LEETCODE_NO_SANITIZE int nodeFirstFailUp(int node, const NodeOkArg& x) {
        if (node < lo || node > hi) bad("nodeFirstFailUp");
        return nodeFirstFailOnPath(node, root, x);
    }
    // ---- end of walks ----

    // the lower end of the edge a - b, the node its weight is kept under (a and b in either order)
    LEETCODE_NO_SANITIZE int edgeAt(const char* name, int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad(name);
        if (par[a] == b) return a;
        if (par[b] == a) return b;
        throw out_of_range(string(name) + ": needs an edge between a and b");
    }

    // O(1) -- the data of the edge a - b alone; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE EdgeData edgeGet(int a, int b) { return edgeUp[0][edgeAt("edgeGet", a, b)]; }

    // O(log n) -- the data of the edges on the path a..b, read a -> b; throws out_of_range when a == b (no edges)
    LEETCODE_NO_SANITIZE EdgeData edgePathQuery(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathQuery");
        int l = lca(a, b);
        EdgeData res = EdgeData();  // (set before it is read: any says when)
        bool any = false;
        for (int v = a, cnt = dep[a] - dep[l], k = 0; cnt; cnt >>= 1, k++)  // a up to the lca: blocks read upward
            if (cnt & 1) res = any ? edgeCombine(res, edgeUp[k][v]) : edgeUp[k][v], any = true, v = jump[k][v];
        // the rest down to b: blocks found from b up (block i: 2^ks[i] of them, vs[i] the bottom one), joined top
        // first, each read downward
        int ks[32], vs[32], m = 0;
        for (int v = b, cnt = dep[b] - dep[l], k = 0; cnt; cnt >>= 1, k++)
            if (cnt & 1) ks[m] = k, vs[m++] = v, v = jump[k][v];
        while (m--) res = any ? edgeCombine(res, edgeDown[ks[m]][vs[m]]) : edgeDown[ks[m]][vs[m]], any = true;
        if (!any)
            throw out_of_range("edgePathQuery: needs a != b (a path from a node to itself has no edges)");
        return res;
    }

    // ---- walks: edgeFirstFailOnPath / edgeFirstFailUp (the site's walks checkbox) ----
    // Joins block onto acc (everything passed so far; any: there is some) when the result still passes edgeOk
    LEETCODE_NO_SANITIZE bool edgeAbsorb(const EdgeData& block, EdgeData& acc, bool& any, const EdgeOkArg& x) {
        EdgeData cand = any ? edgeCombine(acc, block) : block;
        if (!edgeOk(cand, x)) return false;
        acc = cand, any = true;
        return true;
    }

    // O(log n) -- returns (node1, node2), the first failing edge as its two end nodes: node1 is the end nearer a, node2
    // the end nearer b. Walking from a to b, edges are joined on one at a time; the first edge that makes edgeOk(the
    // edges joined so far, x) false is the answer (edgeOk: the condition you fill in at the top). (-1, -1) when no edge
    // fails (and when a == b: no edges)
    LEETCODE_NO_SANITIZE pair<int, int> edgeFirstFailOnPath(int a, int b, const EdgeOkArg& x) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgeFirstFailOnPath");
        int l = lca(a, b), v = a, cnt = dep[a] - dep[l];
        EdgeData acc = EdgeData();  // everything passed so far, joined in walking order (any: there is some)
        bool any = false;
        for (int k = (int)jump.size() - 1; k >= 0; k--) {  // a up to the lca: the biggest blocks that still pass
            if ((1 << k) <= cnt && edgeAbsorb(edgeUp[k][v], acc, any, x)) v = jump[k][v], cnt -= 1 << k;
        }
        if (cnt) return {v, par[v]};  // stopped before the lca (v: the lower end of the edge where it fails)
        // the rest down to b, as blocks (2^ks[i] edges, vs[i] the bottom one): found from b up, walked top first
        int ks[32], vs[32], m = 0;
        for (int u = b, c = dep[b] - dep[l], k = 0; c; c >>= 1, k++)
            if (c & 1) ks[m] = k, vs[m++] = u, u = jump[k][u];
        while (m--) {
            int k = ks[m];
            v = vs[m];
            if (edgeAbsorb(edgeDown[k][v], acc, any, x)) continue;  // the whole block passes
            while (k--) {  // it fails inside this block: its top half first
                int top = jump[k][v];  // (the bottom one of the top half)
                if (!edgeAbsorb(edgeDown[k][top], acc, any, x)) v = top;  // (the top half passes: the failure is below)
            }
            return {par[v], v};
        }
        return {-1, -1};
    }

    // O(log n) -- returns (node1, node2), the first failing edge going up from node: node1 is its lower end, node2 its
    // upper end (node1's parent). The same as edgeFirstFailOnPath(node, root, x). (-1, -1) when no edge up to the root
    // fails. The highest node you can reach is node1 (node itself when the edge above node fails), or the root when
    // (-1, -1)
    LEETCODE_NO_SANITIZE pair<int, int> edgeFirstFailUp(int node, const EdgeOkArg& x) {
        if (node < lo || node > hi) bad("edgeFirstFailUp");
        return edgeFirstFailOnPath(node, root, x);
    }
    // ---- end of walks ----

    [[noreturn]] void bad(const char* name) const {
        throw out_of_range(string(name) + ": needs " + to_string(lo) + " <= node <= " + to_string(hi));
    }

    LEETCODE_NO_SANITIZE int lcaOf(int a, int b) const {
        while (head[a] != head[b]) {
            if (dep[head[a]] > dep[head[b]]) a = par[head[a]];
            else b = par[head[b]];
        }
        return dep[a] < dep[b] ? a : b;
    }

    // the node k steps above node (k <= its depth): a whole chain at a time
    LEETCODE_NO_SANITIZE int kthOf(int node, int k) const {
        while (true) {
            int h = head[node], d = pos[node] - pos[h];
            if (k <= d) return order[pos[node] - k];
            k -= d + 1;
            node = par[h];
        }
    }

    LEETCODE_NO_SANITIZE int distOf(int a, int b) const { return dep[a] + dep[b] - 2 * dep[lcaOf(a, b)]; }

    // of the three pairwise lcas two are equal and the third, the deeper one, is the median
    LEETCODE_NO_SANITIZE int medianOf(int a, int b, int c) const {
        int x = lcaOf(a, b), y = lcaOf(a, c), z = lcaOf(b, c);
        if (dep[y] > dep[x]) x = y;
        return dep[z] > dep[x] ? z : x;
    }

    LEETCODE_NO_SANITIZE bool above(int a, int b) const { return pos[a] <= pos[b] && pos[b] < pos[a] + sz[a]; }

    LEETCODE_NO_SANITIZE bool onPath(int a, int b, int node) const {
        return above(lcaOf(a, b), node) && (above(node, a) || above(node, b));
    }

    // the neighbor of a on the way to b (a != b): the child holding b when b is below a, else a's parent
    LEETCODE_NO_SANITIZE int nextOf(int a, int b) const {
        return above(a, b) ? kthOf(b, dep[b] - dep[a] - 1) : par[a];
    }

    LEETCODE_NO_SANITIZE int lowerPos(int s, int e, int x) const {  // first index in [s, e) with depthPos >= x
        while (s < e) {
            int m = (s + e) >> 1;
            if (depthPos[m] < x) s = m + 1;
            else e = m;
        }
        return s;
    }

    // O(log n) -- lowest common ancestor of a and b
    LEETCODE_NO_SANITIZE int lca(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("lca");
        return lcaOf(a, b);
    }

    // O(log n) -- number of edges on the path a..b
    LEETCODE_NO_SANITIZE int unweightedDist(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("unweightedDist");
        return distOf(a, b);
    }

    // O(1) -- edges from the root to node (the root is depth 0)
    LEETCODE_NO_SANITIZE int depth(int node) const {
        if (node < lo || node > hi) bad("depth");
        return dep[node];
    }

    // O(1) -- node's parent (-1 for the root)
    LEETCODE_NO_SANITIZE int parent(int node) const {
        if (node < lo || node > hi) bad("parent");
        return par[node];
    }

    // O(log n) -- the node k steps above node (k = 0 is node itself; -1 if that is past the root); needs k >= 0
    LEETCODE_NO_SANITIZE int kthAncestor(int node, int k) const {
        if (node < lo || node > hi) bad("kthAncestor");
        if (k < 0) throw out_of_range("kthAncestor: needs k >= 0");
        return k <= dep[node] ? kthOf(node, k) : -1;
    }

    // O(1) -- is a an ancestor of b? (true when a == b)
    LEETCODE_NO_SANITIZE bool isAncestor(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("isAncestor");
        return above(a, b);
    }

    // O(1) -- number of nodes in node's subtree (node included)
    LEETCODE_NO_SANITIZE int subtreeSize(int node) const {
        if (node < lo || node > hi) bad("subtreeSize");
        return sz[node];
    }

    // O(log n) -- number of nodes in node's subtree at depth d (the root is depth 0); 0 when there are none
    LEETCODE_NO_SANITIZE int countAtDepthInSubtree(int node, int d) const {
        if (node < lo || node > hi) bad("countAtDepthInSubtree");
        if (d < 0 || d + 1 >= (int)depthStart.size()) return 0;
        int s = depthStart[d], e = depthStart[d + 1], l = pos[node];
        return lowerPos(s, e, l + sz[node]) - lowerPos(s, e, l);
    }

    // O(log n) -- lca of a and b if the tree were rooted at r instead
    LEETCODE_NO_SANITIZE int lcaRootedAt(int r, int a, int b) const {
        if (r < lo || r > hi || a < lo || a > hi || b < lo || b > hi) bad("lcaRootedAt");
        return medianOf(a, b, r);
    }

    // O(log n) -- node's parent if the tree were rooted at r (-1 when node == r)
    LEETCODE_NO_SANITIZE int parentRootedAt(int r, int node) const {
        if (r < lo || r > hi || node < lo || node > hi) bad("parentRootedAt");
        return node == r ? -1 : nextOf(node, r);
    }

    // O(log n) -- size of node's subtree if the tree were rooted at r
    LEETCODE_NO_SANITIZE int subtreeSizeRootedAt(int r, int node) const {
        if (r < lo || r > hi || node < lo || node > hi) bad("subtreeSizeRootedAt");
        if (node == r) return n;
        // r hangs below node: everything but the child holding r
        if (above(node, r)) return n - sz[kthOf(r, dep[r] - dep[node] - 1)];
        return sz[node];
    }

    // O(log n) -- the kth node walking a -> b (k = 0 is a, k = unweightedDist(a, b) is b; -1 if k is past b); needs
    // k >= 0
    LEETCODE_NO_SANITIZE int kthNodeOnPath(int a, int b, int k) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("kthNodeOnPath");
        if (k < 0) throw out_of_range("kthNodeOnPath: needs k >= 0");
        int c = lcaOf(a, b), up = dep[a] - dep[c], total = up + dep[b] - dep[c];
        if (k > total) return -1;
        return k <= up ? kthOf(a, k) : kthOf(b, total - k);
    }

    // O(log n) -- the neighbor of a one step toward b (-1 if a == b)
    LEETCODE_NO_SANITIZE int nextNodeOnPath(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("nextNodeOnPath");
        return a == b ? -1 : nextOf(a, b);
    }

    // O(log n) -- does the path a..b pass through node? (a and b count)
    LEETCODE_NO_SANITIZE bool isOnPath(int a, int b, int node) const {
        if (a < lo || a > hi || b < lo || b > hi || node < lo || node > hi) bad("isOnPath");
        return onPath(a, b, node);
    }

    // O(log n) -- fewest edges from node to any node on the path a..b (0 if node is on it)
    LEETCODE_NO_SANITIZE int unweightedDistToPath(int a, int b, int node) const {
        if (a < lo || a > hi || b < lo || b > hi || node < lo || node > hi) bad("unweightedDistToPath");
        return distOf(node, medianOf(a, b, node));
    }

    // O(log n) -- fewest edges between any node on path a..b and any node on path c..d (0 if they share a node)
    LEETCODE_NO_SANITIZE int unweightedDistBetweenPaths(int a, int b, int c, int d) const {
        if (a < lo || a > hi || b < lo || b > hi || c < lo || c > hi || d < lo || d > hi)
            bad("unweightedDistBetweenPaths");
        int p = medianOf(a, b, c);  // where c's side meets the path a..b
        if (p != medianOf(a, b, d)) return 0;  // c and d meet it at different nodes, so c..d runs along it
        return distOf(p, medianOf(c, d, p));
    }

    // O(log n) -- the one node that lies on all three paths between a, b and c
    LEETCODE_NO_SANITIZE int median(int a, int b, int c) const {
        if (a < lo || a > hi || b < lo || b > hi || c < lo || c > hi) bad("median");
        return medianOf(a, b, c);
    }

    // O(log n) -- the shared part of paths a..b and c..d as its two end nodes {p, q}, p first walking a -> b; p == q
    // if they share one node; {-1, -1} if they share none
    LEETCODE_NO_SANITIZE pair<int, int> pathIntersection(int a, int b, int c, int d) const {
        if (a < lo || a > hi || b < lo || b > hi || c < lo || c > hi || d < lo || d > hi) bad("pathIntersection");
        int p = medianOf(a, b, c), q = medianOf(a, b, d);  // where c's side and d's side meet the path a..b
        if (p == q) return onPath(c, d, p) ? pair<int, int>{p, p} : pair<int, int>{-1, -1};
        return distOf(a, p) < distOf(a, q) ? pair<int, int>{p, q} : pair<int, int>{q, p};
    }

    // O(K + log n) -- every node on the path a..b, in order from a (K = how many)
    LEETCODE_NO_SANITIZE vector<int> pathNodes(int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad("pathNodes");
        int c = lcaOf(a, b), up = dep[a] - dep[c], len = up + dep[b] - dep[c] + 1;
        vector<int> out(len);
        int* p = out.data();
        for (int i = 0; a != c; a = par[a]) p[i++] = a;
        p[up] = c;
        for (int i = len - 1; b != c; b = par[b]) p[i--] = b;
        return out;
    }
};
