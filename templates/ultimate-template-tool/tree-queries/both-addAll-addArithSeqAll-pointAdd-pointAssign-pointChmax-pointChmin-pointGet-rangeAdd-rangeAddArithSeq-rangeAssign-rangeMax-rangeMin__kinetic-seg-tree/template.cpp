// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/tree-queries/both-addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin__kinetic-seg-tree/template.cpp
// The range structure inside is https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin__kinetic-seg-tree/template.cpp
// @operations: countAtDepthInSubtree depth edgeAdd edgeAssign edgeChmax edgeChmin edgeGet edgeGetAll edgePathAdd edgePathAddArithSeq edgePathAssign edgePathMax edgePathMin edgeSubtreeAdd edgeSubtreeAssign edgeSubtreeMax edgeSubtreeMin isAncestor isOnPath kthAncestor kthNodeOnPath lca lcaRootedAt median nextNodeOnPath nodeAdd nodeAssign nodeChmax nodeChmin nodeGet nodeGetAll nodePathAdd nodePathAddArithSeq nodePathAssign nodePathMax nodePathMin nodeSubtreeAdd nodeSubtreeAssign nodeSubtreeMax nodeSubtreeMin parent parentRootedAt pathIntersection pathNodes subtreeSize subtreeSizeRootedAt unweightedDist unweightedDistBetweenPaths unweightedDistToPath
// @data-structure-type: kinetic-seg-tree
// @complexities:
//   countAtDepthInSubtree: log(N)
//   depth: 1
//   edgeAdd: log^2(N) amortized
//   edgeAssign: log^2(N) amortized
//   edgeChmax: log^2(N) amortized
//   edgeChmin: log^2(N) amortized
//   edgeGet: log(N)
//   edgeGetAll: N
//   edgePathAdd: log^3(N) amortized
//   edgePathAddArithSeq: log^3(N) amortized †
//   edgePathAssign: log^3(N) amortized
//   edgePathMax: log^2(N)
//   edgePathMin: log^2(N)
//   edgeSubtreeAdd: log^2(N) amortized
//   edgeSubtreeAssign: log^2(N) amortized
//   edgeSubtreeMax: log(N)
//   edgeSubtreeMin: log(N)
//   isAncestor: 1
//   isOnPath: log(N)
//   kthAncestor: log(N)
//   kthNodeOnPath: log(N)
//   lca: log(N)
//   lcaRootedAt: log(N)
//   median: log(N)
//   nextNodeOnPath: log(N)
//   nodeAdd: log^2(N) amortized
//   nodeAssign: log^2(N) amortized
//   nodeChmax: log^2(N) amortized
//   nodeChmin: log^2(N) amortized
//   nodeGet: log(N)
//   nodeGetAll: N
//   nodePathAdd: log^3(N) amortized
//   nodePathAddArithSeq: log^3(N) amortized †
//   nodePathAssign: log^3(N) amortized
//   nodePathMax: log^2(N)
//   nodePathMin: log^2(N)
//   nodeSubtreeAdd: log^2(N) amortized
//   nodeSubtreeAssign: log^2(N) amortized
//   nodeSubtreeMax: log(N)
//   nodeSubtreeMin: log(N)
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
//   note: from the range structure inside: † only while your rangeAddArithSeq / addArithSeqAll steps keep one sign (all >= 0, or all <= 0; the tree starts set up for >= 0); each switch of the step's sign rebuilds the whole tree, O(N), so steps whose sign switches often make every add O(N) (use the hull bridge template then). The log^2(N) amortized bounds are proven: with slopes rising left to right, a node's winner only moves one way under adds that cover it, and an update on part of the array can undo that only in the O(log N) nodes it cuts. An add over the whole array costs O(1) plus those moves, O(N log N) in total over the whole run
// @memory:
//   layout: 4n-recursive
//   node: mxI[8*N] mxV[8*N] mxM[8*N] mnI[8*N] mnV[8*N] mnM[8*N]
//   tags: heat[8*N] add[8*N] asg[8*N] asv[8*N]
//   other: par[1*N] dep[1*N] sz[1*N] head[1*N] pos[1*N] order[1*N] depthPos[1*N] depthStart[1*N]
//   note: per node and per side: the winner's index, its value now, and its melt (the heat left before a winner below changes); tags: pending heat and constant, and a pending rangeAssign before them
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

// Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
// addAll, addArithSeqAll, rangeAssign and point updates, with fast queries.
// Speed depends on the SIGNS of your rangeAddArithSeq steps (any sign is allowed and always correct):
//   - steps that keep one sign (all >= 0, or all <= 0; a step of 0 is a plain add): O(log^2 N) amortized each
//   - each switch of the step's sign: one extra O(N) rebuild
//   - steps whose sign switches often (worst: alternating): O(N) per add, so use the hull bridge template instead
// The tree starts set up for steps >= 0, so a first step < 0 counts as a switch.
// Why: treat a[i] as a line with slope i: a progression add raises the lines on l..r by step times their slope ("heat")
// plus a constant. Each node keeps its winner (the index of its max / min) and melt = how much more heat it takes
// before some winner below it changes; heat below a node's melt, and any constant, is just a lazy tag. Two lines cross
// once, so while the heat only grows (one sign) each pair swaps at most once, which bounds the work; for steps of the
// other sign the tree is rebuilt with slopes -i.
// rangeAssign makes a whole node equal: its winner is then the steepest line (max) or the flattest
// (min), which no heat ever changes.
// T: int, long long, ...; values are kept in S (long long for small T); crossing points use __int128.
template <typename T>
struct KineticArithSeqTree {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    static constexpr S INF = numeric_limits<S>::max();  // a leaf's melt: no heat changes a single line's winner
    int n, sgn;
    vector<S> heat, add;  // pending heat for the children (each line rises by heat * its slope) and pending constant
    vector<int> mxI;
    vector<S> mxV, mxM;  // max: winner index, its value, melt
    vector<int> mnI;
    vector<S> mnV, mnM;  // the same for the min
    vector<char> asg;  // a pending rangeAssign for the children (before the heat and constant) ...
    vector<S> asv;  // ... and its value

    // O(N)
    explicit KineticArithSeqTree(const vector<T>& a) : n((int)a.size()) { reset(vector<S>(a.begin(), a.end()), 1); }

    // build over vals, for steps of sign sg (slopes sg * i)
    void reset(const vector<S>& vals, int sg) {
        sgn = sg;
        heat.assign(4 * n, 0), add.assign(4 * n, 0);
        mxI.assign(4 * n, 0), mxV.assign(4 * n, 0), mxM.assign(4 * n, 0);
        mnI.assign(4 * n, 0), mnV.assign(4 * n, 0), mnM.assign(4 * n, 0);
        asg.assign(4 * n, 0), asv.assign(4 * n, 0);
        build(1, 0, n - 1, vals);
    }

    void build(int x, int tl, int tr, const vector<S>& vals) {
        if (tl == tr) {
            mxI[x] = tl, mxV[x] = vals[tl], mxM[x] = INF;
            mnI[x] = tl, mnV[x] = vals[tl], mnM[x] = INF;
            return;
        }
        int tm = (tl + tr) / 2;
        build(2 * x, tl, tm, vals);
        build(2 * x + 1, tm + 1, tr, vals);
        pull(x);
    }

    S slope(int i) const { return S(sgn) * i; }

    // every line under x rises by h * slope + c
    void apply(int x, S h, S c) {
        mxV[x] += slope(mxI[x]) * h + c;
        if (mxM[x] != INF) mxM[x] -= h;
        mnV[x] += slope(mnI[x]) * h + c;
        if (mnM[x] != INF) mnM[x] -= h;
        heat[x] += h, add[x] += c;
    }

