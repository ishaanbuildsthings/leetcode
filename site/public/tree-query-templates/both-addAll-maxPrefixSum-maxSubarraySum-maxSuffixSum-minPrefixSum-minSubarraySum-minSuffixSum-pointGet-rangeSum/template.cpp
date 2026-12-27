// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointGet-rangeSum/template.cpp
// The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointGet-rangeSum/template.cpp
// @operations: countAtDepthInSubtree depth edgeGet edgeGetAll edgePathMaxPrefixSum edgePathMaxSubarraySum edgePathMaxSuffixSum edgePathMinPrefixSum edgePathMinSubarraySum edgePathMinSuffixSum edgePathSum edgeSubtreeSum isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeGet nodeGetAll nodePathMaxPrefixSum nodePathMaxSubarraySum nodePathMaxSuffixSum nodePathMinPrefixSum nodePathMinSubarraySum nodePathMinSuffixSum nodePathSum nodeSubtreeSum parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
// @data-structure-type: hull-tree
// @complexities:
//   countAtDepthInSubtree: log(N)
//   depth: 1
//   edgeGet: 1
//   edgeGetAll: N
//   edgePathMaxPrefixSum: log^3(N)
//   edgePathMaxSubarraySum: log^3(N)
//   edgePathMaxSuffixSum: log^3(N)
//   edgePathMinPrefixSum: log^3(N)
//   edgePathMinSubarraySum: log^3(N)
//   edgePathMinSuffixSum: log^3(N)
//   edgePathSum: log(N)
//   edgeSubtreeSum: 1
//   isAncestor: 1
//   isOnPath: log(N)
//   kthAncestor: log(N)
//   kthNodeOnPath: log(N)
//   lca: log(N)
//   lcaRootedAt: log(N)
//   median: log(N)
//   nextNodeOnPath: log(N)
//   nodeGet: 1
//   nodeGetAll: N
//   nodePathMaxPrefixSum: log^3(N)
//   nodePathMaxSubarraySum: log^3(N)
//   nodePathMaxSuffixSum: log^3(N)
//   nodePathMinPrefixSum: log^3(N)
//   nodePathMinSubarraySum: log^3(N)
//   nodePathMinSuffixSum: log^3(N)
//   nodePathSum: log(N)
//   nodeSubtreeSum: 1
//   parent: 1
//   parentRootedAt: log(N)
//   pathIntersection: log(N)
//   pathNodes: K+log(N)
//   subtreeSize: 1
//   subtreeSizeRootedAt: log(N)
//   unweightedDist: log(N)
//   unweightedDistBetweenPaths: log(N)
//   unweightedDistToPath: log(N)
//   build: N*log(N)
// @memory:
//   layout: pow2-iterative
//   node: Q[2*N] maxPreJ[2*N*log(N)] maxSufJ[2*N*log(N)] maxBestK[2*N*log(N)] maxBestV[2*N*log(N)] maxSizes[12*N] minPreJ[2*N*log(N)] minSufJ[2*N*log(N)] minBestK[2*N*log(N)] minBestV[2*N*log(N)] minSizes[12*N]
//   tags: none
//   other: par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
//   note: Q: prefix sums as built; per side and level, every node's prefix / suffix hull points (as indices into Q) and subarray hull points (length, sum), plus per node the three hull sizes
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

