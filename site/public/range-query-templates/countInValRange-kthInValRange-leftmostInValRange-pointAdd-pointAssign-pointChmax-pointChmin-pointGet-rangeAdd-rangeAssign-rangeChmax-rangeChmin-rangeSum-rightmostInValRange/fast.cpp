// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/countInValRange-kthInValRange-leftmostInValRange-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeAssign-rangeChmax-rangeChmin-rangeSum-rightmostInValRange/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: countInValRange getAll kthInValRange leftmostInValRange pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeAssign rangeChmax rangeChmin rangeSum rightmostInValRange sumAll
// @data-structure-type: sqrt
// @complexities:
//   countInValRange: sqrt(N)*log(N)
//   getAll: N
//   kthInValRange: sqrt(N)*log(N)
//   leftmostInValRange: sqrt(N)*log(N)
//   pointAdd: sqrt(N)
//   pointAssign: sqrt(N)
//   pointChmax: sqrt(N)
//   pointChmin: sqrt(N)
//   pointGet: 1
//   rangeAdd: sqrt(N)*log(N)
//   rangeAssign: sqrt(N)*log(N)
//   rangeChmax: sqrt(N)*log(N)
//   rangeChmin: sqrt(N)*log(N)
//   rangeSum: sqrt(N)*log(N)
//   rightmostInValRange: sqrt(N)*log(N)
//   sumAll: sqrt(N)*log(N)
//   build: N*log(N)
// @memory:
//   layout: none
//   node: sortedBeforeTags[1*N] pfSum[1*N]
//   tags: lazyAdd[1*sqrt(N)] lazyChmin[1*sqrt(N)] lazyChmax[1*sqrt(N)]
//   other: valsBeforeTags[1*N] blockEnd[1*sqrt(N)]
//   note: sqrt(N) blocks, each with a sorted copy; the prefix sums (pfSum) are only built once rangeSum is first called, so you never pay for them otherwise; describes SqrtBlocks_PERFORMANT
// @original-file-url: https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/segment-trees/other-range-queries/rangeChmin-Chmax-Add-Assign-Sum-CountValRange-SqrtDecomp-RootNLogN.cpp

// Sqrt decomposition: range chmin / chmax / add / assign, range sum, count of values in [low, high] over a range, point
// ops. All indices 0-based, ranges inclusive. Each block keeps its raw values, a sorted copy, prefix sums of that copy,
// and one pending tag "v -> clamp(v + add, floor, ceil)" (floor == ceil means assigned). A tag is monotone, so it keeps
// the sorted copy sorted: a whole block answers with a few binary searches, and pushing a tag rewrites the sorted copy
// in place without re-sorting. A partial block is pushed, edited, and re-sorted.
// Build O(N log N); range ops O(sqrt N log N); point assign O(sqrt(N)); pointGet O(1).
// T: int, long long, ...; sums accumulate in S (long long for small T).
// FAST MODE drawbacks compared with template.cpp:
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
struct SqrtBlocks {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    using W = conditional_t<sizeof(T) <= 4, long long, __int128>;  // for stored-space bounds low - add, high - add
    static constexpr T INF = numeric_limits<T>::max(), NINF = numeric_limits<T>::lowest();
    int n, B, nb;
    HotVector<T> vals;                // values before their block's tag
    HotVector<vector<T>> srt;         // srt[b] = sorted vals of block b (before tag)
    mutable HotVector<vector<S>> pf;  // pf[b][k] = srt[b][0] + ... + srt[b][k], kept only once rangeSum has been called
    mutable bool sumReady = false;
    HotVector<T> lazyAdd, lazyChmin, lazyChmax;  // value = clamp(stored + add, lazyChmax, lazyChmin)

    // O(N log N)
    explicit SqrtBlocks(const vector<T>& a) : n((int)a.size()), vals(a) {
        B = max(1, (int)sqrtl(n));
        while ((long long)(B + 1) * (B + 1) <= n) B++;
        nb = (n + B - 1) / B;
        srt.resize(nb), pf.resize(nb);
        lazyAdd.assign(nb, 0), lazyChmin.assign(nb, INF), lazyChmax.assign(nb, NINF);
        for (int b = 0; b < nb; b++) refresh(b);
    }

    LEETCODE_NO_SANITIZE int lo(int b) const { return b * B; }
    LEETCODE_NO_SANITIZE int hi(int b) const { return min(n, (b + 1) * B) - 1; }
    LEETCODE_NO_SANITIZE bool tagged(int b) const {
        return lazyAdd[b] != 0 || lazyChmin[b] != INF || lazyChmax[b] != NINF;
    }

    LEETCODE_NO_SANITIZE T applyTag(int b, T v) const {
        v += lazyAdd[b];
        if (v < lazyChmax[b]) return lazyChmax[b];
        if (v > lazyChmin[b]) return lazyChmin[b];
        return v;
    }