    // every value under x becomes v
    void setAll(int x, int tl, int tr, S v) {
        mxI[x] = sgn > 0 ? tr : tl, mxV[x] = v, mxM[x] = INF;  // (ties: the steeper line)
        mnI[x] = sgn > 0 ? tl : tr, mnV[x] = v, mnM[x] = INF;  // (ties: the flatter line)
        heat[x] = add[x] = 0, asg[x] = 1, asv[x] = v;
    }

    void push(int x, int tl, int tr) {
        if (asg[x]) {  // the assign came first, then the heat and constant
            int tm = (tl + tr) / 2;
            setAll(2 * x, tl, tm, asv[x]), setAll(2 * x + 1, tm + 1, tr, asv[x]), asg[x] = 0;
        }
        if (heat[x] || add[x]) {
            apply(2 * x, heat[x], add[x]), apply(2 * x + 1, heat[x], add[x]);
            heat[x] = add[x] = 0;
        }
    }

    // how much more heat until a line `gap` behind, `faster` steeper per unit of heat, catches up (rounded up)
    static S catchUp(__int128 gap, S faster) {
        __int128 t = (gap + faster - 1) / faster;
        return t >= (__int128)INF ? INF : S(t);
    }

    void pull(int x) {
        int L = 2 * x, R = 2 * x + 1;
        {  // max: the larger value wins, on a tie the steeper line (it stays ahead as heat grows)
            bool left = mxV[L] > mxV[R] || (mxV[L] == mxV[R] && slope(mxI[L]) >= slope(mxI[R]));
            int w = left ? L : R, o = left ? R : L;
            mxI[x] = mxI[w], mxV[x] = mxV[w];
            mxM[x] = min(mxM[L], mxM[R]);
            S kw = slope(mxI[w]), ko = slope(mxI[o]);
            if (ko > kw) mxM[x] = min(mxM[x], catchUp((__int128)mxV[w] - mxV[o], ko - kw));
        }
        {  // min: the smaller value wins, on a tie the flatter line
            bool left = mnV[L] < mnV[R] || (mnV[L] == mnV[R] && slope(mnI[L]) <= slope(mnI[R]));
            int w = left ? L : R, o = left ? R : L;
            mnI[x] = mnI[w], mnV[x] = mnV[w];
            mnM[x] = min(mnM[L], mnM[R]);
            S kw = slope(mnI[w]), ko = slope(mnI[o]);
            if (ko < kw) mnM[x] = min(mnM[x], catchUp((__int128)mnV[o] - mnV[w], kw - ko));
        }
    }

    // lines on l..r rise by h * slope + c (h >= 0)
    void heatUp(int x, int tl, int tr, int l, int r, S h, S c) {
        if (r < tl || tr < l) return;
        if (l <= tl && tr <= r && h < mxM[x] && h < mnM[x]) {  // (no winner below x changes)
            apply(x, h, c);
            return;
        }
        push(x, tl, tr);  // (a leaf never gets here: its melt is infinite)
        int tm = (tl + tr) / 2;
        heatUp(2 * x, tl, tm, l, r, h, c);
        heatUp(2 * x + 1, tm + 1, tr, l, r, h, c);
        pull(x);
    }

    // every value in l..r becomes v
    void assign(int x, int tl, int tr, int l, int r, S v) {
        if (r < tl || tr < l) return;
        if (l <= tl && tr <= r) return setAll(x, tl, tr, v);
        push(x, tl, tr);
        int tm = (tl + tr) / 2;
        assign(2 * x, tl, tm, l, r, v), assign(2 * x + 1, tm + 1, tr, l, r, v);
        pull(x);
    }

    // max (sign 1) / min (sign -1) over l..r, V = mxV / mnV
    S query(int x, int tl, int tr, int l, int r, const vector<S>& V, int sign) {
        if (l <= tl && tr <= r) return V[x];
        push(x, tl, tr);
        int tm = (tl + tr) / 2;
        if (r <= tm) return query(2 * x, tl, tm, l, r, V, sign);
        if (l > tm) return query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        S a = query(2 * x, tl, tm, l, r, V, sign), b = query(2 * x + 1, tm + 1, tr, l, r, V, sign);
        return (sign > 0 ? a >= b : a <= b) ? a : b;
    }