// Best subarray / prefix / suffix sum of any range with addAll (any sign): O(1) adds, O(log^2 N) queries.
// Why: if every element gained t, a sum of length k gained t * k, so a node's best subarray sum is the max over k of
// best[k] + t * k: the upper hull of the points (k, best[k]) answers that by binary search for any t. Every seg tree
// node keeps that hull, built from its children: its best of each length is in the left child, in the right child, or a
// suffix of the left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the children's
// suffix and prefix hulls. A prefix of a node ending at j is Q[j] - Q[start] (Q: prefix sums of the array you built
// with), so its prefix hull is the hull of the points (j, Q[j]); the suffix hull uses (j, -Q[j]). A query splits l..r
// into O(log N) nodes and asks each one's hulls. Node x at level s keeps its hulls in level s's arrays, from index (its
// first index). The min side keeps every sum negated, so it takes maxes too. T: int, long long, ...; sums are kept in S
// (long long for small T); hull tests use __int128.
template <typename T>
struct SubarraySumHullTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    using Pt = pair<int, S>;  // a hull point: (length, best sum of that length on one side)
    struct Side {
        int sg;  // 1: max sums; -1: min sums, kept negated
        // per level: prefix / suffix hull points (as j) and subarray lengths ...
        vector<vector<int>> preJ, sufJ, bestK;
        vector<vector<S>> bestV;  // ... and subarray sums
        vector<int> preC, sufC, bestC;  // per node: how many points each hull has
        Side(int sg_, int levels, int n, int nodes)
            : sg(sg_), preJ(levels, vector<int>(n)), sufJ(levels, vector<int>(n)), bestK(levels, vector<int>(n)),
              bestV(levels, vector<S>(n)), preC(nodes), sufC(nodes), bestC(nodes) {}
    };
    int n, size = 1, lg = 0;
    vector<S> Q;  // Q[j] = a[0] + ... + a[j - 1] as built
    S t = 0;  // the total of every addAll so far
    vector<Side> sides;  // max side first, min side last

    // O(N log N)
    explicit SubarraySumHullTree(const vector<T>& a) : n((int)a.size()), Q(a.size() + 1, 0) {
        while (size < n) size *= 2, lg++;
        for (int i = 0; i < n; i++) Q[i + 1] = Q[i] + a[i];
        int L = lg + 1, SZ = 2 * size;
        auto Side_ = [&](int sg) { return Side(sg, L, n, SZ); };
        for (int sg : {1, -1}) sides.push_back(Side_(sg));  // the max side, then the min side (kept negated)
        for (Side& sd : sides) build(sd);
    }

    // the upper hull of the points (j, w * Q[j]) for lo <= j <= hi, as a list of j
    vector<int> hullJ(int lo, int hi, int w) const {
        vector<int> h;
        for (int j = lo; j <= hi; j++) {
            while (h.size() >= 2) {
                int a = h[h.size() - 2], b = h.back();
                __int128 cr = (__int128)(b - a) * (w * (Q[j] - Q[a])) - (__int128)(w * (Q[b] - Q[a])) * (j - a);
                if (cr >= 0) h.pop_back();
                else break;
            }
            h.push_back(j);
        }
        return h;
    }

    // the upper hull of points sorted by length (for equal lengths, the last one counts)
    static vector<Pt> hullOf(const vector<Pt>& pts) {
        vector<Pt> h;
        for (const Pt& q : pts) {
            if (!h.empty() && h.back().first == q.first) h.pop_back();
            while (h.size() >= 2) {
                const Pt &a = h[h.size() - 2], &b = h.back();
                __int128 cr = (__int128)(b.first - a.first) * (q.second - a.second) - (__int128)(b.second - a.second)
                    * (q.first - a.first);
                if (cr >= 0) h.pop_back();
                else break;
            }
            h.push_back(q);
        }
        return h;
    }

    // the Minkowski sum of two upper hulls: take the steeper next edge of the two each step
    static vector<Pt> mink(const vector<Pt>& P, const vector<Pt>& R) {
        size_t i = 0, j = 0;
        vector<Pt> out{{P[0].first + R[0].first, P[0].second + R[0].second}};
        while (i + 1 < P.size() || j + 1 < R.size()) {
            if (j + 1 == R.size()
                || (i + 1 < P.size() && (__int128)(P[i + 1].second - P[i].second) * (R[j + 1].first - R[j].first) >=
                                                             (__int128)(R[j + 1].second - R[j].second)
                                                                 * (P[i + 1].first - P[i].first)))
                i++;
            else j++;
            out.push_back({P[i].first + R[j].first, P[i].second + R[j].second});
        }
        return out;
    }

    void build(Side& sd) {
        int sg = sd.sg;
        for (int s = 0; s <= lg; s++) {
            for (int x = size >> s; x < (2 * size) >> s; x++) {
                int st = (x << s) - size;
                if (st >= n) continue;
                int en = min(st + (1 << s), n) - 1;
                vector<int> p = hullJ(st + 1, en + 1, sg), q = hullJ(st, en, -sg);  // prefixes st..j-1, suffixes j..en
                copy(p.begin(), p.end(), sd.preJ[s].begin() + st), sd.preC[x] = (int)p.size();
                copy(q.begin(), q.end(), sd.sufJ[s].begin() + st), sd.sufC[x] = (int)q.size();
                vector<Pt> best;
                if (s == 0) best = {{1, sg * (Q[st + 1] - Q[st])}};
                else {
                    int m = st + (1 << (s - 1));
                    auto pts = [&](int y, int from) {  // child y's subarray hull (it starts at from, one level down)
                        vector<Pt> v;
                        for (int i = 0; i < sd.bestC[y];
                            i++) v.push_back({sd.bestK[s - 1][from + i], sd.bestV[s - 1][from + i]});
                        return v;
                    };
                    if (m >= n) best = pts(2 * x, st);  // nothing on the right: the left child's hull
                    else {  // the left child's, the right child's, and (a suffix of the left) + (a prefix of the right)
                        vector<Pt> sufs, pres, left = pts(2 * x, st), right = pts(2 * x + 1, m), all;
                        for (int i = sd.sufC[2 * x] - 1; i >= 0; i--) {  // by length, shortest first
                            int j = sd.sufJ[s - 1][st + i];
                            sufs.push_back({m - j, sg * (Q[m] - Q[j])});
                        }
                        for (int i = 0; i < sd.preC[2 * x + 1]; i++) {
                            int j = sd.preJ[s - 1][m + i];
                            pres.push_back({j - m, sg * (Q[j] - Q[m])});
                        }
                        vector<Pt> mk = mink(sufs, pres);
                        merge(left.begin(), left.end(), right.begin(), right.end(), back_inserter(all));
                        size_t mid = all.size();
                        all.insert(all.end(), mk.begin(), mk.end());
                        inplace_merge(all.begin(), all.begin() + mid, all.end());
                        best = hullOf(all);
                    }
                }
                for (size_t i = 0; i < best.size(); i++) sd.bestK[s][st + i] = best[i].first,
                    sd.bestV[s][st + i] = best[i].second;
                sd.bestC[x] = (int)best.size();
            }
        }
    }

    // max of w * Q[j] + u * j over the hull points J[lo..hi]
    S peakJ(const vector<int>& J, int lo, int hi, int w, S u) const {
        while (lo < hi) {  // along the hull the value gets better, then stops: find where
            int m = (lo + hi) / 2, i = J[m], j = J[m + 1];
            if (w * (Q[j] - Q[i]) + u * (j - i) > 0) lo = m + 1;
            else hi = m;
        }
        return w * Q[J[lo]] + u * J[lo];
    }

    struct Agg {
        S sum, pre, suf, best;  // total, best prefix, best suffix, best subarray (on one side, times sg)
    };

    // node x's aggregate on side sd, now
    Agg node(const Side& sd, int x, int s) const {
        int sg = sd.sg, st = (x << s) - size, en = st + (1 << s) - 1;
        S u = sg * t;
        S pre = peakJ(sd.preJ[s], st, st + sd.preC[x] - 1, sg, u) - sg * Q[st] - u * st;
        S suf = sg * Q[en + 1] + u * (en + 1) + peakJ(sd.sufJ[s], st, st + sd.sufC[x] - 1, -sg, -u);
        const vector<int>& K = sd.bestK[s];
        const vector<S>& V = sd.bestV[s];
        int lo = st, hi = st + sd.bestC[x] - 1;
        while (lo < hi) {
            int m = (lo + hi) / 2;
            if (V[m + 1] - V[m] + u * (K[m + 1] - K[m]) > 0) lo = m + 1;
            else hi = m;
        }
        return {Q[en + 1] - Q[st] + t * (en + 1 - st), pre, suf, V[lo] + u * K[lo]};
    }

    // best prefix (k 1), suffix (2) or subarray (3) sum of l..r on side sd
    S query(const Side& sd, int l, int r, int k) const {
        vector<pair<int, int>> left, right;  // the O(log N) nodes covering l..r, as (node, level)
        for (int lo = l + size, hi = r + size + 1, s = 0; lo < hi; lo >>= 1, hi >>= 1, s++) {
            if (lo & 1) left.push_back({lo++, s});
            if (hi & 1) right.push_back({--hi, s});
        }
        left.insert(left.end(), right.rbegin(), right.rend());
        Agg res = node(sd, left[0].first, left[0].second);
        for (size_t i = 1; i < left.size(); i++) {
            Agg g = node(sd, left[i].first, left[i].second);
            res = {res.sum + g.sum, max(res.pre, sd.sg * res.sum + g.pre), max(g.suf, sd.sg * g.sum + res.suf),
                   max({res.best, g.best, res.suf + g.pre})};
        }
        return k == 1 ? res.pre : k == 2 ? res.suf : res.best;
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { t += v; }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(Q[i + 1] - Q[i] + t);
    }

    // O(1) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return Q[r + 1] - Q[l] + t * (r - l + 1);
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return Q[n] + t * n; }

    // O(log^2 N) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S maxSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSubarraySum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 3);
    }

    // O(log^2 N) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 1);
    }

    // O(log^2 N) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 2);
    }

    // O(log^2 N) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S minSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSubarraySum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 3);
    }

    // O(log^2 N) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 1);
    }

    // O(log^2 N) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 2);
    }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(Q[i + 1] - Q[i] + t);
        return out;
    }
};

