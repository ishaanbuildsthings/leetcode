// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/addAll-maxPrefixSum-maxSubarraySum-maxSuffixSum-minPrefixSum-minSubarraySum-minSuffixSum-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeSum__sqrt/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: addAll getAll maxPrefixSum maxSubarraySum maxSuffixSum minPrefixSum minSubarraySum minSuffixSum pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeSum sumAll
// @data-structure-type: sqrt
// @complexities:
//   addAll: 1
//   getAll: N
//   maxPrefixSum: sqrt(N)*log(N)
//   maxSubarraySum: sqrt(N)*log(N)
//   maxSuffixSum: sqrt(N)*log(N)
//   minPrefixSum: sqrt(N)*log(N)
//   minSubarraySum: sqrt(N)*log(N)
//   minSuffixSum: sqrt(N)*log(N)
//   pointAdd: sqrt(N)*log(N)
//   pointAssign: sqrt(N)*log(N)
//   pointChmax: sqrt(N)*log(N)
//   pointChmin: sqrt(N)*log(N)
//   pointGet: 1
//   rangeAdd: sqrt(N)*log(N)
//   rangeSum: sqrt(N)
//   sumAll: 1
//   build: N*log(N)
// @memory:
//   layout: none
//   node: A[1*N] maxPre[2*N] maxSuf[2*N] maxBest[2*N] minPre[2*N] minSuf[2*N] minBest[2*N]
//   tags: tag[4*sqrt(N)]
//   other: bsum[4*sqrt(N)] maxLen[12*sqrt(N)] minLen[12*sqrt(N)]
//   note: blocks of about sqrt(N) / 4 values; per side, each block's prefix / suffix / subarray hulls as (length, sum) points, at most one per value

// Best subarray / prefix / suffix sum of any range with rangeAdd, addAll and point updates, adds of any sign.
// Why: blocks of about sqrt(N) / 4. If a block's elements all gain t, its best sum of length k gains t * k, so the
// block's best subarray sum is the max over k of best[k] + t * k: the upper hull of the points (k, best[k]) answers
// that by binary search for any t. Each block keeps that hull for its prefixes, suffixes and subarrays; the subarray
// hull comes from splitting the block in two: its best of each length is in the left half, in the right half, or a
// suffix of the left plus a prefix of the right, and the hull of that last part is the Minkowski sum of the two halves'
// hulls. An add tags the blocks it covers whole and rebuilds the (at most two) it cuts, O(sqrt(N) log N); a query scans
// the cut blocks and asks each whole block's hulls. The min side keeps every sum negated, so it takes maxes too. Block
// b's
// hulls are stored in place, from index b * B. T: int, long long, ...; sums are kept in S (long long for small T);
// hull tests use __int128.
template <typename T>
struct SqrtSubarraySums {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    using Pt = pair<int, S>;  // a hull point: (length, best sum of that length on one side)
    struct Side {
        int sg;  // 1: max sums; -1: min sums, kept negated
        vector<Pt> pre, suf, best;  // block b's prefix / suffix / subarray hulls, from index b * B ...
        vector<int> preLen, sufLen, bestLen;  // ... and their sizes
        Side(int sg_, int n, int nb) : sg(sg_), pre(n), suf(n), best(n), preLen(nb), sufLen(nb), bestLen(nb) {}
    };
    int n, B, nb;
    vector<S> A, tag, bsum;  // a[i] = A[i] + tag[b] + g; bsum: each block's sum of A
    S g = 0, tot = 0;  // pending add of every block (addAll); the whole sum
    vector<Side> sides;  // max side first, min side last

