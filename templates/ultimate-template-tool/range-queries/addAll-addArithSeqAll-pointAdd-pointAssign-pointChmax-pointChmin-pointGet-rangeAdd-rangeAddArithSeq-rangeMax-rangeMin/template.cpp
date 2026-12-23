// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeMax-rangeMin/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll addArithSeqAll getAll maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAddArithSeq rangeMax rangeMin
// @data-structure-type: hull-bridge-tree
// @complexities:
//   addAll: 1
//   addArithSeqAll: 1
//   getAll: N
//   maxAll: log(N)
//   minAll: log(N)
//   pointAdd: log^2(N)
//   pointAssign: log^2(N)
//   pointChmax: log^2(N)
//   pointChmin: log^2(N)
//   pointGet: log(N)
//   rangeAdd: log^2(N)
//   rangeAddArithSeq: log^2(N)
//   rangeMax: log^2(N)
//   rangeMin: log^2(N)
//   build: N
// @memory:
//   layout: pow2-iterative
//   node: val[1*N] maxP[2*N] maxQ[2*N] maxVP[2*N] maxVQ[2*N] minP[2*N] minQ[2*N] minVP[2*N] minVQ[2*N]
//   tags: base[2*N] step[2*N]
//   other: none
//   note: per internal node and side: the bridge of its upper hull (two indices and their values); val: the leaves; tags: a progression per internal node, shared by both sides

// Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
// addAll, addArithSeqAll and point updates, steps of any sign in any order.
// Why: view a[i] as the point (i, a[i]). Adding a progression to a whole node tilts all its points together, so the
// same points stay on its upper hull. Each node keeps only the bridge of its upper hull (the hull edge crossing from
// the left child to the right one, see pull) and a tag "index i gains base + step * i", so only the O(log N) nodes an
// update cuts get a new bridge, O(log N) each. A max walks down the bridges (a rising one: the max is on the right);
// T: int, long long, ...; values are kept in S (long long for small T); hull tests use __int128 (a value times two
// index gaps must fit). For faster queries while your steps keep one sign, see the kinetic template.
template <typename T>
struct ArithSeqBridgeTree {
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

    // O(N)
    explicit ArithSeqBridgeTree(const vector<T>& a) : n((int)a.size()) {
        build(vector<S>(a.begin(), a.end()));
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

    // O(log^2 N) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs); needs
    // 0 <= l <= r < n, else throws out_of_range
    void rangeAddArithSeq(int l, int r, T start, T step) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAddArithSeq: needs 0 <= l <= r < n");
        update(1, lg, l, r, S(start) - S(step) * l, step);
    }

    // O(log^2 N) -- a[i] += v for l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        update(1, lg, l, r, v, 0);
    }

    // O(1) -- a[i] += v for every i
    void addAll(T v) { apply(1, v, 0); }

    // O(1) -- a[i] += start + step * i for every i
    void addArithSeqAll(T start, T step) { apply(1, start, step); }


    // O(log^2 N) -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        update(1, lg, i, i, v, 0);
    }

    // O(log^2 N) -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        update(1, lg, i, i, S(v) - get(i), 0);
    }

    // O(log^2 N) -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        S cur = get(i);
        if (v > cur) update(1, lg, i, i, S(v) - cur, 0);
    }

    // O(log^2 N) -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        S cur = get(i);
        if (v < cur) update(1, lg, i, i, S(v) - cur, 0);
    }

    // O(logN) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(get(i));
    }

    // O(log^2 N) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMax(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return best(sides.front(), l, r);
    }

    // O(logN) -- max of the whole array
    S maxAll() const { return walk(sides.front(), 1, lg, 0, 0); }

    // O(log^2 N) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMin(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        return best(sides.back(), l, r);
    }

    // O(logN) -- min of the whole array
    S minAll() const { return walk(sides.back(), 1, lg, 0, 0); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<S> v(m);
        values(1, lg, 0, 0, v);
        return vector<T>(v.begin(), v.end());
    }
};