// Tree tree(edges, root, vals);
//
// edges: the tree's n - 1 edges with their weights, vector<vector<int>> (vector<vector<long long>> works too). Whether
//        nodes are 0..n-1 or 1..n is detected automatically from the edge list (smallest label is 0 -> 0..n-1,
//        otherwise 1..n; with no edges, from root)
//   {{a, b, w}, ...}     e.g. {{0, 1, 5}, {1, 2, 7}}
// root: the root node (required), e.g. 0 or 1.
// vals: the node values, vector<T> (T = long long, or int; the weights are kept as T too), vals[node] is node's value
//   nodes 0..n-1: size n        e.g. n = 3: {10, 20, 30}         node 0 -> 10
//   nodes 1..n:   size n + 1    e.g. n = 3: {0, 10, 20, 30}      vals[0] is ignored, node 1 -> 10
//
//   Tree<long long> tree({{0, 1, 5}, {1, 2, 7}}, 0, {10, 20, 30});       // nodes 0..2, rooted at 0
//   Tree<long long> tree({{1, 2, 5}, {2, 3, 7}}, 1, {0, 10, 20, 30});    // nodes 1..3, rooted at 1
//
// The node... ops act on the node values and the edge... ops on the edge weights: the two never affect each other. For
// nodes, a path a..b includes both a and b. For edges, a path a..b covers the edges between a and b and a subtree the
// edges below node; an edge is named by its two ends in either order, a search that finds an edge returns its lower end
// (the end farther from the root), and a query with no edges to look at (a path a..a, a leaf's subtree) says what it
// returns. Nodes go in and come out with your labels, -1 means "none", and a label that is not in the tree throws
// out_of_range. Nothing recurses, so a 10^6-node chain is fine.
//
// How it works: one heavy-light pass gives every node a position, so that each heavy chain and each subtree is one
// stretch of positions (pos[node] .. pos[node] + sz[node] - 1). Two copies of the range structure above
// (SubarraySumHullTree) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
// weight at its lower end's position (the root's holds no edge). A subtree is one range, and a path a..b is O(log n)
// ranges, one per chain it crosses.
template <typename T>
struct Tree {
    int n, lo, hi, root;  // nodes are lo..hi
    // by node label: parent (-1 for the root), depth, subtree size, top of its chain, position
    HotVector<int> par, dep, sz, head, pos;
    HotVector<int> order;  // order[pos[v]] = v
    // depthPos[depthStart[d] .. depthStart[d + 1]) = the positions of the nodes at depth d, increasing
    HotVector<int> depthStart, depthPos;
    SubarraySumHullTree<T> nodeSeg;  // the node values, in position order
    SubarraySumHullTree<T> edgeSeg;  // each edge's weight, at its lower end's position

