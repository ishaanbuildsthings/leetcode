// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum/template.cpp
// The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum/template.cpp
// @operations: countAtDepthInSubtree depth edgeGet edgeGetAll edgePathAdd edgePathMaxPrefixSum edgePathMaxSuffixSum edgePathMinPrefixSum edgePathMinSuffixSum edgePathSum edgeSubtreeAdd edgeSubtreeSum isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeGet nodeGetAll nodePathAdd nodePathMaxPrefixSum nodePathMaxSuffixSum nodePathMinPrefixSum nodePathMinSuffixSum nodePathSum nodeSubtreeAdd nodeSubtreeSum parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
// @data-structure-type: hull-bridge-tree
// @complexities:
//   countAtDepthInSubtree: log(N)
//   depth: 1
//   edgeGet: log(N)
//   edgeGetAll: N
//   edgePathAdd: log^3(N)
//   edgePathMaxPrefixSum: log^3(N)
//   edgePathMaxSuffixSum: log^3(N)
//   edgePathMinPrefixSum: log^3(N)
//   edgePathMinSuffixSum: log^3(N)
//   edgePathSum: log^2(N)
//   edgeSubtreeAdd: log^2(N)
//   edgeSubtreeSum: log(N)
//   isAncestor: 1
//   isOnPath: log(N)
//   kthAncestor: log(N)
//   kthNodeOnPath: log(N)
//   lca: log(N)
//   lcaRootedAt: log(N)
//   median: log(N)
//   nextNodeOnPath: log(N)
//   nodeGet: log(N)
//   nodeGetAll: N
//   nodePathAdd: log^3(N)
//   nodePathMaxPrefixSum: log^3(N)
//   nodePathMaxSuffixSum: log^3(N)
//   nodePathMinPrefixSum: log^3(N)
//   nodePathMinSuffixSum: log^3(N)
//   nodePathSum: log^2(N)
//   nodeSubtreeAdd: log^2(N)
//   nodeSubtreeSum: log(N)
//   parent: 1
//   parentRootedAt: log(N)
//   pathIntersection: log(N)
//   pathNodes: K+log(N)
//   subtreeSize: 1
//   subtreeSizeRootedAt: log(N)
//   unweightedDist: log(N)
//   unweightedDistBetweenPaths: log(N)
//   unweightedDistToPath: log(N)
//   build: N
// @memory:
//   layout: pow2-iterative
//   node: val[2*N] maxP[4*N] maxQ[4*N] maxVP[4*N] maxVQ[4*N] minP[4*N] minQ[4*N] minVP[4*N] minVQ[4*N]
//   tags: base[4*N] step[4*N]
//   other: par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
//   note: per internal node and side: the bridge of its upper hull (two indices and their values); val: the leaves; tags: a progression per internal node, shared by both sides; the whole sum is kept apart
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

// Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
// rangeAdd(l, r, v) and addAll(v), adds of any sign in any order.
// Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r: an
// arithmetic progression on a range of P. The best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum
// is P[r] - max(P[l - 1..r - 1]) and the max one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix
// sums use the max side, min prefix and max suffix sums the min side. The points (i, P[i]) sit in a seg tree whose
// nodes keep only the bridge of their upper hull (the hull edge crossing from the left child to the right one, see
// pull) and a tag "index i gains base + step * i": a progression added to a whole node keeps its hull, so only the
// O(log N) nodes an add cuts get a new bridge, O(log N) each. A max walks down the bridges. The tree holds P[0..n-2]
// and tot = P[n - 1]
// (the whole sum) is kept apart, so the whole-array queries walk down from the root only. T: int, long long, ...; every
// sum is kept in S (long long for small T); hull tests use __int128 (a value times two index gaps must fit). For faster
// queries while your adds keep one sign, see the kinetic prefix sum template.
template <typename T>
struct PrefixSumBridgeTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    using W = __int128;  // (hull tests multiply a value by two index gaps)
    int m, size = 1, lg = 0;  // the tree holds the points (i, val[i]) for i < m; size = the power of two at or above m
    vector<S> val;  // val[i]: point i's value, not counting its ancestors' tags
    vector<S> base, step;  // an internal node's tag: every index i below it gains base + step * i
    struct Side {
        int sg;  // 1: the upper hull of the values (max); -1: the upper hull of their negatives (min)
        // an internal node's bridge: the hull edge from point p (left child) to point q (right child)
        vector<int> p, q;
        vector<S> vp, vq;  // the bridge ends' values on this side, counting the node's own tag but not its ancestors'
        Side(int sg_, int size) : sg(sg_), p(size), q(size), vp(size), vq(size) {}
    };
    vector<Side> sides;  // max side first, min side last
    int n;
    S tot;  // P[n - 1], the whole sum (the tree holds P[0..n-2])

    // O(N)
    explicit PrefixSumBridgeTree(const vector<T>& a) : n((int)a.size()) {
        vector<S> P(n);
        S s = 0;
        for (int i = 0; i < n; i++) P[i] = s += a[i];
        tot = s;
        P.pop_back();
        build(move(P));
        for (int sg : {1, -1}) sides.push_back(Side(sg, size));  // the max side, then the min side
        bridges();
    }

    // the tree over the points (i, pts[i]) (m = pts.size()), O(m)
    void build(vector<S> pts) {
        m = (int)pts.size();
        while (size < m) size *= 2, lg++;
        val = move(pts);
        base.assign(size, 0), step.assign(size, 0);
    }

    // every bridge, bottom up, O(m)
    void bridges() {
        for (int s = 1; s <= lg; s++)
            for (int x = size >> s; x < size >> (s - 1); x++)
                if (!rightEmpty(x, s)) pull(x, s);  // (a node with nothing on its right is just its left child)
    }

    bool rightEmpty(int x, int s) const { return ((2 * x + 1) << (s - 1)) - size >= m; }  // node x at level s >= 1

    // every index i under node t gains B + St * i
    void apply(int t, S B, S St) {
        if (t >= size) {
            val[t - size] += B + St * (t - size);
            return;
        }
        base[t] += B, step[t] += St;
        for (Side& sd : sides) sd.vp[t] += sd.sg * (B + St * sd.p[t]), sd.vq[t] += sd.sg * (B + St * sd.q[t]);
    }

    // node t's bridge on side sd, with the tags tB, tS passed above it: (p1, y1) -> (p2, y2) (a leaf: itself twice)
    void ends(const Side& sd, int t, S tB, S tS, S& p1, W& y1, S& p2, W& y2) const {
        if (t >= size) {
            p1 = p2 = t - size;
            y1 = y2 = (W)sd.sg * (val[t - size] + tB + tS * p1);
            return;
        }
        p1 = sd.p[t], p2 = sd.q[t];
        y1 = sd.vp[t] + (W)sd.sg * (tB + tS * p1), y2 = sd.vq[t] + (W)sd.sg * (tB + tS * p2);
    }

    // node x's bridges (x at level s has points on both sides), O(s)
    void pull(int x, int s) {
        W mid = ((2 * x + 1) << (s - 1)) - size;  // the first index in the right child
        for (Side& sd : sides) {
            // one cursor in each child, each with the tags it passed on the way down; each step rules out part of one
            // cursor's hull and moves that cursor down a level, until both are single points: the bridge's ends
            int a = 2 * x, b = 2 * x + 1, sb = s - 1;
            S aB = 0, aS = 0, bB = 0, bS = 0;
            while (true) {
                // b is its left child
                while (b < size && rightEmpty(b, sb)) bB += base[b], bS += step[b], b *= 2, sb--;
                if (a >= size && b >= size) break;
                S p1, p2, p3, p4;
                W y1, y2, y3, y4;
                ends(sd, a, aB, aS, p1, y1, p2, y2);
                ends(sd, b, bB, bS, p3, y3, p4, y4);
                W gapX = p3 - p2, gapY = y3 - y2, dx1 = p2 - p1, dy1 = y2 - y1, dx2 = p4 - p3, dy2 = y4 - y3;
                int goA = -1, goB = -1;  // which child a cursor moves to: 0 left, 1 right, -1 stays
                if (a < size && gapY * dx1 >= dy1 * gapX) goA = 0;  // point 3 is on or above a's bridge line
                if (goA == -1 && b < size && gapY * dx2 <= dy2 * gapX) goB = 1;  // point 2 is on or above b's
                if (goA == -1 && goB == -1) {
                    if (b >= size) goA = 1;
                    else if (a >= size) goB = 0;
                    // (at mid)
                    else if ((y2 * dx1 + dy1 * (mid - p2)) * dx2 > (y3 * dx2 - dy2 * (p3 - mid)) * dx1) goA = 1;
                    else goB = 0;
                }
                if (goA != -1) aB += base[a], aS += step[a], a = 2 * a + goA;
                else bB += base[b], bS += step[b], b = 2 * b + goB, sb--;
            }
            int i = a - size, j = b - size;
            sd.p[x] = i, sd.q[x] = j;
            sd.vp[x] = sd.sg * (val[i] + aB + aS * i + base[x] + step[x] * i);
            sd.vq[x] = sd.sg * (val[j] + bB + bS * j + base[x] + step[x] * j);
        }
    }

    // every index i in l..r gains B + St * i
    void update(int x, int s, int l, int r, S B, S St) {
        int st = (x << s) - size, en = min(st + (1 << s) - 1, m - 1);
        if (r < st || en < l) return;
        if (l <= st && en <= r) return apply(x, B, St);
        update(2 * x, s - 1, l, r, B, St), update(2 * x + 1, s - 1, l, r, B, St);
        if (!rightEmpty(x, s)) pull(x, s);
    }

    // the best value under node t (tags aB, aS above it), following the bridges
    S walk(const Side& sd, int t, int s, S aB, S aS) const {
        while (t < size) {
            bool right = !rightEmpty(t, s) && sd.vq[t] - sd.vp[t] + (W)sd.sg * aS * (sd.q[t] - sd.p[t]) > 0;  // rising
            aB += base[t], aS += step[t], t = 2 * t + right, s--;
        }
        return val[t - size] + aB + aS * (t - size);
    }

    // the best value over l..r (max side: max, min side: min), folded into res
    void query(const Side& sd, int x, int s, int l, int r, S aB, S aS, bool& any, S& res) const {
        int st = (x << s) - size, en = min(st + (1 << s) - 1, m - 1);
        if (r < st || en < l) return;
        if (l <= st && en <= r) {
            S v = walk(sd, x, s, aB, aS);
            if (!any || (sd.sg > 0 ? v > res : v < res)) res = v, any = true;
            return;
        }
        query(sd, 2 * x, s - 1, l, r, aB + base[x], aS + step[x], any, res);
        query(sd, 2 * x + 1, s - 1, l, r, aB + base[x], aS + step[x], any, res);
    }

    S best(const Side& sd, int l, int r) const {
        bool any = false;
        S res = 0;
        query(sd, 1, lg, l, r, 0, 0, any, res);
        return res;
    }

    // point i's value now
    S get(int i) const {
        S B = 0, St = 0;
        for (int x = (i + size) >> 1; x; x >>= 1) B += base[x], St += step[x];
        return val[i] + B + St * i;
    }

    // every point's value now, O(m)
    void values(int x, int s, S B, S St, vector<S>& out) const {
        int st = (x << s) - size;
        if (st >= m) return;
        if (x >= size) {
            out[st] = val[st] + B + St * st;
            return;
        }
        values(2 * x, s - 1, B + base[x], St + step[x], out), values(2 * x + 1, s - 1, B + base[x], St + step[x], out);
    }

    S at(int i) const { return i < 0 ? S(0) : i == m ? tot : get(i); }  // P[i] now (P[-1] = 0)

    // max (max side) / min (min side) of P[i] now over from <= i <= to, for -1 <= from <= to <= n - 1
    S bestP(const Side& sd, int from, int to) const {
        S res = 0;
        bool any = false;
        if (from < 0) res = 0, any = true, from = 0;  // P[-1] = 0
        if (to == m) {  // P[n - 1] = tot
            if (!any || (sd.sg > 0 ? tot > res : tot < res)) res = tot, any = true;
            to--;
        }
        if (from <= to) query(sd, 1, lg, from, to, 0, 0, any, res);
        return res;
    }

    // O(log^2 N) -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        S w = v;
        tot += w * (r - l + 1);
        if (l >= m) return;
        update(1, lg, l, min(r, m - 1), w * (1 - l), w);  // P[i] += v * (i - l + 1) on l..r
        if (r + 1 < m) update(1, lg, r + 1, m - 1, w * (r - l + 1), 0);  // and v * (r - l + 1) after r
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) {
        tot += S(v) * n;
        if (m) apply(1, v, v);  // P[i] += v * (i + 1)
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(at(i) - at(i - 1));
    }

    // O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return at(r) - at(l - 1);
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return tot; }

    // O(log^2 N) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return bestP(sides.front(), l, r) - at(l - 1);
    }

    // O(logN) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    S maxPrefixSumStartingAtIdx0() const { return bestP(sides.front(), 0, n - 1); }

    // O(log^2 N) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return at(r) - bestP(sides.front(), l - 1, r - 1);
    }

    // O(logN) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S minSuffixSumEndingAtLastIdx() const { return tot - bestP(sides.front(), -1, n - 2); }

    // O(log^2 N) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return bestP(sides.back(), l, r) - at(l - 1);
    }

    // O(logN) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    S minPrefixSumStartingAtIdx0() const { return bestP(sides.back(), 0, n - 1); }

    // O(log^2 N) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return at(r) - bestP(sides.back(), l - 1, r - 1);
    }

    // O(logN) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S maxSuffixSumEndingAtLastIdx() const { return tot - bestP(sides.back(), -1, n - 2); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<S> P(m);
        values(1, lg, 0, 0, P);
        P.push_back(tot);
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(P[i] - (i ? P[i - 1] : S(0)));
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
// (PrefixSumBridgeTree) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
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
    PrefixSumBridgeTree<T> nodeSeg;  // the node values, in position order
    PrefixSumBridgeTree<T> edgeSeg;  // each edge's weight, at its lower end's position

    // O(n) -- builds the layout and the two range structures; throws invalid_argument when the edges are not one tree
    // on nodes 0..n-1 or 1..n, an edge has no weight, or vals has the wrong size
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

    // O(log n) -- val(node)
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

    // O(log^3 n) -- val += x for every node on the path a..b
    LEETCODE_NO_SANITIZE void nodePathAdd(int a, int b, T x) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathAdd");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            nodeSeg.rangeAdd(pos[head[a]], pos[a], x);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l <= r) nodeSeg.rangeAdd(l, r, x);
        else nodeSeg.rangeAdd(r, l, x);
    }

    // O(log^2 n) -- sum of the node values on the path a..b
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

    // O(log^2 n) -- val += x for every node in node's subtree
    LEETCODE_NO_SANITIZE void nodeSubtreeAdd(int node, T x) {
        if (node < lo || node > hi) bad("nodeSubtreeAdd");
        int l = pos[node];
        nodeSeg.rangeAdd(l, l + sz[node] - 1, x);
    }

    // O(log n) -- sum of the node values in node's subtree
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

    // O(log n) -- weight(a - b); a and b are the edge's two ends, in either order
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

    // O(log^3 n) -- weight += w for every edge on the path a..b
    LEETCODE_NO_SANITIZE void edgePathAdd(int a, int b, T w) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathAdd");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            edgeSeg.rangeAdd(pos[head[a]], pos[a], w);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l < r) edgeSeg.rangeAdd(l + 1, r, w);  // (the lca's own position is the edge above it)
        else if (l > r) edgeSeg.rangeAdd(r + 1, l, w);
    }

    // O(log^2 n) -- sum of the edge weights on the path a..b; 0 when a == b (no edges)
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

    // O(log^2 n) -- weight += w for every edge in node's subtree
    LEETCODE_NO_SANITIZE void edgeSubtreeAdd(int node, T w) {
        if (node < lo || node > hi) bad("edgeSubtreeAdd");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        if (l > r) return;
        edgeSeg.rangeAdd(l, r, w);
    }

    // O(log n) -- sum of the edge weights in node's subtree; 0 when node is a leaf (no edges)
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
