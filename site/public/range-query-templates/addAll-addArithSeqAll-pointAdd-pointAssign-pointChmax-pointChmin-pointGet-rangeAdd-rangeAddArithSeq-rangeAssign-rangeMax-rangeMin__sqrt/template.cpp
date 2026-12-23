// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-addArithSeqAll-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAddArithSeq-rangeAssign-rangeMax-rangeMin__sqrt/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll addArithSeqAll getAll maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAddArithSeq rangeAssign rangeMax rangeMin
// @data-structure-type: sqrt
// @complexities:
//   addAll: 1
//   addArithSeqAll: 1
//   getAll: N
//   maxAll: sqrt(NlogN)
//   minAll: sqrt(NlogN)
//   pointAdd: sqrt(NlogN)
//   pointAssign: sqrt(NlogN)
//   pointChmax: sqrt(NlogN)
//   pointChmin: sqrt(NlogN)
//   pointGet: 1
//   rangeAdd: sqrt(NlogN)
//   rangeAddArithSeq: sqrt(NlogN)
//   rangeAssign: sqrt(NlogN)
//   rangeMax: sqrt(NlogN)
//   rangeMin: sqrt(NlogN)
//   build: N
// @memory:
//   layout: none
//   node: A[1*N] up[1*N] lo[1*N]
//   tags: bs[1*sqrt(N/logN)] bc[1*sqrt(N/logN)] isSet[1*sqrt(N/logN)] setV[1*sqrt(N/logN)]
//   other: none
//   note: blocks of about sqrt(N log N) values, each with its hull and a pending slope and constant, and a pending rangeAssign

// Range max / min with rangeAddArithSeq(l, r, start, step) (a[l] += start, a[l + 1] += start + step, ...), rangeAdd,
// addAll, addArithSeqAll, rangeAssign and point updates, steps of any sign in any order, in the least memory.
// Why: view a[i] as the point (i, a[i]). Blocks of about sqrt(N log N): each keeps base values A, a pending slope bs
// and constant bc (a[i] = A[i] + (bs + gs) * i + bc + g, where gs and g are pending for every block), and the hull of
// its
// points (i, A[i]), which a progression on the whole block doesn't change. An update tags the blocks it covers whole
// and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of the whole ones.
// A block covered by rangeAssign is marked "every base value is setV" (its best is then one of its ends) until a later
// update cuts it.
// Each block's hull is stored in place: block b's upper hull is up[b * B .. b * B + upLen[b]). T: int, long long, ...;
// values are kept in S (long long for small T); hull tests use __int128.
template <typename T>
struct SqrtArithSeqHulls {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n, B, nb;
    vector<S> A, bs, bc;  // a[i] = A[i] + (bs[b] + gs) * i + bc[b] + g for i in block b
    S g = 0, gs = 0;  // pending constant and slope of every block (addAll, addArithSeqAll)
    vector<char> isSet;  // a block whose base values are all setV (rangeAssign)
    vector<S> setV;
    vector<int> up, upLen;
    vector<int> lo, loLen;

    // O(N)
    explicit SqrtArithSeqHulls(const vector<T>& a) : n((int)a.size()), A(a.begin(), a.end()) {
        int bits = 0;
        while ((1 << bits) <= n) bits++;
        B = max(1, (int)sqrt((double)n * bits));  // block length
        nb = (n + B - 1) / B;
        bs.assign(nb, 0), bc.assign(nb, 0);
        isSet.assign(nb, 0), setV.assign(nb, 0);
        up.assign(n, 0), upLen.assign(nb, 0);
        lo.assign(n, 0), loLen.assign(nb, 0);
        for (int b = 0; b < nb; b++) hulls(b);
    }

