// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointGet-rangeSum/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointGet rangeSum sumAll
// @data-structure-type: hull-tree
// @complexities:
//   addAll: 1
//   getAll: N
//   maxPrefixSum: log^2(N)
//   maxSubarraySum: log^2(N)
//   maxSuffixSum: log^2(N)
//   minPrefixSum: log^2(N)
//   minSubarraySum: log^2(N)
//   minSuffixSum: log^2(N)
//   pointGet: 1
//   rangeSum: 1
//   sumAll: 1
//   build: N*log(N)
// @memory:
//   layout: pow2-iterative
//   node: Q[1*N] maxPreJ[1*N*log(N)] maxSufJ[1*N*log(N)] maxBestK[1*N*log(N)] maxBestV[1*N*log(N)] maxSizes[6*N] minPreJ[1*N*log(N)] minSufJ[1*N*log(N)] minBestK[1*N*log(N)] minBestV[1*N*log(N)] minSizes[6*N]
//   tags: none
//   other: none
//   note: Q: prefix sums as built; per side and level, every node's prefix / suffix hull points (as indices into Q) and subarray hull points (length, sum), plus per node the three hull sizes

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
