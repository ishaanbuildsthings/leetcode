// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/countDistinct-countInValRange-kthGtX-kthGteX-kthInValRange-kthLtX-kthLteX-leftmostInValRange-pointGet-rightmostInValRange/sparse-fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: countDistinct countInValRange kthGtX kthGteX kthInValRange kthLtX kthLteX leftmostInValRange pointGet rightmostInValRange
// @data-structure-type: merge-sort-tree
// @fractional-cascading: yes
// @complexities:
//   countDistinct: log(N)
//   countInValRange: log(N)
//   kthGtX: log^2(N)
//   kthGteX: log^2(N)
//   kthInValRange: log^2(N)
//   kthLtX: log^2(N)
//   kthLteX: log^2(N)
//   leftmostInValRange: log^2(N)
//   pointGet: log(N)
//   rightmostInValRange: log^2(N)
//   build: N*log(N)
// @memory:
//   layout: sparse
//   node: cnt[2*N*log(N)]
//   tags: none
//   other: idx[1*N] vals[1*N] sortedVals[2*N] nxt[1*N] zc[1*N]
//   note: built from N given values (index, value pairs) over any index range [lo, hi], every other index 0; costs are in N; both merge sort trees are over the given values only; zeros add one distinct value when [l, r] has a zero and no given value holding 0 (zc counts those given values)
// Static merge sort tree with fractional cascading, in a flat wavelet-style layout. All indices 0-based, inclusive.
// Only the root's sorted values are kept (one binary search per query); below that, cnt routes the "p smallest"
// count down each level in O(1). At any depth the nodes partition [0, n), and the node [tl, tr] owns slots tl..tr
// of that depth's row, so (depth, tl) addresses a node with no per-node vectors and no node index.
// Build O(N log N), every query O(log N), memory N * ceil(log2 N) ints + N values. T: any type with <.
template <typename T>
struct MergeSortTree {
    int n = 0, levels = 0;
    vector<T> arr, sortedVals;
    // cnt[d * n + tl + j] = # of the first j + 1 elements of the depth-d node at tl that live in its left child
    vector<int> cnt;

    // O(N log N)
    explicit MergeSortTree(const vector<T>& a) : n((int)a.size()), arr(a), sortedVals(a) {
        if (!n) return;
        while ((1 << levels) < n) levels++;
        cnt.assign((size_t)levels * n, 0);
        // indices ordered by value, ties by index; splitting such a list on "index <= mid" keeps it ordered
        vector<int> cur(n), buf(n);
        iota(cur.begin(), cur.end(), 0);
        stable_sort(cur.begin(), cur.end(), [&](int i, int j) { return a[i] < a[j]; });
        for (int i = 0; i < n; i++) sortedVals[i] = a[cur[i]];
        vector<pair<int, int>> nodes{{0, n - 1}}, next;
        for (int d = 0; d < levels; d++) {
            int* C = cnt.data() + (size_t)d * n;
            next.clear();
            for (auto [tl, tr] : nodes) {
                if (tl == tr) continue;
                int mid = (tl + tr) >> 1, lp = tl, rp = mid + 1, run = 0;
                for (int j = tl; j <= tr; j++) {
                    int id = cur[j];
                    if (id <= mid) buf[lp++] = id, run++;
                    else buf[rp++] = id;
                    C[j] = run;
                }
                next.push_back({tl, mid}), next.push_back({mid + 1, tr});
            }
            swap(cur, buf), swap(nodes, next);
        }
    }

    // # of the first p elements (in global sorted order) of the depth-d node starting at tl that live in its left child
    int leftCount(int d, int tl, int p) const { return p ? cnt[(size_t)d * n + tl + p - 1] : 0; }

