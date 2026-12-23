// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx pointGet rangeAdd rangeSum sumAll
// @data-structure-type: hull-bridge-tree
// @complexities:
//   addAll: 1
//   getAll: N
//   maxPrefixSum: log^2(N)
//   maxPrefixSumStartingAtIdx0: log(N)
//   maxSuffixSum: log^2(N)
//   maxSuffixSumEndingAtLastIdx: log(N)
//   minPrefixSum: log^2(N)
//   minPrefixSumStartingAtIdx0: log(N)
//   minSuffixSum: log^2(N)
//   minSuffixSumEndingAtLastIdx: log(N)
//   pointGet: log(N)
//   rangeAdd: log^2(N)
//   rangeSum: log(N)
//   sumAll: 1
//   build: N
// @memory:
//   layout: pow2-iterative
//   node: val[1*N] maxP[2*N] maxQ[2*N] maxVP[2*N] maxVQ[2*N] minP[2*N] minQ[2*N] minVP[2*N] minVQ[2*N]
//   tags: base[2*N] step[2*N]
//   other: none
//   note: per internal node and side: the bridge of its upper hull (two indices and their values); val: the leaves; tags: a progression per internal node, shared by both sides; the whole sum is kept apart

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