    // O(n * log n) -- builds the layout and the two range structures; throws invalid_argument when the edges are not
    // one tree on nodes 0..n-1 or 1..n, an edge has no weight, or vals has the wrong size
    template <typename E = int> Tree(const vector<vector<E>>& edges, int root, const vector<T>& vals)
        : nodeSeg(layout(edges, root, vals)), edgeSeg(weights(edges)) {}

    // lays the tree out (fills the arrays above) and returns the values in position order
    template <typename E> vector<T> layout(const vector<vector<E>>& edges, int root, const vector<T>& vals) {
        this->root = root;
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
        if ((int)vals.size() != hi + 1)
            throw invalid_argument("Tree: vals[node] is node's value, so nodes " + nodes + " need vals.size() = " +
                                   to_string(hi + 1) + ", got " + to_string(vals.size()));
        vector<T> inOrder(n);
        for (int i = 0; i < n; i++) inOrder[i] = vals[order[i]];
        return inOrder;
    }

    // each edge's weight, at its lower end's position (the layout is built by the time this runs)
    template <typename E> vector<T> weights(const vector<vector<E>>& edges) {
        for (const auto& e : edges)
            if (e.size() != 3) throw invalid_argument("Tree: every edge needs its weight here, {a, b, w}");
        // (position 0 is the root's: it holds no edge and is never read)
        vector<T> inOrder(n, edges.empty() ? T(0) : (T)edges[0][2]);
        for (const auto& e : edges) {
            int a = (int)e[0], b = (int)e[1];
            inOrder[par[a] == b ? pos[a] : pos[b]] = (T)e[2];
        }
        return inOrder;
    }