    // Over the canonical nodes covering [ql, qr], how many of the p globally-smallest elements live in them.
    // Descend while [ql, qr] sits in one child, then walk both boundary paths, adding whole siblings as they peel off.
    int countPrefix(int ql, int qr, int p) const {
        int tl = 0, tr = n - 1, d = 0, mid, leftP;
        for (;;) {
            if (ql <= tl && tr <= qr) return p;
            mid = (tl + tr) >> 1;
            leftP = leftCount(d, tl, p);
            if (qr <= mid) tr = mid, p = leftP, d++;
            else if (ql > mid) tl = mid + 1, p -= leftP, d++;
            else break;
        }
        int res = 0, a = tl, b = mid, pa = leftP, da = d + 1;
        while (a < b && ql > a) {  // left boundary: cover [ql, mid] inside the left child
            int m = (a + b) >> 1, lp = leftCount(da, a, pa);
            if (ql <= m) res += pa - lp, b = m, pa = lp;  // entire right child is inside [ql, qr]
            else a = m + 1, pa -= lp;
            da++;
        }
        res += pa;
        a = mid + 1, b = tr, pa = p - leftP, da = d + 1;
        while (a < b && qr < b) {  // right boundary: cover [mid + 1, qr] inside the right child
            int m = (a + b) >> 1, lp = leftCount(da, a, pa);
            if (qr > m) res += lp, a = m + 1, pa -= lp;  // entire left child is inside [ql, qr]
            else b = m, pa = lp;
            da++;
        }
        return res + pa;
    }

    struct Part { int d, tl, tr, p; };

    // Same walk as countPrefix, but writes the canonical nodes out left to right (at most 2 * levels + 2 of them)
    int decompose(int ql, int qr, int p, Part* out) const {
        int tl = 0, tr = n - 1, d = 0, mid, leftP;
        for (;;) {
            if (ql <= tl && tr <= qr) { out[0] = {d, tl, tr, p}; return 1; }
            mid = (tl + tr) >> 1;
            leftP = leftCount(d, tl, p);
            if (qr <= mid) tr = mid, p = leftP, d++;
            else if (ql > mid) tl = mid + 1, p -= leftP, d++;
            else break;
        }
        int k = 0, a = tl, b = mid, pa = leftP, da = d + 1;
        while (a < b && ql > a) {
            int m = (a + b) >> 1, lp = leftCount(da, a, pa);
            if (ql <= m) out[k++] = {da + 1, m + 1, b, pa - lp}, b = m, pa = lp;
            else a = m + 1, pa -= lp;
            da++;
        }
        out[k++] = {da, a, b, pa};
        reverse(out, out + k);  // the left walk collected right to left
        a = mid + 1, b = tr, pa = p - leftP, da = d + 1;
        while (a < b && qr < b) {
            int m = (a + b) >> 1, lp = leftCount(da, a, pa);
            if (qr > m) out[k++] = {da + 1, a, m, lp}, a = m + 1, pa -= lp;
            else b = m, pa = lp;
            da++;
        }
        out[k++] = {da, a, b, pa};
        return k;
    }

    // k-th (1-indexed, left to right) index in [ql, qr] among the elements NOT in the p smallest (gte) or in them (lte)
    int kth(int ql, int qr, int k, int p0, bool gte) const {
        ql = max(ql, 0), qr = min(qr, n - 1);
        if (ql > qr || k <= 0) return -1;
        Part parts[2 * 32 + 4];
        int m = decompose(ql, qr, p0, parts);
        for (int i = 0; i < m; i++) {
            auto [d, tl, tr, p] = parts[i];
            int inNode = gte ? (tr - tl + 1) - p : p;
            if (k > inNode) { k -= inNode; continue; }
            while (tl < tr) {
                int mid = (tl + tr) >> 1, lp = leftCount(d, tl, p), inLeft = gte ? (mid - tl + 1) - lp : lp;
                if (k <= inLeft) tr = mid, p = lp;
                else k -= inLeft, tl = mid + 1, p -= lp;
                d++;
            }
            return tl;
        }
        return -1;
    }

    int lessThan(const T& x) const {
        return int(lower_bound(sortedVals.begin(), sortedVals.end(), x) - sortedVals.begin());
    }
    int atMost(const T& x) const {
        return int(upper_bound(sortedVals.begin(), sortedVals.end(), x) - sortedVals.begin());
    }

