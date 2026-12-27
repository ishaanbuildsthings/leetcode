// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeChmin-rangeMax-rangeSum/template.cpp
// The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeChmin-rangeMax-rangeSum/template.cpp
// @operations: countAtDepthInSubtree depth edgeAdd edgeAssign edgeChmax edgeChmin edgeGet edgeGetAll edgePathChmin edgePathMax edgePathMaxPrefixSum edgePathMaxSubarraySum edgePathMaxSuffixSum edgePathMinPrefixSum edgePathMinSubarraySum edgePathMinSuffixSum edgePathSum edgeSubtreeChmin edgeSubtreeMax edgeSubtreeSum isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeAdd nodeAssign nodeChmax nodeChmin nodeGet nodeGetAll nodePathChmin nodePathMax nodePathMaxPrefixSum nodePathMaxSubarraySum nodePathMaxSuffixSum nodePathMinPrefixSum nodePathMinSubarraySum nodePathMinSuffixSum nodePathSum nodeSubtreeChmin nodeSubtreeMax nodeSubtreeSum parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
// @data-structure-type: beats
// @complexities:
//   countAtDepthInSubtree: log(N)
//   depth: 1
//   edgeAdd: log^3(N) amortized
//   edgeAssign: log^3(N) amortized
//   edgeChmax: log^3(N) amortized
//   edgeChmin: log^3(N) amortized
//   edgeGet: log(N)
//   edgeGetAll: N
//   edgePathChmin: log^3(N)*log(N) amortized
//   edgePathMax: log^2(N)
//   edgePathMaxPrefixSum: log^2(N)
//   edgePathMaxSubarraySum: log^2(N)
//   edgePathMaxSuffixSum: log^2(N)
//   edgePathMinPrefixSum: log^2(N)
//   edgePathMinSubarraySum: log^2(N)
//   edgePathMinSuffixSum: log^2(N)
//   edgePathSum: log^2(N)
//   edgeSubtreeChmin: log^3(N) amortized
//   edgeSubtreeMax: log(N)
//   edgeSubtreeSum: log(N)
//   isAncestor: 1
//   isOnPath: log(N)
//   kthAncestor: log(N)
//   kthNodeOnPath: log(N)
//   lca: log(N)
//   lcaRootedAt: log(N)
//   median: log(N)
//   nextNodeOnPath: log(N)
//   nodeAdd: log^3(N) amortized
//   nodeAssign: log^3(N) amortized
//   nodeChmax: log^3(N) amortized
//   nodeChmin: log^3(N) amortized
//   nodeGet: log(N)
//   nodeGetAll: N
//   nodePathChmin: log^3(N)*log(N) amortized
//   nodePathMax: log^2(N)
//   nodePathMaxPrefixSum: log^2(N)
//   nodePathMaxSubarraySum: log^2(N)
//   nodePathMaxSuffixSum: log^2(N)
//   nodePathMinPrefixSum: log^2(N)
//   nodePathMinSubarraySum: log^2(N)
//   nodePathMinSuffixSum: log^2(N)
//   nodePathSum: log^2(N)
//   nodeSubtreeChmin: log^3(N) amortized
//   nodeSubtreeMax: log(N)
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
//   layout: 4n-recursive
//   node: e[8*N] e2[8*N] cnt[8*N] sm[8*N] melt[8*N] maxPreV[8*N] maxPreK[8*N] maxSufV[8*N] maxSufK[8*N] maxBestV[8*N] maxBestK[8*N] minPreV[8*N] minPreK[8*N] minSufV[8*N] minSufK[8*N] minBestV[8*N] minBestK[8*N]
//   tags: none
//   other: par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
//   note: per node: b's minimum, second minimum and their count (a pending raise is read off a child's minimum being below its parent's), the sum, the melt, and per side the best prefix / suffix / subarray sums with how many minimums each holds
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