    LEETCODE_NO_SANITIZE void buildPf(int b) const {
        pf[b].resize(srt[b].size());
        S run = 0;
        for (size_t k = 0; k < srt[b].size(); k++) pf[b][k] = run += srt[b][k];
    }

    // O(sqrt N log N) -- re-sort one block after its raw values were edited directly
    LEETCODE_NO_SANITIZE void refresh(int b) {
        srt[b].assign(vals.begin() + lo(b), vals.begin() + hi(b) + 1);
        sort(srt[b].begin(), srt[b].end());
        if (sumReady) buildPf(b);
    }

    // O(sqrt(N)) -- bake the tag into the block and clear it; the sorted copy stays sorted
    LEETCODE_NO_SANITIZE void push(int b) {
        if (!tagged(b)) return;
        for (int i = lo(b); i <= hi(b); i++) vals[i] = applyTag(b, vals[i]);
        for (T& v : srt[b]) v = applyTag(b, v);
        if (sumReady) buildPf(b);
        lazyAdd[b] = 0, lazyChmin[b] = INF, lazyChmax[b] = NINF;
    }

    // whole blocks take tagOp; partial blocks are pushed, edited with valOp, then re-sorted
    template <class TagOp, class ValOp>
    LEETCODE_NO_SANITIZE void rangeApply(int l, int r, const TagOp& tagOp, const ValOp& valOp) {
        if (l > r) return;
        for (int b = l / B, br = r / B; b <= br; b++) {
            if (l <= lo(b) && hi(b) <= r) { tagOp(b); continue; }
            push(b);
            for (int i = max(l, lo(b)); i <= min(r, hi(b)); i++) vals[i] = valOp(vals[i]);
            refresh(b);
        }
    }