    // O(logN) -- how many i in [ql, qr] have a[i] >= x
    int countGteX(int ql, int qr, const T& x) const {
        ql = max(ql, 0), qr = min(qr, n - 1);
        return ql > qr ? 0 : (qr - ql + 1) - countPrefix(ql, qr, lessThan(x));
    }

    // O(logN) -- how many i in [ql, qr] have a[i] <= x
    int countLteX(int ql, int qr, const T& x) const {
        ql = max(ql, 0), qr = min(qr, n - 1);
        return ql > qr ? 0 : countPrefix(ql, qr, atMost(x));
    }

    // O(logN) -- how many i in [ql, qr] have valLow <= a[i] <= valHigh; needs 0 <= ql <= qr < n, else throws
    // out_of_range
    int countInValRange(int ql, int qr, const T& valLow, const T& valHigh) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("countInValRange: needs 0 <= ql <= qr < n");
        ql = max(ql, 0), qr = min(qr, n - 1);
        if (ql > qr || valHigh < valLow) return 0;
        return countPrefix(ql, qr, atMost(valHigh)) - countPrefix(ql, qr, lessThan(valLow));
    }

    // O(logN) -- index of the k-th (1-indexed, left to right) i in [ql, qr] with a[i] >= x, or -1; needs
    // 0 <= ql <= qr < n, else throws out_of_range
    int kthGteX(int ql, int qr, int k, const T& x) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("kthGteX: needs 0 <= ql <= qr < n");
        return kth(ql, qr, k, lessThan(x), true);
    }

    // O(logN) -- index of the k-th (1-indexed, left to right) i in [ql, qr] with a[i] <= x, or -1; needs
    // 0 <= ql <= qr < n, else throws out_of_range
    int kthLteX(int ql, int qr, int k, const T& x) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("kthLteX: needs 0 <= ql <= qr < n");
        return kth(ql, qr, k, atMost(x), false);
    }

    // O(logN) -- index of the k-th (1-indexed, left to right) i in [ql, qr] with a[i] > x, or -1; needs
    // 0 <= ql <= qr < n, else throws out_of_range
    int kthGtX(int ql, int qr, int k, const T& x) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("kthGtX: needs 0 <= ql <= qr < n");
        return kth(ql, qr, k, atMost(x), true);
    }

    // O(logN) -- index of the k-th (1-indexed, left to right) i in [ql, qr] with a[i] < x, or -1; needs
    // 0 <= ql <= qr < n, else throws out_of_range
    int kthLtX(int ql, int qr, int k, const T& x) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("kthLtX: needs 0 <= ql <= qr < n");
        return kth(ql, qr, k, lessThan(x), false);
    }

    // O(logN) -- index of the k-th (1-indexed, left to right) i in [ql, qr] with valLow <= a[i] <= valHigh, or -1;
    // needs 0 <= ql <= qr < n, else throws out_of_range
    int kthInValRange(int ql, int qr, int k, T valLow, T valHigh) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("kthInValRange: needs 0 <= ql <= qr < n");
        if (valHigh < valLow || k < 1) return -1;
        // the same nodes twice: in a node, below.p of its values are < valLow and upTo.p are <= valHigh
        Part below[2 * 32 + 4], upTo[2 * 32 + 4];
        int m = decompose(ql, qr, lessThan(valLow), below);
        decompose(ql, qr, atMost(valHigh), upTo);
        for (int i = 0; i < m; i++) {
            auto [d, tl, tr, p] = below[i];
            int q = upTo[i].p;
            if (k > q - p) { k -= q - p; continue; }
            while (tl < tr) {
                int mid = (tl + tr) >> 1, lp = leftCount(d, tl, p), lq = leftCount(d, tl, q);
                if (k <= lq - lp) tr = mid, p = lp, q = lq;
                else k -= lq - lp, tl = mid + 1, p -= lp, q -= lq;
                d++;
            }
            return tl;
        }
        return -1;
    }

    // O(logN) -- index of the first i in [ql, qr] with valLow <= a[i] <= valHigh, or -1; needs 0 <= ql <= qr < n, else
    // throws out_of_range
    int leftmostInValRange(int ql, int qr, T valLow, T valHigh) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("leftmostInValRange: needs 0 <= ql <= qr < n");
        return kthInValRange(ql, qr, 1, valLow, valHigh);
    }

    // O(logN) -- index of the last i in [ql, qr] with valLow <= a[i] <= valHigh, or -1; needs 0 <= ql <= qr < n, else
    // throws out_of_range
    int rightmostInValRange(int ql, int qr, T valLow, T valHigh) const {
        if (ql < 0 || ql > qr || qr >= n) throw out_of_range("rightmostInValRange: needs 0 <= ql <= qr < n");
        return kthInValRange(ql, qr, countInValRange(ql, qr, valLow, valHigh), valLow, valHigh);
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return arr[i];
    }
};