// Best subarray / prefix / suffix sum of any range with rangeChmin(l, r, x) (a[i] = min(a[i], x)) and point updates.
// Why: segment tree beats plus kinetic timers. The tree works on b = D * a (D = -1: b = -a, so rangeChmin on a raises
// the small values of b). Each node keeps b's minimum e, second minimum e2 and how many elements equal e; a chmax
// with e < x < e2 on a whole node just raises those minimums by d = x - e (beats; otherwise it goes down). Raising them
// by d raises each sum of a by D * d times how many of them it holds, so the node keeps its total and its best prefix,
// suffix and subarray sums as lines (value, count of minimums) and its melt: the raise it can take before some best
// below it is overtaken by one holding more minimums. A raise below the melt stays at the node; otherwise the tree goes
// down and re-picks. Raises only grow, so a winner never comes back, which bounds the work. The min side keeps every
// sum negated, so it takes maxes too. T: int, long long, ...; sums are kept in S (long long for small T); crossing
// points use __int128.
template <typename T>
struct ChminSubarraySums {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's second minimum and melt
    static constexpr int D = -1;  // b = D * a: rangeChmin on a is a chmax on b
    struct Side {
        int sg;  // 1: max sums; -1: min sums, kept negated
        vector<S> preV, sufV, bestV;  // per node: its best prefix / suffix / subarray sum on this side (times sg) ...
        vector<int> preK, sufK, bestK;  // ... and how many minimums it holds (how fast it grows per unit of raise)
        Side(int sg_, int sz) : sg(sg_), preV(sz), sufV(sz), bestV(sz), preK(sz), sufK(sz), bestK(sz) {}
    };
    int n;
    vector<S> e, e2, sm, melt;  // per node: b's minimum, its second minimum (INF if none), the sum of a, and the raise
                                // it can take before some best below it changes
    vector<int> cnt;  // per node: how many b equal e
    vector<Side> sides;  // max side first, min side last

    // O(N)
    explicit ChminSubarraySums(const vector<T>& a) : n((int)a.size()) {
        int SZ = 4 * n;
        e.assign(SZ, 0), e2.assign(SZ, INF), sm.assign(SZ, 0), melt.assign(SZ, INF), cnt.assign(SZ, 0);
        for (int sg : {1, -1}) sides.push_back(Side(sg, SZ));  // the max side, then the min side (kept negated)
        build(1, 0, n - 1, a);
    }

    // the larger of two lines (v1, k1), (v2, k2) now (a tie: the one that grows faster), into (v, k); returns the raise
    // at which the other catches up
    static S win(S v1, int k1, S v2, int k2, int c, S& v, int& k) {
        if (v1 < v2 || (v1 == v2 && c * k1 < c * k2)) swap(v1, v2), swap(k1, k2);
        v = v1, k = k1;
        int d = c * (k2 - k1);  // how much faster the loser grows per unit of raise
        if (d <= 0) return INF;
        __int128 t = ((__int128)v1 - v2 + d - 1) / d;
        return t >= (__int128)INF ? INF : S(t);
    }

    // a[i] = v
    void leaf(int x, S v) {
        e[x] = D * v, e2[x] = INF, cnt[x] = 1, sm[x] = v, melt[x] = INF;
        for (Side& sd : sides) sd.preV[x] = sd.sufV[x] = sd.bestV[x] = sd.sg * v,
            sd.preK[x] = sd.sufK[x] = sd.bestK[x] = 1;
    }

    void build(int x, int tl, int tr, const vector<T>& vals) {
        if (tl == tr) return leaf(x, vals[tl]);
        int tm = (tl + tr) / 2;
        build(2 * x, tl, tm, vals), build(2 * x + 1, tm + 1, tr, vals);
        pull(x);
    }