    // O(N log N)
    explicit SqrtSubarraySums(const vector<T>& a) : n((int)a.size()), A(a.begin(), a.end()) {
        // block length: rebuilding a block's hulls costs about 16 times more than asking them, so blocks of sqrt(N) / 4
        // balance adds against queries; make it bigger if you mostly query, smaller if you mostly add
        B = max(1, (int)sqrt((double)n) / 4);
        nb = (n + B - 1) / B;
        tag.assign(nb, 0), bsum.assign(nb, 0);
        for (S x : A) tot += x;
        for (int sg : {1, -1}) sides.push_back(Side(sg, n, nb));  // the max side, then the min side (kept negated)
        for (int b = 0; b < nb; b++) rebuild(b);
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
    static vector<Pt> mink(const vector<Pt>& P, const vector<Pt>& Q) {
        size_t i = 0, j = 0;
        vector<Pt> out{{P[0].first + Q[0].first, P[0].second + Q[0].second}};
        while (i + 1 < P.size() || j + 1 < Q.size()) {
            if (j + 1 == Q.size()
                || (i + 1 < P.size() && (__int128)(P[i + 1].second - P[i].second) * (Q[j + 1].first - Q[j].first) >=
                                                             (__int128)(Q[j + 1].second - Q[j].second)
                                                                 * (P[i + 1].first - P[i].first)))
                i++;
            else j++;
            out.push_back({P[i].first + Q[j].first, P[i].second + Q[j].second});
        }
        return out;
    }

    vector<Pt> buf, tmp, tmp2;  // scratch for building hulls (reused, so a rebuild allocates nothing)
    vector<S> P;  // scratch: prefix sums of the block being rebuilt, on one side

    // add q to the hull being built at buf[from..] (points come by length; for equal lengths, the last one counts)
    void addPt(size_t from, Pt q) {
        if (buf.size() > from && buf.back().first == q.first) buf.pop_back();
        while (buf.size() >= from + 2) {
            const Pt &a = buf[buf.size() - 2], &b = buf.back();
            __int128 cr = (__int128)(b.first - a.first) * (q.second - a.second) - (__int128)(b.second - a.second)
                * (q.first - a.first);
            if (cr >= 0) buf.pop_back();
            else break;
        }
        buf.push_back(q);
    }

    // append to buf the subarray hull of elements lo..hi-1 (from P), split in two halves; returns where it starts
    size_t best(int lo, int hi) {
        size_t a = buf.size();
        if (hi - lo == 1) {
            buf.push_back({1, P[hi] - P[lo]});
            return a;
        }
        int m = (lo + hi) / 2;
        best(lo, m);
        size_t b = buf.size();
        best(m, hi);
        size_t c = buf.size();
        for (int k = 1; k <= m - lo; k++) addPt(c, {k, P[m] - P[m - k]});  // suffixes of the left half
        size_t d = buf.size();
        for (int k = 1; k <= hi - m; k++) addPt(d, {k, P[m + k] - P[m]});  // prefixes of the right half
        size_t e = buf.size(), i = c, j = d;
        buf.push_back({buf[i].first + buf[j].first, buf[i].second + buf[j].second});  // their Minkowski sum: take
        while (i + 1 < d || j + 1 < e) {  // the steeper next edge of the two each step
            if (j + 1 == e
                || (i + 1 < d && (__int128)(buf[i + 1].second - buf[i].second) * (buf[j + 1].first - buf[j].first) >=
                                                (__int128)(buf[j + 1].second - buf[j].second)
                                                    * (buf[i + 1].first - buf[i].first)))
                i++;
            else j++;
            buf.push_back({buf[i].first + buf[j].first, buf[i].second + buf[j].second});
        }
        tmp.clear(), tmp2.clear();  // the left half's, the right half's and the Minkowski sum's points, by length
        merge(buf.begin() + a, buf.begin() + b, buf.begin() + b, buf.begin() + c, back_inserter(tmp));
        merge(tmp.begin(), tmp.end(), buf.begin() + e, buf.end(), back_inserter(tmp2));
        buf.resize(a);
        for (const Pt& q : tmp2) addPt(a, q);
        return a;
    }

    // max of v + u * k over the hull stored at h[off .. off + len)
    static S peak(const vector<Pt>& h, int off, int len, S u) {
        int lo = off, hi = off + len - 1;
        while (lo < hi) {  // along the hull the value gets better, then stops: find where
            int m = (lo + hi) / 2;
            if (h[m + 1].second - h[m].second + u * (h[m + 1].first - h[m].first) > 0) lo = m + 1;
            else hi = m;
        }
        return h[lo].second + u * h[lo].first;
    }

    // fold block b's tag into A, then redo its sum and hulls
    void rebuild(int b) {
        int st = b * B, en = min(n, (b + 1) * B);
        bsum[b] = 0;
        for (int i = st; i < en; i++) A[i] += tag[b], bsum[b] += A[i];
        tag[b] = 0;
        for (Side& sd : sides) {
            int m = en - st;
            P.assign(1, 0);
            for (int i = st; i < en; i++) P.push_back(P.back() + sd.sg * A[i]);
            buf.clear();
            for (int k = 1; k <= m; k++) addPt(0, {k, P[k]});
            copy(buf.begin(), buf.end(), sd.pre.begin() + st), sd.preLen[b] = (int)buf.size();
            buf.clear();
            for (int k = 1; k <= m; k++) addPt(0, {k, P[m] - P[m - k]});
            copy(buf.begin(), buf.end(), sd.suf.begin() + st), sd.sufLen[b] = (int)buf.size();
            buf.clear();
            best(0, m);
            copy(buf.begin(), buf.end(), sd.best.begin() + st), sd.bestLen[b] = (int)buf.size();
        }
    }

    S at(int i) const { return A[i] + tag[i / B] + g; }  // a[i] now

    // best prefix (k 1), suffix (2) or subarray (3) sum of l..r on side sd
    S query(const Side& sd, int l, int r, int k) const {
        int bl = l / B, br = r / B;
        bool any = false;
        S res = 0, cur = 0, acc = 0;  // cur: the best sum ending here (Kadane); acc: the sum so far
        auto take = [&](S v) {
            if (!any || v > res) res = v;
        };
        auto elem = [&](int i) {
            S x = sd.sg * at(i);
            cur = any ? max(x, cur + x) : x;
            acc += x;
            take(k == 3 ? cur : acc);
            any = true;
        };
        auto block = [&](int b) {
            S t = tag[b] + g, u = sd.sg * t;
            int st = b * B;
            S s = sd.sg * (bsum[b] + t * (min(n, st + B) - st));
            S p = peak(sd.pre, st, sd.preLen[b], u), su = peak(sd.suf, st, sd.sufLen[b], u);
            if (k == 3) {
                take(peak(sd.best, st, sd.bestLen[b], u));
                take(cur + p);  // (a whole block always comes after some element)
                cur = max(su, cur + s);
            } else {
                take(acc + (k == 1 ? p : su));
                acc += s;
            }
        };
        if (k == 2) {  // a suffix: walk from the right
            for (int i = r; i >= max(l, br * B); i--) elem(i);
            if (bl < br) {
                for (int b = br - 1; b > bl; b--) block(b);
                for (int i = (bl + 1) * B - 1; i >= l; i--) elem(i);
            }
        } else {
            for (int i = l; i <= min(r, (bl + 1) * B - 1); i++) elem(i);
            if (bl < br) {
                for (int b = bl + 1; b < br; b++) block(b);
                for (int i = br * B; i <= r; i++) elem(i);
            }
        }
        return res;
    }

    // a[i] = v
    void setPoint(int i, S v) {
        S cur = at(i);
        A[i] += v - cur, tot += v - cur;
        rebuild(i / B);
    }

    // O(sqrt(N)*log(N)) -- a[i] += v for l <= i <= r (any sign); needs 0 <= l <= r < n, else throws out_of_range
    void rangeAdd(int l, int r, T v) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        int bl = l / B, br = r / B;
        tot += S(v) * (r - l + 1);
        auto cut = [&](int b) {  // a cut block: change A itself, then rebuild it
            for (int i = max(l, b * B); i < min(r + 1, (b + 1) * B); i++) A[i] += v;
            rebuild(b);
        };
        cut(bl);
        if (br != bl) cut(br);
        for (int b = bl + 1; b < br; b++) tag[b] += v;  // covered whole
    }