// Static range count distinct: countDistinct(l, r) = # of i in [l, r] whose next occurrence nxt[i] > r, a count-gte
// query on the MergeSortTree above built over nxt[].
template <typename T>
struct StaticDistinct {
    vector<T> arr;
    int n = 0;  // the length
    MergeSortTree<int> mst;  // over nxt[i] = next index holding the same value, or n

    // O(N log N) -- sort (value, index) pairs once: equal values end up adjacent, in index order
    static vector<int> nextOccurrence(const vector<T>& a) {
        int n = (int)a.size();
        vector<pair<T, int>> byValue(n);
        for (int i = 0; i < n; i++) byValue[i] = {a[i], i};
        sort(byValue.begin(), byValue.end());
        vector<int> nxt(n, n);
        for (int k = 0; k + 1 < n; k++)
            if (byValue[k].first == byValue[k + 1].first) nxt[byValue[k].second] = byValue[k + 1].second;
        return nxt;
    }

    // O(N log N)
    explicit StaticDistinct(const vector<T>& a) : arr(a), n((int)a.size()), mst(nextOccurrence(a)) {}

    // O(logN) -- # of distinct values in a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    int countDistinct(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countDistinct: needs 0 <= l <= r < n");
        return mst.countGteX(l, r, r + 1);
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return arr[i];
    }
};

// ======================================================================================== sparse wrapper

// Count values in a value range / k-th index whose value passes a test, over any index range [lo, hi], built
// from given values (index, value pairs); every other index is 0. The merge sort tree runs on the given values alone;
// the zeros
// of [l, r] are its length minus the given values inside, and they count wherever 0 passes the test.
// Distinct values: the given values' distinct values, plus 0 if [l, r] has a zero index and no given value holding 0.
// FAST MODE drawbacks compared with sparse.cpp:
//   - sanitizers are skipped inside this template, so a bad access in it goes unreported
// Same public operations and answers, same limits; it needs GCC or Clang and C++17.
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
    HotVector() = default;
    HotVector(const vector<U>& other) : vector<U>(other) {}
    HotVector(vector<U>&& other) : vector<U>(move(other)) {}
#ifdef __GLIBCXX__
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::reference operator[](size_t i) { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::const_reference operator[](size_t i) const {
        return this->_M_impl._M_start[i];
    }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return size_t(this->_M_impl._M_finish - this->_M_impl._M_start); }
#endif
};

template <typename T>
struct SparseStaticMergeSortTree {
    long long lo, hi;
    HotVector<long long> idx;
    HotVector<T> vals;
    MergeSortTree<T> inner;
    StaticDistinct<T> distinct;
    HotVector<int> zc;  // zc[k] = # of the first k given values holding 0

    // O(N log N) -- [lo, hi] all 0 except the given values: (index, value) pairs with distinct indices; N = len(values)
    SparseStaticMergeSortTree(long long lo, long long hi, vector<pair<long long, T>> values) : lo(lo), hi(hi),
        inner(split(values)), distinct(vals.empty() ? vector<T>{T(0)} : vals), zc(1) {
        for (T v : vals) zc.push_back(zc.back() + (v == T(0)));
    }