    // raise node x's minimums of b by d (d < its melt, and e + d < e2)
    void apply(int x, S d) {
        e[x] += d;
        sm[x] += D * d * cnt[x];
        for (Side& sd : sides) {
            S c = S(sd.sg * D) * d;
            sd.preV[x] += c * sd.preK[x], sd.sufV[x] += c * sd.sufK[x], sd.bestV[x] += c * sd.bestK[x];
        }
        if (melt[x] != INF) melt[x] -= d;
    }

    // a child whose minimum is below x's was raised along with x: catch it up
    void push(int x) {
        for (int c : {2 * x, 2 * x + 1})
            if (e[c] < e[x]) apply(c, e[x] - e[c]);
    }

    void pull(int x) {
        int L = 2 * x, R = 2 * x + 1;
        S lo = min(e[L], e[R]);
        int mL = e[L] == lo, mR = e[R] == lo;  // does the child hold x's minimum? (its counts only count then)
        e[x] = lo, e2[x] = INF;
        for (S v : {e[L], e[R], e2[L], e2[R]})
            if (v > lo) e2[x] = min(e2[x], v);
        cnt[x] = cnt[L] * mL + cnt[R] * mR;
        sm[x] = sm[L] + sm[R];
        S m = min(mL ? melt[L] : INF, mR ? melt[R] : INF);
        for (Side& sd : sides) {
            int c = sd.sg * D, k;
            S v;
            // best prefix: one inside L, or all of L then a prefix of R
            m = min(m, win(sd.preV[L], sd.preK[L] * mL, sd.sg * sm[L] + sd.preV[R], cnt[L] * mL + sd.preK[R] * mR, c,
                           sd.preV[x], sd.preK[x]));
            // best suffix: one inside R, or a suffix of L then all of R
            m = min(m, win(sd.sufV[R], sd.sufK[R] * mR, sd.sg * sm[R] + sd.sufV[L], cnt[R] * mR + sd.sufK[L] * mL, c,
                           sd.sufV[x], sd.sufK[x]));
            // best subarray: inside L, inside R, or a suffix of L then a prefix of R
            m = min(m, win(sd.bestV[L], sd.bestK[L] * mL, sd.bestV[R], sd.bestK[R] * mR, c, v, k));
            m = min(m,
                win(v, k, sd.sufV[L] + sd.preV[R], sd.sufK[L] * mL + sd.preK[R] * mR, c, sd.bestV[x], sd.bestK[x]));
        }
        melt[x] = m;
    }

    // b[i] = max(b[i], v) on l..r
    void chmax(int x, int tl, int tr, int l, int r, S v) {
        if (r < tl || tr < l || v <= e[x]) return;
        // covered, only the minimums rise (beats), and no best below changes (kinetic): stop here
        if (l <= tl && tr <= r && v < e2[x] && v - e[x] < melt[x]) return apply(x, v - e[x]);
        push(x);  // (a leaf never gets here: its e2 and melt are infinite)
        int tm = (tl + tr) / 2;
        chmax(2 * x, tl, tm, l, r, v), chmax(2 * x + 1, tm + 1, tr, l, r, v);
        pull(x);
    }

    // a[i] = v
    void set(int x, int tl, int tr, int i, S v) {
        if (tl == tr) return leaf(x, v);
        push(x);
        int tm = (tl + tr) / 2;
        if (i <= tm) set(2 * x, tl, tm, i, v);
        else set(2 * x + 1, tm + 1, tr, i, v);
        pull(x);
    }

    struct Agg {
        S sum, pre, suf, best;  // sum, best prefix, best suffix, best subarray (on one side, times sg)
    };