    // block b's upper (sign 1) or lower (sign -1) hull of the points (i, A[i]), written to h from index b * B
    void hullOf(int b, int sign, vector<int>& h, vector<int>& len) {
        int start = b * B, k = start;
        for (int i = start; i < min(n, start + B); i++) {
            // drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while (k - start >= 2) {
                int p = h[k - 2], q = h[k - 1];
                __int128 cr = (__int128)(q - p) * (A[i] - A[p]) - (__int128)(A[q] - A[p]) * (i - p);
                if (sign > 0 ? cr >= 0 : cr <= 0) k--;
                else break;
            }
            h[k++] = i;
        }
        len[b] = k - start;
    }

    void hulls(int b) {
        hullOf(b, 1, up, upLen);
        hullOf(b, -1, lo, loLen);
    }

    // fold block b's pending assign, slope and constant into A
    void flush(int b) {
        int st = b * B, en = min(n, (b + 1) * B);
        if (isSet[b]) {
            for (int i = st; i < en; i++) A[i] = setV[b];
            isSet[b] = 0;
        }
        if (!bs[b] && !bc[b]) return;
        for (int i = st; i < en; i++) A[i] += bs[b] * i + bc[b];
        bs[b] = bc[b] = 0;
    }

    // a[i] now
    S at(int i) const {
        int b = i / B;
        return (isSet[b] ? setV[b] : A[i]) + (bs[b] + gs) * i + bc[b] + g;
    }

    // max (sign 1) / min (sign -1) over block b
    S best(int b, int sign) const {
        if (isSet[b]) {  // a line: one of its ends
            S u = at(b * B), v = at(min(n, (b + 1) * B) - 1);
            return sign > 0 ? max(u, v) : min(u, v);
        }
        const vector<int>& h = sign > 0 ? up : lo;
        const vector<int>& len = sign > 0 ? upLen : loLen;
        int lo_ = b * B, hi_ = b * B + len[b] - 1;
        S d = bs[b] + gs;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = A[j] - A[i] + d * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        return at(h[lo_]);
    }

    // max / min over l..r
    S rangeBest(int l, int r, int sign) const {
        S res = at(l);
        auto take = [&](S v) {
            if (sign > 0 ? v > res : v < res) res = v;
        };
        int bl = l / B, br = r / B;
        if (bl == br) {
            for (int i = l + 1; i <= r; i++) take(at(i));
            return res;
        }
        for (int i = l + 1; i < (bl + 1) * B; i++) take(at(i));
        for (int b = bl + 1; b < br; b++) take(best(b, sign));
        for (int i = br * B; i <= r; i++) take(at(i));
        return res;
    }

    // a[i] += c + s * i on l..r
    void addSeq(int l, int r, S c, S s) {
        int bl = l / B, br = r / B;
        auto cut = [&](int b) {  // a cut block: change A itself, then rebuild its hulls
            flush(b);
            for (int i = max(l, b * B); i < min(r + 1, (b + 1) * B); i++) A[i] += c + s * i;
            hulls(b);
        };
        cut(bl);
        if (br != bl) cut(br);
        for (int b = bl + 1; b < br; b++) bs[b] += s, bc[b] += c;  // covered whole
    }

    // a[i] = v on l..r
    void assignRange(int l, int r, S v) {
        int bl = l / B, br = r / B;
        auto cut = [&](int b) {  // a cut block: write A itself (net of the pending gs and g), rebuild its hulls
            flush(b);
            for (int i = max(l, b * B); i < min(r + 1, (b + 1) * B); i++) A[i] = v - g - gs * i;
            hulls(b);
        };
        cut(bl);
        if (br != bl) cut(br);
        for (int b = bl + 1; b < br; b++) isSet[b] = 1, setV[b] = v - g, bs[b] = -gs, bc[b] = 0;  // covered whole
    }

    // O(sqrt(NlogN)) -- a[l] += start, a[l + 1] += start + step, ..., a[r] += start + step * (r - l) (any signs);
    // needs 0 <= l <= r < n, else throws out_of_range
    void rangeAddArithSeq(int l, int r, T start, T step) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAddArithSeq: needs 0 <= l <= r < n");
        addSeq(l, r, S(start) - S(step) * l, step);
    }

    // O(sqrt(NlogN)) -- a[i] += v for l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        addSeq(l, r, v, 0);
    }

    // O(1) -- a[i] += v for every i
    void addAll(T v) { g += v; }

    // O(1) -- a[i] += start + step * i for every i
    void addArithSeqAll(T start, T step) { g += start, gs += step; }

    // O(sqrt(NlogN)) -- a[i] = v for l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    void rangeAssign(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAssign: needs 0 <= l <= r < n");
        assignRange(l, r, v);
    }

    // O(sqrt(NlogN)) -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        addSeq(i, i, v, 0);
    }

    // O(sqrt(NlogN)) -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        addSeq(i, i, S(v) - at(i), 0);
    }

    // O(sqrt(NlogN)) -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        S cur = at(i);
        if (v > cur) addSeq(i, i, S(v) - cur, 0);
    }

    // O(sqrt(NlogN)) -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        S cur = at(i);
        if (v < cur) addSeq(i, i, S(v) - cur, 0);
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(at(i));
    }

    // O(sqrt(NlogN)) -- max of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMax(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMax: needs 0 <= l <= r < n");
        return rangeBest(l, r, 1);
    }

    // O(sqrt(NlogN)) -- max of the whole array
    S maxAll() const {
        S res = best(0, 1);
        for (int b = 1; b < nb; b++) res = max(res, best(b, 1));
        return res;
    }

    // O(sqrt(NlogN)) -- min of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeMin(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeMin: needs 0 <= l <= r < n");
        return rangeBest(l, r, -1);
    }

    // O(sqrt(NlogN)) -- min of the whole array
    S minAll() const {
        S res = best(0, -1);
        for (int b = 1; b < nb; b++) res = min(res, best(b, -1));
        return res;
    }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(at(i));
        return out;
    }
};