    LEETCODE_NO_SANITIZE vector<T> split(vector<pair<long long, T>>& pts) {
        sort(pts.begin(), pts.end());
        for (auto& [i, v] : pts) idx.push_back(i), vals.push_back(v);
        // (a dummy element when there are no given values; never queried)
        return vals.empty() ? vector<T>{T(0)} : vals;
    }

    // the given values inside [l, r] are i0..i1, and the rest of [l, r] is zeros = (r - l + 1) - (i1 - i0 + 1) zeros
    LEETCODE_NO_SANITIZE void span(long long l, long long r, int& i0, int& i1, long long& zeros) const {
        i0 = int(lower_bound(idx.begin(), idx.end(), l) - idx.begin());
        i1 = int(upper_bound(idx.begin(), idx.end(), r) - idx.begin()) - 1;
        zeros = (r - l + 1) - (i1 - i0 + 1);
    }

    // O(logN) -- # of i in [l, r] with valLow <= a[i] <= valHigh; indices not given in values count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long countInValRange(long long l, long long r, T valLow, T valHigh) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countInValRange: needs lo <= l <= r <= hi");
        int i0, i1;
        long long zeros;
        span(l, r, i0, i1, zeros);
        long long inside = i0 <= i1 ? inner.countInValRange(i0, i1, valLow, valHigh) : 0;
        return inside + (valLow <= T(0) && T(0) <= valHigh ? zeros : 0);
    }

    // O(logN) -- # of distinct values in a[l..r]; indices not given in values count as 0; needs lo <= l <= r <= hi,
    // else throws out_of_range
    LEETCODE_NO_SANITIZE long long countDistinct(long long l, long long r) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countDistinct: needs lo <= l <= r <= hi");
        int i0, i1;
        long long zeros;
        span(l, r, i0, i1, zeros);
        if (i0 > i1) return 1;
        return distinct.countDistinct(i0, i1) + (zeros > 0 && zc[i1 + 1] == zc[i0]);
    }

    // the k-th i in [l, r] whose value passes the test; qual(t) = qualifying given values among i0..t-1; zeroOk: 0
    // passes;
    // denseKth(i0, i1, k) = the dense k-th among the given values (-1 if none)
    template <class Q, class K>
    LEETCODE_NO_SANITIZE long long kthWithZeros(long long l, long long r, long long k, bool zeroOk, Q qual,
        K denseKth) const {
        int i0, i1;
        long long zeros;
        span(l, r, i0, i1, zeros);
        if (k <= 0) return lo - 1;
        if (!zeroOk) {
            if (k > i1 - i0 + 1) return lo - 1;
            int j = denseKth(i0, i1, int(k));
            return j != -1 ? idx[j] : lo - 1;
        }
        auto g = [&](int t) {  // qualifying indices in [l, (given value t) - 1]; given value i1 + 1 stands for r + 1
            return ((t <= i1 ? idx[t] : r + 1) - l) - (t - i0) + qual(i0, t);
        };
        if (g(i1 + 1) < k) return lo - 1;
        int a = i0, b = i1 + 1;  // smallest t with g(t) >= k
        while (a < b) {
            int m = a + (b - a) / 2;
            if (g(m) >= k) b = m;
            else a = m + 1;
        }
        int t = a;
        if (t == i0) return l - 1 + k;
        long long c = g(t - 1) + qual(i0, t) - qual(i0, t - 1);  // qualifying indices in [l, given value t - 1]
        return c >= k ? idx[t - 1] : idx[t - 1] + (k - c);
    }

    // O(log^2 N) -- index of the k-th (1-indexed) i in [l, r] with a[i] >= x, or lo - 1; indices not given in values
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long kthGteX(long long l, long long r, long long k, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("kthGteX: needs lo <= l <= r <= hi");
        return kthWithZeros(l, r, k, T(0) >= x,
            [&](int i0, int t) -> long long { return t > i0 ? inner.countGteX(i0, t - 1, x) : 0; },
                            [&](int a, int b, int kk) { return inner.kthGteX(a, b, kk, x); });
    }

    // O(log^2 N) -- index of the k-th (1-indexed) i in [l, r] with a[i] > x, or lo - 1; indices not given in values
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long kthGtX(long long l, long long r, long long k, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("kthGtX: needs lo <= l <= r <= hi");
        return kthWithZeros(l, r, k, T(0) > x,
            [&](int i0, int t) -> long long { return t > i0 ? inner.countGteX(i0, t - 1, x + 1) : 0; },
                            [&](int a, int b, int kk) { return inner.kthGtX(a, b, kk, x); });
    }

    // O(log^2 N) -- index of the k-th (1-indexed) i in [l, r] with a[i] <= x, or lo - 1; indices not given in values
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long kthLteX(long long l, long long r, long long k, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("kthLteX: needs lo <= l <= r <= hi");
        return kthWithZeros(l, r, k, T(0) <= x,
            [&](int i0, int t) -> long long { return t > i0 ? inner.countLteX(i0, t - 1, x) : 0; },
                            [&](int a, int b, int kk) { return inner.kthLteX(a, b, kk, x); });
    }

    // O(log^2 N) -- index of the k-th (1-indexed) i in [l, r] with a[i] < x, or lo - 1; indices not given in values
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long kthLtX(long long l, long long r, long long k, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("kthLtX: needs lo <= l <= r <= hi");
        return kthWithZeros(l, r, k, T(0) < x,
            [&](int i0, int t) -> long long { return t > i0 ? inner.countLteX(i0, t - 1, x - 1) : 0; },
                            [&](int a, int b, int kk) { return inner.kthLtX(a, b, kk, x); });
    }

    // O(log^2 N) -- index of the k-th (1-indexed, left to right) i in [l, r] with valLow <= a[i] <= valHigh, or lo - 1;
    // indices not given in values count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long kthInValRange(long long l, long long r, long long k, T valLow, T valHigh) const {
        if (l < lo || l > r || r > hi) throw out_of_range("kthInValRange: needs lo <= l <= r <= hi");
        if (valHigh < valLow) return lo - 1;
        return kthWithZeros(l, r, k, valLow <= T(0) && T(0) <= valHigh,
            [&](int i0, int t) -> long long { return t > i0 ? inner.countInValRange(i0, t - 1, valLow, valHigh) : 0; },
                            [&](int a, int b, int kk) { return inner.kthInValRange(a, b, kk, valLow, valHigh); });
    }

    // O(log^2 N) -- index of the first i in [l, r] with valLow <= a[i] <= valHigh, or lo - 1; indices not given in
    // values count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long leftmostInValRange(long long l, long long r, T valLow, T valHigh) const {
        if (l < lo || l > r || r > hi) throw out_of_range("leftmostInValRange: needs lo <= l <= r <= hi");
        return kthInValRange(l, r, 1, valLow, valHigh);
    }

    // O(log^2 N) -- index of the last i in [l, r] with valLow <= a[i] <= valHigh, or lo - 1; indices not given in
    // values count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long rightmostInValRange(long long l, long long r, T valLow, T valHigh) const {
        if (l < lo || l > r || r > hi) throw out_of_range("rightmostInValRange: needs lo <= l <= r <= hi");
        return kthInValRange(l, r, countInValRange(l, r, valLow, valHigh), valLow, valHigh);
    }

    // O(logN) -- a[i]; 0 if not given in values; needs lo <= i <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(long long i) const {
        if (i < lo || i > hi) throw out_of_range("pointGet: needs lo <= i <= hi");
        auto it = lower_bound(idx.begin(), idx.end(), i);
        return it != idx.end() && *it == i ? vals[it - idx.begin()] : T(0);
    }
};