    // the aggregate of l..r on side sd
    Agg agg(const Side& sd, int x, int tl, int tr, int l, int r) {
        if (l <= tl && tr <= r) return {sm[x], sd.preV[x], sd.sufV[x], sd.bestV[x]};
        push(x);
        int tm = (tl + tr) / 2;
        if (r <= tm) return agg(sd, 2 * x, tl, tm, l, r);
        if (l > tm) return agg(sd, 2 * x + 1, tm + 1, tr, l, r);
        Agg a = agg(sd, 2 * x, tl, tm, l, r), b = agg(sd, 2 * x + 1, tm + 1, tr, l, r);
        return {a.sum + b.sum, max(a.pre, sd.sg * a.sum + b.pre), max(b.suf, sd.sg * b.sum + a.suf),
                max({a.best, b.best, a.suf + b.pre})};
    }

    // field k of the aggregate (1 prefix, 2 suffix, 3 subarray)
    S query(const Side& sd, int l, int r, int k) {
        Agg g = agg(sd, 1, 0, n - 1, l, r);
        return k == 1 ? g.pre : k == 2 ? g.suf : g.best;
    }

    // min of b over l..r
    S low(int x, int tl, int tr, int l, int r) {
        if (l <= tl && tr <= r) return e[x];
        push(x);
        int tm = (tl + tr) / 2;
        if (r <= tm) return low(2 * x, tl, tm, l, r);
        if (l > tm) return low(2 * x + 1, tm + 1, tr, l, r);
        return min(low(2 * x, tl, tm, l, r), low(2 * x + 1, tm + 1, tr, l, r));
    }

