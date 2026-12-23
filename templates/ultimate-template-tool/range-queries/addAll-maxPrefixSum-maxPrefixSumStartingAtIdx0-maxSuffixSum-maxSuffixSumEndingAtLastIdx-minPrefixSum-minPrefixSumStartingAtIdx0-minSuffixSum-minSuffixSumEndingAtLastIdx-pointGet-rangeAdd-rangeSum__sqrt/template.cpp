// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxPrefixSumStartingAtIdx0-maxSuffixSum-maxSuffixSumEndingAtLastIdx-minPrefixSum-minPrefixSumStartingAtIdx0-minSuffixSum-minSuffixSumEndingAtLastIdx-pointGet-rangeAdd-rangeSum__sqrt/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSum maxPrefixSumStartingAtIdx0 maxSuffixSum maxSuffixSumEndingAtLastIdx minPrefixSum minPrefixSumStartingAtIdx0 minSuffixSum minSuffixSumEndingAtLastIdx pointGet rangeAdd rangeSum sumAll
// @data-structure-type: sqrt
// @complexities:
//   addAll: 1
//   getAll: N
//   maxPrefixSum: sqrt(NlogN)
//   maxPrefixSumStartingAtIdx0: sqrt(NlogN)
//   maxSuffixSum: sqrt(NlogN)
//   maxSuffixSumEndingAtLastIdx: sqrt(NlogN)
//   minPrefixSum: sqrt(NlogN)
//   minPrefixSumStartingAtIdx0: sqrt(NlogN)
//   minSuffixSum: sqrt(NlogN)
//   minSuffixSumEndingAtLastIdx: sqrt(NlogN)
//   pointGet: 1
//   rangeAdd: sqrt(NlogN)
//   rangeSum: 1
//   sumAll: 1
//   build: N
// @memory:
//   layout: none
//   node: Q[1*N] up[1*N] lo[1*N]
//   tags: bh[1*sqrt(N/logN)] bc[1*sqrt(N/logN)]
//   other: none
//   note: blocks of about sqrt(N log N) prefix sums, each with its hull and a pending slope and constant

// Best prefix / suffix sum of any range: max / min over l <= i <= r of a[l] + ... + a[i] or of a[i] + ... + a[r], with
// rangeAdd(l, r, v) and addAll(v), adds of any sign in any order (the kinetic prefix sum template is faster while your
// adds keep one sign).
// Why: an add of v to a[l..r] adds v * (i - l + 1) to each prefix sum P[i] on l..r and v * (r - l + 1) after r. The
// best prefix sum of a[l..r] is max(P[l..r]) - P[l - 1]; the min suffix sum is P[r] - max(P[l - 1..r - 1]) and the max
// one P[r] - min(P[l - 1..r - 1]) (P[-1] = 0), so max prefix and min suffix sums use the max side, min prefix and max
// suffix sums the min side. Blocks of about sqrt(N log N) prefix sums: each keeps base values Q, a pending slope bh and
// constant bc (P[i] = Q[i] + bh * (i + 1) + bc), and the hull of its points (i + 1, Q[i]). An add tags the blocks it
// covers whole and rebuilds the (at most two) it cuts; a query scans the cut blocks and binary searches the hulls of
// the whole ones. Each block's hull is stored in place: block b's upper hull is up[b * B .. b * B + upLen[b]). T: int,
// long long, ...; every sum is kept in S (long long for small T); hull tests use __int128.
template <typename T>
struct SqrtPrefixSumHulls {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    int n, B, nb;
    vector<S> Q, bh, bc;  // P[i] = Q[i] + (bh[b] + gh) * (i + 1) + bc[b] for i in block b
    S gh = 0;  // the pending slope of every block (addAll)
    vector<int> up, upLen;
    vector<int> lo, loLen;

    // O(N)
    explicit SqrtPrefixSumHulls(const vector<T>& a) : n((int)a.size()), Q(a.size()) {
        int bits = 0;
        while ((1 << bits) <= n) bits++;
        B = max(1, (int)sqrt((double)n * bits));  // block length
        nb = (n + B - 1) / B;
        S s = 0;
        for (int i = 0; i < n; i++) Q[i] = s += a[i];
        bh.assign(nb, 0), bc.assign(nb, 0);
        up.assign(n, 0), upLen.assign(nb, 0);
        lo.assign(n, 0), loLen.assign(nb, 0);
        for (int b = 0; b < nb; b++) hulls(b);
    }