    // O(1) -- a[i] += v for every i (any sign)
    void addAll(T v) { g += v, tot += S(v) * n; }

    // O(sqrt(N)*log(N)) -- a[i] += v; needs 0 <= i < n, else throws out_of_range
    void pointAdd(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        setPoint(i, at(i) + v);
    }

    // O(sqrt(N)*log(N)) -- a[i] = v; needs 0 <= i < n, else throws out_of_range
    void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        setPoint(i, v);
    }

    // O(sqrt(N)*log(N)) -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        if (v > at(i)) setPoint(i, v);
    }

    // O(sqrt(N)*log(N)) -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        if (v < at(i)) setPoint(i, v);
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return T(at(i));
    }

    // O(sqrt(N)) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    S rangeSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        int bl = l / B, br = r / B;
        S res = 0;
        if (bl == br) {
            for (int i = l; i <= r; i++) res += at(i);
            return res;
        }
        for (int i = l; i < (bl + 1) * B; i++) res += at(i);
        for (int b = bl + 1; b < br; b++) res += bsum[b] + (tag[b] + g) * B;
        for (int i = br * B; i <= r; i++) res += at(i);
        return res;
    }

    // O(1) -- a[0] + ... + a[n - 1]
    S sumAll() const { return tot; }

    // O(sqrt(N)*log(N)) -- max sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    S maxSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSubarraySum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 3);
    }

    // O(sqrt(N)*log(N)) -- max of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxPrefixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 1);
    }

    // O(sqrt(N)*log(N)) -- max of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S maxSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("maxSuffixSum: needs 0 <= l <= r < n");
        return query(sides.front(), l, r, 2);
    }

    // O(sqrt(N)*log(N)) -- min sum of a non-empty subarray of a[l..r]; needs 0 <= l <= r < n, else throws
    // out_of_range
    S minSubarraySum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSubarraySum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 3);
    }

    // O(sqrt(N)*log(N)) -- min of a[l] + ... + a[i] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minPrefixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minPrefixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 1);
    }

    // O(sqrt(N)*log(N)) -- min of a[i] + ... + a[r] over l <= i <= r; needs 0 <= l <= r < n, else throws out_of_range
    S minSuffixSum(int l, int r) {
        if (l < 0 || l > r || r >= n) throw out_of_range("minSuffixSum: needs 0 <= l <= r < n");
        return -query(sides.back(), l, r, 2);
    }

    // O(N) -- the whole array as it is now
    vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = T(at(i));
        return out;
    }
};