    // O(log^3 N) amortized -- a[i] = min(a[i], x) for l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    void rangeChmin(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeChmin: needs 0 <= l <= r < n");
        chmax(1, 0, n - 1, l, r, D * S(x));
    }

    // O(log^3 N) amortized -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        set(1, 0, n - 1, i, S(pointGet(i)) + v);
    }

    // O(log^3 N) amortized -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        set(1, 0, n - 1, i, v);
    }

    // O(log^3 N) amortized -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        if (v > pointGet(i)) set(1, 0, n - 1, i, v);
    }

    // O(log^3 N) amortized -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        if (v < pointGet(i)) set(1, 0, n - 1, i, v);
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(agg(sides.front(), 1, 0, n - 1, i, i).sum);
    }

    // O(logN) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return agg(sides.front(), 1, 0, n - 1, l, r).sum;
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return sm[1]; }

    // O(logN) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMax(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return D * low(1, 0, n - 1, l, r);
    }

    // O(1) -- max of the whole array
    S maxAll() const { return D * e[1]; }

    // O(logN) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S maxSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSubarraySum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 3);
    }

    // O(logN) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 1);
    }

    // O(logN) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 2);
    }

    // O(logN) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S minSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSubarraySum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 3);
    }

    // O(logN) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 1);
    }

    // O(logN) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 2);
    }

    void values(int x, int tl, int tr, vector<T>& out) {
        if (tl == tr) {
            out.push_back(T(sm[x]));
            return;
        }
        push(x);
        int tm = (tl + tr) / 2;
        values(2 * x, tl, tm, out), values(2 * x + 1, tm + 1, tr, out);
    }

    // O(N) -- the whole array as it is now
    vector<T> getAll() {
        vector<T> out;
        values(1, 0, n - 1, out);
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
// (ChminSubarraySums) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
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
    ChminSubarraySums<T> nodeSeg;  // the node values, in position order
    ChminSubarraySums<T> edgeSeg;  // each edge's weight, at its lower end's position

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

    // O(log^3 n) -- val(node) = x
    LEETCODE_NO_SANITIZE void nodeAssign(int node, T x) {
        if (node < lo || node > hi) bad("nodeAssign");
        nodeSeg.pointAssign(pos[node], x);
    }

    // O(log^3 n) -- val(node) += x
    LEETCODE_NO_SANITIZE void nodeAdd(int node, T x) {
        if (node < lo || node > hi) bad("nodeAdd");
        nodeSeg.pointAdd(pos[node], x);
    }

    // O(log^3 n) -- val(node) = max(val, x)
    LEETCODE_NO_SANITIZE void nodeChmax(int node, T x) {
        if (node < lo || node > hi) bad("nodeChmax");
        nodeSeg.pointChmax(pos[node], x);
    }

    // O(log^3 n) -- val(node) = min(val, x)
    LEETCODE_NO_SANITIZE void nodeChmin(int node, T x) {
        if (node < lo || node > hi) bad("nodeChmin");
        nodeSeg.pointChmin(pos[node], x);
    }

    // O(n) -- every node's value, shaped like vals: res[node] is node's value (res[0] unused when nodes are 1..n)
    LEETCODE_NO_SANITIZE auto nodeGetAll() {
        auto a = nodeSeg.getAll();
        vector<typename decltype(a)::value_type> res(hi + 1);
        for (int v = lo; v <= hi; v++) res[v] = a[pos[v]];
        return res;
    }

    // O(log^3 n * log n) -- val = min(val, x) for every node on the path a..b
    LEETCODE_NO_SANITIZE void nodePathChmin(int a, int b, T x) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathChmin");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            nodeSeg.rangeChmin(pos[head[a]], pos[a], x);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l <= r) nodeSeg.rangeChmin(l, r, x);
        else nodeSeg.rangeChmin(r, l, x);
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

    // O(log^2 n) -- max node value on the path a..b
    LEETCODE_NO_SANITIZE auto nodePathMax(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMax");
        using R = decltype(nodeSeg.rangeMax(0, 0));
        R res = numeric_limits<R>::lowest();
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            R v = nodeSeg.rangeMax(pos[head[a]], pos[a]);
            if (v > res) res = v;
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) {
            int t = l;
            l = r, r = t;
        }
        R v = nodeSeg.rangeMax(l, r);
        if (v > res) res = v;
        return res;
    }

    // O(log^2 n) -- max sum of a non-empty stretch of the path a..b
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

    // O(log^2 n) -- min sum of a non-empty stretch of the path a..b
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

    // O(log^2 n) -- max sum of a prefix of the path a -> b (a stretch starting at a)
    LEETCODE_NO_SANITIZE auto nodePathMaxPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMaxPrefixSum");
        return nodeMaxPrefixSum(a, b);
    }

    // O(log^2 n) -- max sum of a suffix of the path a -> b (a stretch ending at b)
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

    // O(log^2 n) -- min sum of a prefix of the path a -> b (a stretch starting at a)
    LEETCODE_NO_SANITIZE auto nodePathMinPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMinPrefixSum");
        return nodeMinPrefixSum(a, b);
    }

    // O(log^2 n) -- min sum of a suffix of the path a -> b (a stretch ending at b)
    LEETCODE_NO_SANITIZE auto nodePathMinSuffixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMinSuffixSum");
        return nodeMinPrefixSum(b, a);
    }

    // O(log^3 n) -- val = min(val, x) for every node in node's subtree
    LEETCODE_NO_SANITIZE void nodeSubtreeChmin(int node, T x) {
        if (node < lo || node > hi) bad("nodeSubtreeChmin");
        int l = pos[node];
        nodeSeg.rangeChmin(l, l + sz[node] - 1, x);
    }

    // O(log n) -- sum of the node values in node's subtree
    LEETCODE_NO_SANITIZE auto nodeSubtreeSum(int node) {
        if (node < lo || node > hi) bad("nodeSubtreeSum");
        int l = pos[node];
        return nodeSeg.rangeSum(l, l + sz[node] - 1);
    }

    // O(log n) -- max node value in node's subtree
    LEETCODE_NO_SANITIZE auto nodeSubtreeMax(int node) {
        if (node < lo || node > hi) bad("nodeSubtreeMax");
        int l = pos[node];
        return nodeSeg.rangeMax(l, l + sz[node] - 1);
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

    // O(log^3 n) -- weight(a - b) = w; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeAssign(int a, int b, T w) {
        edgeSeg.pointAssign(edgeAt("edgeAssign", a, b), w);
    }

    // O(log^3 n) -- weight(a - b) += w; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeAdd(int a, int b, T w) {
        edgeSeg.pointAdd(edgeAt("edgeAdd", a, b), w);
    }

    // O(log^3 n) -- weight(a - b) = max(weight, w); a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeChmax(int a, int b, T w) {
        edgeSeg.pointChmax(edgeAt("edgeChmax", a, b), w);
    }

    // O(log^3 n) -- weight(a - b) = min(weight, w); a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeChmin(int a, int b, T w) {
        edgeSeg.pointChmin(edgeAt("edgeChmin", a, b), w);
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

    // O(log^3 n * log n) -- weight = min(weight, w) for every edge on the path a..b
    LEETCODE_NO_SANITIZE void edgePathChmin(int a, int b, T w) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathChmin");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            edgeSeg.rangeChmin(pos[head[a]], pos[a], w);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l < r) edgeSeg.rangeChmin(l + 1, r, w);  // (the lca's own position is the edge above it)
        else if (l > r) edgeSeg.rangeChmin(r + 1, l, w);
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

    // O(log^2 n) -- max edge weight on the path a..b; the smallest value of its type when a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMax(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMax");
        using R = decltype(edgeSeg.rangeMax(0, 0));
        R res = numeric_limits<R>::lowest();
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            R v = edgeSeg.rangeMax(pos[head[a]], pos[a]);
            if (v > res) res = v;
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) {
            int t = l;
            l = r, r = t;
        }
        if (l < r) {  // (the lca's own position is the edge above it)
            R v = edgeSeg.rangeMax(l + 1, r);
            if (v > res) res = v;
        }
        return res;
    }

    // O(log^2 n) -- max sum of a non-empty stretch of the path a..b; the smallest value of its type when a == b (no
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

    // O(log^2 n) -- min sum of a non-empty stretch of the path a..b; the largest value of its type when a == b (no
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

    // O(log^2 n) -- max sum of a prefix of the path a -> b (a stretch starting at a); the smallest value of its type
    // when a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMaxPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMaxPrefixSum");
        return edgeMaxPrefixSum(a, b);
    }

    // O(log^2 n) -- max sum of a suffix of the path a -> b (a stretch ending at b); the smallest value of its type when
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

    // O(log^2 n) -- min sum of a prefix of the path a -> b (a stretch starting at a); the largest value of its type
    // when a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMinPrefixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMinPrefixSum");
        return edgeMinPrefixSum(a, b);
    }

    // O(log^2 n) -- min sum of a suffix of the path a -> b (a stretch ending at b); the largest value of its type when
    // a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMinSuffixSum(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMinSuffixSum");
        return edgeMinPrefixSum(b, a);
    }

    // O(log^3 n) -- weight = min(weight, w) for every edge in node's subtree
    LEETCODE_NO_SANITIZE void edgeSubtreeChmin(int node, T w) {
        if (node < lo || node > hi) bad("edgeSubtreeChmin");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        if (l > r) return;
        edgeSeg.rangeChmin(l, r, w);
    }

    // O(log n) -- sum of the edge weights in node's subtree; 0 when node is a leaf (no edges)
    LEETCODE_NO_SANITIZE auto edgeSubtreeSum(int node) {
        if (node < lo || node > hi) bad("edgeSubtreeSum");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        using R = decltype(edgeSeg.rangeSum(0, 0));
        if (l > r) return R(0);
        return edgeSeg.rangeSum(l, r);
    }

    // O(log n) -- max edge weight in node's subtree; the smallest value of its type when node is a leaf (no edges)
    LEETCODE_NO_SANITIZE auto edgeSubtreeMax(int node) {
        if (node < lo || node > hi) bad("edgeSubtreeMax");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        using R = decltype(edgeSeg.rangeMax(0, 0));
        if (l > r) return numeric_limits<R>::lowest();
        return edgeSeg.rangeMax(l, r);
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