    // block b's upper (sign 1) or lower (sign -1) hull of the points (i + 1, Q[i]), written to h from index b * B
    void hullOf(int b, int sign, vector<int>& h, vector<int>& len) {
        int start = b * B, k = start;
        for (int i = start; i < min(n, start + B); i++) {
            // drop the last point unless it's strictly above (upper) / below (lower) the line from the one before to i
            while (k - start >= 2) {
                int p = h[k - 2], q = h[k - 1];
                __int128 cr = (__int128)(q - p) * (Q[i] - Q[p]) - (__int128)(Q[q] - Q[p]) * (i - p);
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

    // fold block b's pending slope and constant into Q
    void flush(int b) {
        if (!bh[b] && !bc[b]) return;
        for (int i = b * B; i < min(n, (b + 1) * B); i++) Q[i] += bh[b] * (i + 1) + bc[b];
        bh[b] = bc[b] = 0;
    }

    S at(int i) const { return i < 0 ? S(0) : Q[i] + (bh[i / B] + gh) * (i + 1) + bc[i / B]; }  // P[i] now (P[-1] = 0)

    // max (sign 1) / min (sign -1) of P[i] now over block b
    S best(int b, int sign) const {
        const vector<int>& h = sign > 0 ? up : lo;
        const vector<int>& len = sign > 0 ? upLen : loLen;
        int lo_ = b * B, hi_ = b * B + len[b] - 1;
        S d = bh[b] + gh;
        while (lo_ < hi_) {  // along the hull the value gets better, then stops: find where
            int m = (lo_ + hi_) / 2, i = h[m], j = h[m + 1];
            S gain = Q[j] - Q[i] + d * (j - i);
            if (sign > 0 ? gain > 0 : gain < 0) lo_ = m + 1;
            else hi_ = m;
        }
        return at(h[lo_]);
    }

    // max / min of P[i] now over from <= i <= to, for -1 <= from <= to (P[-1] = 0)
    S rangeBest(int from, int to, int sign) const {
        S res = at(to);
        auto take = [&](S v) {
            if (sign > 0 ? v > res : v < res) res = v;
        };
        if (from < 0) take(0), from = 0;
        if (from > to) return res;
        int bl = from / B, br = to / B;
        if (bl == br) {
            for (int i = from; i < to; i++) take(at(i));
            return res;
        }
        for (int i = from; i < (bl + 1) * B; i++) take(at(i));
        for (int b = bl + 1; b < br; b++) take(best(b, sign));
        for (int i = br * B; i < to; i++) take(at(i));
        return res;
    }

    // O(sqrt(NlogN)) -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        if (v == 0) return;
        S w = v;
        int bl = l / B, br = r / B;
        auto cut = [&](int b) {  // a cut block: change Q itself, then rebuild its hulls
            flush(b);
            for (int i = max(l, b * B); i < min(n, (b + 1) * B); i++) Q[i] += w * (min(i, r) - l + 1);
            hulls(b);
        };
        cut(bl);
        if (br != bl) cut(br);
        for (int b = bl + 1; b < br; b++) bh[b] += w, bc[b] -= w * l;  // covered whole: P[i] += v * (i + 1) - v * l
        for (int b = br + 1; b < nb; b++) bc[b] += w * (r - l + 1);  // after r: P[i] += v * (r - l + 1)
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { gh += v; }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(at(i) - at(i - 1));
    }

    // O(1) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        return at(r) - at(l - 1);
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return at(n - 1); }

    // O(sqrt(NlogN)) -- max over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return rangeBest(l, r, 1) - at(l - 1);
    }

    // O(sqrt(NlogN)) -- max over i of a[0] + ... + a[i] (a non-empty prefix)
    S maxPrefixSumStartingAtIdx0() const { return rangeBest(0, n - 1, 1); }

    // O(sqrt(NlogN)) -- min over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return at(r) - rangeBest(l - 1, r - 1, 1);
    }

    // O(sqrt(NlogN)) -- min over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S minSuffixSumEndingAtLastIdx() const { return at(n - 1) - rangeBest(-1, n - 2, 1); }

    // O(sqrt(NlogN)) -- min over l <= i <= r of a[l] + ... + a[i]; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return rangeBest(l, r, -1) - at(l - 1);
    }

    // O(sqrt(NlogN)) -- min over i of a[0] + ... + a[i] (a non-empty prefix)
    S minPrefixSumStartingAtIdx0() const { return rangeBest(0, n - 1, -1); }

    // O(sqrt(NlogN)) -- max over l <= i <= r of a[i] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return at(r) - rangeBest(l - 1, r - 1, -1);
    }

    // O(sqrt(NlogN)) -- max over i of a[i] + ... + a[n - 1] (a non-empty suffix)
    S maxSuffixSumEndingAtLastIdx() const { return at(n - 1) - rangeBest(-1, n - 2, -1); }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(at(i) - at(i - 1));
        return out;
    }
};