    // O(sqrt N log N) -- a[i] = min(a[i], x) for i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void rangeChmin(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeChmin: needs 0 <= l <= r < n");
        rangeApply(l, r, [&](int b) {
            lazyChmin[b] = min(lazyChmin[b], x);  // drop the ceiling
            lazyChmax[b] = min(lazyChmax[b], x);  // and the floor, if the ceiling went below it
        }, [&](T v) { return min(v, x); });
    }

    // O(sqrt N log N) -- a[i] = max(a[i], x) for i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void rangeChmax(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeChmax: needs 0 <= l <= r < n");
        rangeApply(l, r, [&](int b) {
            lazyChmax[b] = max(lazyChmax[b], x);  // raise the floor
            lazyChmin[b] = max(lazyChmin[b], x);  // and the ceiling, if the floor went above it
        }, [&](T v) { return max(v, x); });
    }

    // O(sqrt N log N) -- a[i] = x for i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void rangeAssign(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAssign: needs 0 <= l <= r < n");
        rangeApply(l, r, [&](int b) { lazyAdd[b] = 0, lazyChmin[b] = lazyChmax[b] = x; }, [&](T) { return x; });
    }

    // O(sqrt N log N) -- a[i] += x for i in [l, r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void rangeAdd(int l, int r, T x) {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeAdd: needs 0 <= l <= r < n");
        rangeApply(l, r, [&](int b) {
            lazyAdd[b] += x;
            if (lazyChmin[b] != INF) lazyChmin[b] += x;
            if (lazyChmax[b] != NINF) lazyChmax[b] += x;
        }, [&](T v) { return v + x; });
    }

    // whole block b: # of stored values below the floor / above the ceiling (they read as floor / ceil)
    LEETCODE_NO_SANITIZE pair<int, int> clampedCounts(int b) const {
        const vector<T>& s = srt[b];
        int lt = lazyChmax[b] == NINF ? 0 : int(lower_bound(s.begin(), s.end(), lazyChmax[b] - lazyAdd[b]) - s.begin());
        int gt = lazyChmin[b] == INF ? 0 : int(s.end() - upper_bound(s.begin(), s.end(), lazyChmin[b] - lazyAdd[b]));
        return {lt, gt};
    }

    // O(sqrt N log N) -- how many i in [l, r] have low <= a[i] <= high; needs 0 <= l <= r < n, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE int countInValRange(int l, int r, T low, T high) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("countInValRange: needs 0 <= l <= r < n");
        if (l > r || high < low) return 0;
        int res = 0;
        for (int b = l / B, br = r / B; b <= br; b++) {
            if (!(l <= lo(b) && hi(b) <= r)) {
                for (int i = max(l, lo(b)); i <= min(r, hi(b)); i++) {
                    T v = applyTag(b, vals[i]);
                    res += low <= v && v <= high;
                }
                continue;
            }
            const vector<T>& s = srt[b];
            int sz = (int)s.size();
            if (lazyChmin[b] == lazyChmax[b]) {  // assigned
                if (low <= lazyChmin[b] && lazyChmin[b] <= high) res += sz;
                continue;
            }
            auto [lt, gt] = clampedCounts(b);
            if (lt && low <= lazyChmax[b] && lazyChmax[b] <= high) res += lt;
            if (gt && low <= lazyChmin[b] && lazyChmin[b] <= high) res += gt;
            // the untouched middle reads stored + add: count stored values in [low - add, high - add], in W so it can't
            // overflow
            W add = lazyAdd[b];
            auto first = s.begin() + lt, last = s.begin() + (sz - gt);
            auto ub = upper_bound(first, last, W(high) - add, [](W x, T v) { return x < v; });
            auto lb = lower_bound(first, last, W(low) - add, [](T v, W x) { return v < x; });
            res += int(max(ub - lb, ptrdiff_t(0)));
        }
        return res;
    }

    // O(sqrt N log N) -- index of the k-th (1-indexed, left to right) i in [l, r] with low <= a[i] <= high, or -1;
    // needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE int kthInValRange(int l, int r, int k, T low, T high) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("kthInValRange: needs 0 <= l <= r < n");
        if (high < low || k < 1) return -1;
        for (int b = l / B, br = r / B; b <= br; b++) {
            int from = max(l, lo(b)), to = min(r, hi(b));
            if (from == lo(b) && to == hi(b)) {  // a whole block: skip it if the k-th one is further right
                int c = countInValRange(from, to, low, high);
                if (k > c) { k -= c; continue; }
            }
            for (int i = from; i <= to; i++) {
                T v = applyTag(b, vals[i]);
                if (low <= v && v <= high && --k == 0) return i;
            }
        }
        return -1;
    }

    // O(sqrt N log N) -- index of the first i in [l, r] with low <= a[i] <= high, or -1; needs 0 <= l <= r < n, else
    // throws out_of_range
    LEETCODE_NO_SANITIZE int leftmostInValRange(int l, int r, T low, T high) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("leftmostInValRange: needs 0 <= l <= r < n");
        return kthInValRange(l, r, 1, low, high);
    }

    // O(sqrt N log N) -- index of the last i in [l, r] with low <= a[i] <= high, or -1; needs 0 <= l <= r < n, else
    // throws out_of_range
    LEETCODE_NO_SANITIZE int rightmostInValRange(int l, int r, T low, T high) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rightmostInValRange: needs 0 <= l <= r < n");
        return kthInValRange(l, r, countInValRange(l, r, low, high), low, high);
    }

    // O(sqrt N log N) -- a[l] + ... + a[r]; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE S rangeSum(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("rangeSum: needs 0 <= l <= r < n");
        if (l > r) return 0;
        if (!sumReady) {  // the first rangeSum builds every block's prefix sums; until then nobody pays for them
            sumReady = true;
            for (int b = 0; b < nb; b++) buildPf(b);
        }
        S res = 0;
        for (int b = l / B, br = r / B; b <= br; b++) {
            if (!(l <= lo(b) && hi(b) <= r)) {
                for (int i = max(l, lo(b)); i <= min(r, hi(b)); i++) res += applyTag(b, vals[i]);
                continue;
            }
            int sz = (int)srt[b].size();
            if (lazyChmin[b] == lazyChmax[b]) { res += S(lazyChmin[b]) * sz; continue; }
            auto [lt, gt] = clampedCounts(b);
            if (lt) res += S(lazyChmax[b]) * lt;
            if (gt) res += S(lazyChmin[b]) * gt;
            int mid = sz - lt - gt;
            if (mid > 0) res += pf[b][lt + mid - 1] - (lt ? pf[b][lt - 1] : S(0)) + S(lazyAdd[b]) * mid;
        }
        return res;
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return applyTag(i / B, vals[i]);
    }

    // O(N) -- the whole array (each a[i] is O(1))
    LEETCODE_NO_SANITIZE vector<T> getAll() const {
        vector<T> out(n);
        for (int i = 0; i < n; i++) out[i] = pointGet(i);
        return out;
    }

    // O(sqrt(N)) -- a[i] = v; one value moves inside the sorted copy, so no re-sort; needs 0 <= i < n, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE void pointAssign(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        int b = i / B;
        push(b);
        T old = vals[i];
        if (old == v) return;
        vals[i] = v;
        vector<T>& s = srt[b];
        s.erase(lower_bound(s.begin(), s.end(), old));
        s.insert(upper_bound(s.begin(), s.end(), v), v);
        if (sumReady) buildPf(b);
    }

    // O(sqrt(N)) -- a[i] = max(a[i], v); needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmax(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        if (v > pointGet(i)) pointAssign(i, v);
    }

    // O(sqrt(N)) -- a[i] = min(a[i], v); needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmin(int i, T v) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        if (v < pointGet(i)) pointAssign(i, v);
    }

    // O(sqrt(N)) -- a[i] += delta; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointAdd(int i, T delta) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        pointAssign(i, pointGet(i) + delta);
    }

    // O(sqrt(N)*log(N)) -- sum of the whole array a[0..n-1] (rangeSum(0, n - 1)); needs n >= 1, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE auto sumAll() {
        if (n < 1) throw out_of_range("sumAll: needs n >= 1");
        return rangeSum(0, n - 1);
    }

};