    // every a[i] now (pushes every tag down)
    void values(int x, int tl, int tr, vector<S>& out) {
        if (tl == tr) {
            out.push_back(mxV[x]);
            return;
        }
        push(x, tl, tr);
        int tm = (tl + tr) / 2;
        values(2 * x, tl, tm, out);
        values(2 * x + 1, tm + 1, tr, out);
    }

    // O(log^2 N) amortized -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l), while
    // your steps keep one sign; a switch of the step's sign rebuilds, O(N); needs 0 <= l <= r < n, else throws
    // out_of_range
    void rangeAddArithSeq(int l, int r, T start, T step) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAddArithSeq: needs 0 <= l <= r < n");
        S st = step;
        if (st && (st > 0) != (sgn > 0)) {  // the other sign: rebuild with flipped slopes, O(N)
            vector<S> vals;
            values(1, 0, n - 1, vals);
            reset(vals, -sgn);
        }
        heatUp(1, 0, n - 1, l, r, st > 0 ? st : -st, S(start) - st * l);
    }

    // O(log^2 N) amortized -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        heatUp(1, 0, n - 1, l, r, 0, v);
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { apply(1, 0, v); }

    // O(log^2 N) amortized -- a[i] += start + step * i for every i (rangeAddArithSeq(0, n - 1, start, step): the same
    // sign rule for step)
    void addArithSeqAll(T start, T step) { rangeAddArithSeq(0, n - 1, start, step); }

    // O(log^2 N) amortized -- a[i] = v for l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    void rangeAssign(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAssign: needs 0 <= l <= r < n");
        assign(1, 0, n - 1, l, r, v);
    }

    // O(log^2 N) amortized -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        heatUp(1, 0, n - 1, i, i, 0, v);
    }

    // O(log^2 N) amortized -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        heatUp(1, 0, n - 1, i, i, 0, S(v) - pointGet(i));
    }

    // O(log^2 N) amortized -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        S cur = pointGet(i);
        if (v > cur) heatUp(1, 0, n - 1, i, i, 0, S(v) - cur);
    }

    // O(log^2 N) amortized -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        S cur = pointGet(i);
        if (v < cur) heatUp(1, 0, n - 1, i, i, 0, S(v) - cur);
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(query(1, 0, n - 1, i, i, mxV, 1));
    }

    // O(logN) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMax(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return query(1, 0, n - 1, l, r, mxV, 1);
    }

    // O(1) -- max of the whole array
    S maxAll() const { return mxV[1]; }

    // O(logN) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMin(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        return query(1, 0, n - 1, l, r, mnV, -1);
    }

    // O(1) -- min of the whole array
    S minAll() const { return mnV[1]; }

    // O(N) -- the whole array as it is now
    vector<T> getAll() {
        vector<S> v;
        values(1, 0, n - 1, v);
        return vector<T>(v.begin(), v.end());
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
// (KineticArithSeqTree) sit over those positions: nodeSeg holds each node's value at its position, edgeSeg each edge's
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
    KineticArithSeqTree<T> nodeSeg;  // the node values, in position order
    KineticArithSeqTree<T> edgeSeg;  // each edge's weight, at its lower end's position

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

    // O(log^2 n) -- val(node) = x
    LEETCODE_NO_SANITIZE void nodeAssign(int node, T x) {
        if (node < lo || node > hi) bad("nodeAssign");
        nodeSeg.pointAssign(pos[node], x);
    }

    // O(log^2 n) -- val(node) += x
    LEETCODE_NO_SANITIZE void nodeAdd(int node, T x) {
        if (node < lo || node > hi) bad("nodeAdd");
        nodeSeg.pointAdd(pos[node], x);
    }

    // O(log^2 n) -- val(node) = max(val, x)
    LEETCODE_NO_SANITIZE void nodeChmax(int node, T x) {
        if (node < lo || node > hi) bad("nodeChmax");
        nodeSeg.pointChmax(pos[node], x);
    }

    // O(log^2 n) -- val(node) = min(val, x)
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

    // O(log^3 n) -- val = x for every node on the path a..b
    LEETCODE_NO_SANITIZE void nodePathAssign(int a, int b, T x) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathAssign");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            nodeSeg.rangeAssign(pos[head[a]], pos[a], x);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l <= r) nodeSeg.rangeAssign(l, r, x);
        else nodeSeg.rangeAssign(r, l, x);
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

    // O(log^2 n) -- min node value on the path a..b
    LEETCODE_NO_SANITIZE auto nodePathMin(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathMin");
        using R = decltype(nodeSeg.rangeMin(0, 0));
        R res = numeric_limits<R>::max();
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            R v = nodeSeg.rangeMin(pos[head[a]], pos[a]);
            if (v < res) res = v;
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) {
            int t = l;
            l = r, r = t;
        }
        R v = nodeSeg.rangeMin(l, r);
        if (v < res) res = v;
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

    // O(log^3 n) -- walking a -> b, the nodes get start, start + step, start + 2 * step, ... added
    LEETCODE_NO_SANITIZE void nodePathAddArithSeq(int a, int b, T start, T step) {
        if (a < lo || a > hi || b < lo || b > hi) bad("nodePathAddArithSeq");
        long long done = 0;  // how many nodes of the walk already have their term
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                nodeSeg.rangeAddArithSeq(l, r, start + (T)(done + r - l) * step, -step);
                done += r - l + 1;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] >= pos[b]) {  // the piece holding the lca: b is the top
            int l = pos[b], r = pos[a];
            nodeSeg.rangeAddArithSeq(l, r, start + (T)(done + r - l) * step, -step);
            done += r - l + 1;
        } else {
            int l = pos[a], r = pos[b];
            nodeSeg.rangeAddArithSeq(l, r, start + (T)done * step, step);
            done += r - l + 1;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            nodeSeg.rangeAddArithSeq(l, r, start + (T)done * step, step);
            done += r - l + 1;
        }
    }

    // O(log^2 n) -- val = x for every node in node's subtree
    LEETCODE_NO_SANITIZE void nodeSubtreeAssign(int node, T x) {
        if (node < lo || node > hi) bad("nodeSubtreeAssign");
        int l = pos[node];
        nodeSeg.rangeAssign(l, l + sz[node] - 1, x);
    }

    // O(log^2 n) -- val += x for every node in node's subtree
    LEETCODE_NO_SANITIZE void nodeSubtreeAdd(int node, T x) {
        if (node < lo || node > hi) bad("nodeSubtreeAdd");
        int l = pos[node];
        nodeSeg.rangeAdd(l, l + sz[node] - 1, x);
    }

    // O(log n) -- min node value in node's subtree
    LEETCODE_NO_SANITIZE auto nodeSubtreeMin(int node) {
        if (node < lo || node > hi) bad("nodeSubtreeMin");
        int l = pos[node];
        return nodeSeg.rangeMin(l, l + sz[node] - 1);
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

    // O(log^2 n) -- weight(a - b) = w; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeAssign(int a, int b, T w) {
        edgeSeg.pointAssign(edgeAt("edgeAssign", a, b), w);
    }

    // O(log^2 n) -- weight(a - b) += w; a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeAdd(int a, int b, T w) {
        edgeSeg.pointAdd(edgeAt("edgeAdd", a, b), w);
    }

    // O(log^2 n) -- weight(a - b) = max(weight, w); a and b are the edge's two ends, in either order
    LEETCODE_NO_SANITIZE void edgeChmax(int a, int b, T w) {
        edgeSeg.pointChmax(edgeAt("edgeChmax", a, b), w);
    }

    // O(log^2 n) -- weight(a - b) = min(weight, w); a and b are the edge's two ends, in either order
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

    // O(log^3 n) -- weight = w for every edge on the path a..b
    LEETCODE_NO_SANITIZE void edgePathAssign(int a, int b, T w) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathAssign");
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            edgeSeg.rangeAssign(pos[head[a]], pos[a], w);
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l < r) edgeSeg.rangeAssign(l + 1, r, w);  // (the lca's own position is the edge above it)
        else if (l > r) edgeSeg.rangeAssign(r + 1, l, w);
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

    // O(log^2 n) -- min edge weight on the path a..b; the largest value of its type when a == b (no edges)
    LEETCODE_NO_SANITIZE auto edgePathMin(int a, int b) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathMin");
        using R = decltype(edgeSeg.rangeMin(0, 0));
        R res = numeric_limits<R>::max();
        while (head[a] != head[b]) {
            if (dep[head[a]] < dep[head[b]]) {
                int t = a;
                a = b, b = t;
            }
            R v = edgeSeg.rangeMin(pos[head[a]], pos[a]);
            if (v < res) res = v;
            a = par[head[a]];
        }
        int l = pos[a], r = pos[b];
        if (l > r) {
            int t = l;
            l = r, r = t;
        }
        if (l < r) {  // (the lca's own position is the edge above it)
            R v = edgeSeg.rangeMin(l + 1, r);
            if (v < res) res = v;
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

    // O(log^3 n) -- walking a -> b, the edges get start, start + step, start + 2 * step, ... added
    LEETCODE_NO_SANITIZE void edgePathAddArithSeq(int a, int b, T start, T step) {
        if (a < lo || a > hi || b < lo || b > hi) bad("edgePathAddArithSeq");
        long long done = 0;  // how many edges of the walk already have their term
        int downs[64], m = 0;  // the chain pieces on b's side, bottom first (walked last, top first)
        while (head[a] != head[b]) {
            if (dep[head[a]] >= dep[head[b]]) {
                int l = pos[head[a]], r = pos[a];
                edgeSeg.rangeAddArithSeq(l, r, start + (T)(done + r - l) * step, -step);
                done += r - l + 1;
                a = par[head[a]];
            } else {
                downs[m++] = b;
                b = par[head[b]];
            }
        }
        if (pos[a] > pos[b]) {  // the piece holding the lca (b): its edges sit after the lca's position
            int l = pos[b] + 1, r = pos[a];
            edgeSeg.rangeAddArithSeq(l, r, start + (T)(done + r - l) * step, -step);
            done += r - l + 1;
        } else if (pos[a] < pos[b]) {
            int l = pos[a] + 1, r = pos[b];
            edgeSeg.rangeAddArithSeq(l, r, start + (T)done * step, step);
            done += r - l + 1;
        }
        while (m > 0) {
            int d = downs[--m], l = pos[head[d]], r = pos[d];
            edgeSeg.rangeAddArithSeq(l, r, start + (T)done * step, step);
            done += r - l + 1;
        }
    }

    // O(log^2 n) -- weight = w for every edge in node's subtree
    LEETCODE_NO_SANITIZE void edgeSubtreeAssign(int node, T w) {
        if (node < lo || node > hi) bad("edgeSubtreeAssign");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        if (l > r) return;
        edgeSeg.rangeAssign(l, r, w);
    }

    // O(log^2 n) -- weight += w for every edge in node's subtree
    LEETCODE_NO_SANITIZE void edgeSubtreeAdd(int node, T w) {
        if (node < lo || node > hi) bad("edgeSubtreeAdd");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        if (l > r) return;
        edgeSeg.rangeAdd(l, r, w);
    }

    // O(log n) -- min edge weight in node's subtree; the largest value of its type when node is a leaf (no edges)
    LEETCODE_NO_SANITIZE auto edgeSubtreeMin(int node) {
        if (node < lo || node > hi) bad("edgeSubtreeMin");
        int l = pos[node] + 1, r = pos[node] + sz[node] - 1;  // (l > r for a leaf: no edges below it)
        using R = decltype(edgeSeg.rangeMin(0, 0));
        if (l > r) return numeric_limits<R>::max();
        return edgeSeg.rangeMin(l, r);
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