    // O(1) -- val(node)
    LEETCODE_NO_SANITIZE auto nodeGet(int node) {
        if (node < lo || node > hi) bad("nodeGet");
        return nodeSeg.pointGet(pos[node]);
    }

    // O(n) -- every node's value, shaped like vals: res[node] is node's value (res[0] unused when nodes are 1..n)
    LEETCODE_NO_SANITIZE auto nodeGetAll() {
        auto a = nodeSeg.getAll();
        vector<typename decltype(a)::value_type> res(hi + 1);
        for (int v = lo; v <= hi; v++) res[v] = a[pos[v]];
        return res;
    }

    // O(log n) -- sum of the node values on the path a..b
    LEETCODE_NO_SANITIZE auto nodePathSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathSum");
        using R = decltype(nodeSeg.rangeSum(0, 0));
        R res = 0;
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            R v = nodeSeg.rangeSum(pos[head[a]], pos[a]);
            res += v;
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) {
            int t = l;
            l = r, r = t;
        }
        R v = nodeSeg.rangeSum(l, r);
        res += v;
        return res;
    }

    // O(log^3 n) -- max sum of a non-empty stretch of the path a..b
    LEETCODE_NO_SANITIZE auto nodePathMaxSubarraySum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMaxSubarraySum");
        using R = decltype(nodeSeg.rangeSum(0, 0));
        R best = 0, tail = 0;  // the best stretch so far; the best one ending at the last node walked
        bool none = true;  // nothing walked yet
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.maxSubarraySum(l, r);
                R lead = nodeSeg.maxSuffixSum(l, r), trail = nodeSeg.maxPrefixSum(l, r);
                if (none || inner > best) best = inner;
                if (!none && tail + lead > best) best = tail + lead;
                tail = none || trail > tail + s ? trail : tail + s;
                none = false;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] >= pos[b]) {  // the piece holding the lca: b is the top
            int l = pos[b], r = pos[a];
            R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.maxSubarraySum(l, r);
            R lead = nodeSeg.maxSuffixSum(l, r), trail = nodeSeg.maxPrefixSum(l, r);
            if (none || inner > best) best = inner;
            if (!none && tail + lead > best) best = tail + lead;
            tail = none || trail > tail + s ? trail : tail + s;
            none = false;
        } else {
            int l = pos[a], r = pos[b];
            R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.maxSubarraySum(l, r);
            R lead = nodeSeg.maxPrefixSum(l, r), trail = nodeSeg.maxSuffixSum(l, r);
            if (none || inner > best) best = inner;
            if (!none && tail + lead > best) best = tail + lead;
            tail = none || trail > tail + s ? trail : tail + s;
            none = false;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.maxSubarraySum(l, r);
            R lead = nodeSeg.maxPrefixSum(l, r), trail = nodeSeg.maxSuffixSum(l, r);
            if (none || inner > best) best = inner;
            if (!none && tail + lead > best) best = tail + lead;
            tail = none || trail > tail + s ? trail : tail + s;
            none = false;
        }
        return none ? numeric_limits<R>::lowest() : best;
    }

    // O(log^3 n) -- min sum of a non-empty stretch of the path a..b
    LEETCODE_NO_SANITIZE auto nodePathMinSubarraySum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMinSubarraySum");
        using R = decltype(nodeSeg.rangeSum(0, 0));
        R best = 0, tail = 0;  // the best stretch so far; the best one ending at the last node walked
        bool none = true;  // nothing walked yet
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.minSubarraySum(l, r);
                R lead = nodeSeg.minSuffixSum(l, r), trail = nodeSeg.minPrefixSum(l, r);
                if (none || inner < best) best = inner;
                if (!none && tail + lead < best) best = tail + lead;
                tail = none || trail < tail + s ? trail : tail + s;
                none = false;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] >= pos[b]) {  // the piece holding the lca: b is the top
            int l = pos[b], r = pos[a];
            R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.minSubarraySum(l, r);
            R lead = nodeSeg.minSuffixSum(l, r), trail = nodeSeg.minPrefixSum(l, r);
            if (none || inner < best) best = inner;
            if (!none && tail + lead < best) best = tail + lead;
            tail = none || trail < tail + s ? trail : tail + s;
            none = false;
        } else {
            int l = pos[a], r = pos[b];
            R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.minSubarraySum(l, r);
            R lead = nodeSeg.minPrefixSum(l, r), trail = nodeSeg.minSuffixSum(l, r);
            if (none || inner < best) best = inner;
            if (!none && tail + lead < best) best = tail + lead;
            tail = none || trail < tail + s ? trail : tail + s;
            none = false;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R s = nodeSeg.rangeSum(l, r), inner = nodeSeg.minSubarraySum(l, r);
            R lead = nodeSeg.minPrefixSum(l, r), trail = nodeSeg.minSuffixSum(l, r);
            if (none || inner < best) best = inner;
            if (!none && tail + lead < best) best = tail + lead;
            tail = none || trail < tail + s ? trail : tail + s;
            none = false;
        }
        return none ? numeric_limits<R>::max() : best;
    }

    LEETCODE_NO_SANITIZE auto nodeMaxPrefixSum(int a, int b) {
        using R = decltype(nodeSeg.rangeSum(0, 0));
        R run = 0, best = numeric_limits<R>::lowest();  // the sum of the pieces already walked; the best prefix so far
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R v = run + nodeSeg.maxSuffixSum(l, r);
                if (v > best) best = v;
                run += nodeSeg.rangeSum(l, r);
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] >= pos[b]) {  // the piece holding the lca: b is the top
            int l = pos[b], r = pos[a];
            R v = run + nodeSeg.maxSuffixSum(l, r);
            if (v > best) best = v;
            run += nodeSeg.rangeSum(l, r);
        } else {
            int l = pos[a], r = pos[b];
            R v = run + nodeSeg.maxPrefixSum(l, r);
            if (v > best) best = v;
            run += nodeSeg.rangeSum(l, r);
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R v = run + nodeSeg.maxPrefixSum(l, r);
            if (v > best) best = v;
            run += nodeSeg.rangeSum(l, r);
        }
        return best;
    }

    // O(log^3 n) -- max sum of a prefix of the path a -> b (a stretch starting at a)
    LEETCODE_NO_SANITIZE auto nodePathMaxPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMaxPrefixSum");
        return nodeMaxPrefixSum(a, b);
    }

    // O(log^3 n) -- max sum of a suffix of the path a -> b (a stretch ending at b)
    LEETCODE_NO_SANITIZE auto nodePathMaxSuffixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMaxSuffixSum");
        return nodeMaxPrefixSum(b, a);
    }

    LEETCODE_NO_SANITIZE auto nodeMinPrefixSum(int a, int b) {
        using R = decltype(nodeSeg.rangeSum(0, 0));
        R run = 0, best = numeric_limits<R>::max();  // the sum of the pieces already walked; the best prefix so far
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R v = run + nodeSeg.minSuffixSum(l, r);
                if (v < best) best = v;
                run += nodeSeg.rangeSum(l, r);
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] >= pos[b]) {  // the piece holding the lca: b is the top
            int l = pos[b], r = pos[a];
            R v = run + nodeSeg.minSuffixSum(l, r);
            if (v < best) best = v;
            run += nodeSeg.rangeSum(l, r);
        } else {
            int l = pos[a], r = pos[b];
            R v = run + nodeSeg.minPrefixSum(l, r);
            if (v < best) best = v;
            run += nodeSeg.rangeSum(l, r);
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R v = run + nodeSeg.minPrefixSum(l, r);
            if (v < best) best = v;
            run += nodeSeg.rangeSum(l, r);
        }
        return best;
    }

    // O(log^3 n) -- min sum of a prefix of the path a -> b (a stretch starting at a)
    LEETCODE_NO_SANITIZE auto nodePathMinPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMinPrefixSum");
        return nodeMinPrefixSum(a, b);
    }

    // O(log^3 n) -- min sum of a suffix of the path a -> b (a stretch ending at b)
    LEETCODE_NO_SANITIZE auto nodePathMinSuffixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMinSuffixSum");
        return nodeMinPrefixSum(b, a);
    }

    // O(1) -- sum of the node values in node's subtree
    LEETCODE_NO_SANITIZE auto nodeSubtreeSum(int node) {
        if (node < lo || node > hi) bad("nodeSubtreeSum");
        int l = pos[node];
        return nodeSeg.rangeSum(l, l + sz[node] - 1);
    }

    // the position that holds the edge a - b: its lower end's (a and b in either order)
    LEETCODE_NO_SANITIZE int edgeAt(const char* name, int a, int b) const {
        if (a < lo || a > hi || b < lo || b > hi) bad(name);
        if (par[a] == b) return pos[a];
        if (par[b] == a) return pos[b];
        throw out_of_range(string(name) + ": needs an edge between a and b");
    }

    // O(1) -- weight(a - b); a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE auto edgeGet(int a, int b) {
        return edgeSeg.pointGet(edgeAt("edgeGet", a, b));
    }

    // O(n) -- every edge as (parent, child, weight), sorted by child
    LEETCODE_NO_SANITIZE auto edgeGetAll() {
        auto a = edgeSeg.getAll();
        vector<tuple<int, int, typename decltype(a)::value_type>> res;
        res.reserve(hi - lo);
        for (int v = lo; v <= hi; v++)
            if (par[v] >= 0) res.emplace_back(par[v], v, a[pos[v]]);
        return res;
    }

    // O(log n) -- sum of the edge weights on the path a..b; 0 when a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathSum");
        using R = decltype(edgeSeg.rangeSum(0, 0));
        R res = 0;
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            R v = edgeSeg.rangeSum(pos[head[a]], pos[a]);
            res += v;
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) {
            int t = l;
            l = r, r = t;
        }
        if (l < r) {  // (the lca's own position is the edge above it)
            R v = edgeSeg.rangeSum(l + 1, r);
            res += v;
        }
        return res;
    }

    // O(log^3 n) -- max sum of a non-empty stretch of the path a..b; the smallest value of its type when a == b (no
    // edges)
    LEETCODE_NO_SANITIZE auto edgePathMaxSubarraySum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMaxSubarraySum");
        using R = decltype(edgeSeg.rangeSum(0, 0));
        R best = 0, tail = 0;  // the best stretch so far; the best one ending at the last edge walked
        bool none = true;  // nothing walked yet
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.maxSubarraySum(l, r);
                R lead = edgeSeg.maxSuffixSum(l, r), trail = edgeSeg.maxPrefixSum(l, r);
                if (none || inner > best) best = inner;
                if (!none && tail + lead > best) best = tail + lead;
                tail = none || trail > tail + s ? trail : tail + s;
                none = false;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] > pos[b]) {  // the piece holding the lca (b): its edges sit after the lca's position
            int l = pos[b] + 1, r = pos[a];
            R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.maxSubarraySum(l, r);
            R lead = edgeSeg.maxSuffixSum(l, r), trail = edgeSeg.maxPrefixSum(l, r);
            if (none || inner > best) best = inner;
            if (!none && tail + lead > best) best = tail + lead;
            tail = none || trail > tail + s ? trail : tail + s;
            none = false;
        } else if (pos[a] < pos[b]) {
            int l = pos[a] + 1, r = pos[b];
            R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.maxSubarraySum(l, r);
            R lead = edgeSeg.maxPrefixSum(l, r), trail = edgeSeg.maxSuffixSum(l, r);
            if (none || inner > best) best = inner;
            if (!none && tail + lead > best) best = tail + lead;
            tail = none || trail > tail + s ? trail : tail + s;
            none = false;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.maxSubarraySum(l, r);
            R lead = edgeSeg.maxPrefixSum(l, r), trail = edgeSeg.maxSuffixSum(l, r);
            if (none || inner > best) best = inner;
            if (!none && tail + lead > best) best = tail + lead;
            tail = none || trail > tail + s ? trail : tail + s;
            none = false;
        }
        return none ? numeric_limits<R>::lowest() : best;
    }

    // O(log^3 n) -- min sum of a non-empty stretch of the path a..b; the largest value of its type when a == b (no
    // edges)
    LEETCODE_NO_SANITIZE auto edgePathMinSubarraySum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMinSubarraySum");
        using R = decltype(edgeSeg.rangeSum(0, 0));
        R best = 0, tail = 0;  // the best stretch so far; the best one ending at the last edge walked
        bool none = true;  // nothing walked yet
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.minSubarraySum(l, r);
                R lead = edgeSeg.minSuffixSum(l, r), trail = edgeSeg.minPrefixSum(l, r);
                if (none || inner < best) best = inner;
                if (!none && tail + lead < best) best = tail + lead;
                tail = none || trail < tail + s ? trail : tail + s;
                none = false;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] > pos[b]) {  // the piece holding the lca (b): its edges sit after the lca's position
            int l = pos[b] + 1, r = pos[a];
            R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.minSubarraySum(l, r);
            R lead = edgeSeg.minSuffixSum(l, r), trail = edgeSeg.minPrefixSum(l, r);
            if (none || inner < best) best = inner;
            if (!none && tail + lead < best) best = tail + lead;
            tail = none || trail < tail + s ? trail : tail + s;
            none = false;
        } else if (pos[a] < pos[b]) {
            int l = pos[a] + 1, r = pos[b];
            R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.minSubarraySum(l, r);
            R lead = edgeSeg.minPrefixSum(l, r), trail = edgeSeg.minSuffixSum(l, r);
            if (none || inner < best) best = inner;
            if (!none && tail + lead < best) best = tail + lead;
            tail = none || trail < tail + s ? trail : tail + s;
            none = false;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R s = edgeSeg.rangeSum(l, r), inner = edgeSeg.minSubarraySum(l, r);
            R lead = edgeSeg.minPrefixSum(l, r), trail = edgeSeg.minSuffixSum(l, r);
            if (none || inner < best) best = inner;
            if (!none && tail + lead < best) best = tail + lead;
            tail = none || trail < tail + s ? trail : tail + s;
            none = false;
        }
        return none ? numeric_limits<R>::max() : best;
    }

    LEETCODE_NO_SANITIZE auto edgeMaxPrefixSum(int a, int b) {
        using R = decltype(edgeSeg.rangeSum(0, 0));
        R run = 0, best = numeric_limits<R>::lowest();  // the sum of the pieces already walked; the best prefix so far
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R v = run + edgeSeg.maxSuffixSum(l, r);
                if (v > best) best = v;
                run += edgeSeg.rangeSum(l, r);
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] > pos[b]) {  // the piece holding the lca (b): its edges sit after the lca's position
            int l = pos[b] + 1, r = pos[a];
            R v = run + edgeSeg.maxSuffixSum(l, r);
            if (v > best) best = v;
            run += edgeSeg.rangeSum(l, r);
        } else if (pos[a] < pos[b]) {
            int l = pos[a] + 1, r = pos[b];
            R v = run + edgeSeg.maxPrefixSum(l, r);
            if (v > best) best = v;
            run += edgeSeg.rangeSum(l, r);
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R v = run + edgeSeg.maxPrefixSum(l, r);
            if (v > best) best = v;
            run += edgeSeg.rangeSum(l, r);
        }
        return best;
    }

    // O(log^3 n) -- max sum of a prefix of the path a -> b (a stretch starting at a); the smallest value of its type
    // when a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMaxPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMaxPrefixSum");
        return edgeMaxPrefixSum(a, b);
    }

    // O(log^3 n) -- max sum of a suffix of the path a -> b (a stretch ending at b); the smallest value of its type when
    // a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMaxSuffixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMaxSuffixSum");
        return edgeMaxPrefixSum(b, a);
    }

    LEETCODE_NO_SANITIZE auto edgeMinPrefixSum(int a, int b) {
        using R = decltype(edgeSeg.rangeSum(0, 0));
        R run = 0, best = numeric_limits<R>::max();  // the sum of the pieces already walked; the best prefix so far
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                R v = run + edgeSeg.minSuffixSum(l, r);
                if (v < best) best = v;
                run += edgeSeg.rangeSum(l, r);
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] > pos[b]) {  // the piece holding the lca (b): its edges sit after the lca's position
            int l = pos[b] + 1, r = pos[a];
            R v = run + edgeSeg.minSuffixSum(l, r);
            if (v < best) best = v;
            run += edgeSeg.rangeSum(l, r);
        } else if (pos[a] < pos[b]) {
            int l = pos[a] + 1, r = pos[b];
            R v = run + edgeSeg.minPrefixSum(l, r);
            if (v < best) best = v;
            run += edgeSeg.rangeSum(l, r);
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            R v = run + edgeSeg.minPrefixSum(l, r);
            if (v < best) best = v;
            run += edgeSeg.rangeSum(l, r);
        }
        return best;
    }

    // O(log^3 n) -- min sum of a prefix of the path a -> b (a stretch starting at a); the largest value of its type
    // when a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMinPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMinPrefixSum");
        return edgeMinPrefixSum(a, b);
    }

    // O(log^3 n) -- min sum of a suffix of the path a -> b (a stretch ending at b); the largest value of its type when
    // a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMinSuffixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMinSuffixSum");
        return edgeMinPrefixSum(b, a);
    }

    // O(1) -- sum of the edge weights in node's subtree; 0 when node is a leaf (no edges)
    LEETCODE_NO_SANITIZE auto edgeSubtreeSum(int node) {
        if (node < lo || node > hi) bad("edgeSubtreeSum");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        using R = decltype(edgeSeg.rangeSum(0, 0));
        if (l > r) return R(0);
        return edgeSeg.rangeSum(l, r);
    }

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
