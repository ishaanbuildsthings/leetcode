// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/bit-of-trees-order-stats-sums-xor/sparse-fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: countGtX countGteX countInValRange countLtX countLteX countOccurrences kthInValRange kthSmallest largestLtX largestLteX leftmostInValRange maxAll minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeMax rangeMin rangeSum rightmostInValRange smallestGtX smallestGteX sumAbsDiffToX sumAll sumGtX sumGteX sumInValRange sumKthLargestRange sumKthSmallestRange sumLargestK sumLtX sumLteX sumSmallestK xorGtX xorGteX xorInValRange xorLtX xorLteX
// @data-structure-type: bit-of-trees
// @complexities:
//   countGtX: log(U)*log(U)
//   countGteX: log(U)*log(U)
//   countInValRange: log(U)*log(U)
//   countLtX: log(U)*log(U)
//   countLteX: log(U)*log(U)
//   countOccurrences: log(U)*log(U)
//   kthInValRange: log(U)*log(U)
//   kthSmallest: log(U)*log(U)
//   largestLtX: log(U)*log(U)
//   largestLteX: log(U)*log(U)
//   leftmostInValRange: log(U)*log(U)
//   pointAdd: log(U)*log(U)
//   pointAssign: log(U)*log(U)
//   pointChmax: log(U)*log(U)
//   pointChmin: log(U)*log(U)
//   pointGet: 1
//   rangeMax: log(U)*log(U)
//   rangeMin: log(U)*log(U)
//   rangeSum: log(U)*log(U)
//   rightmostInValRange: log(U)*log(U)
//   smallestGtX: log(U)*log(U)
//   smallestGteX: log(U)*log(U)
//   sumAbsDiffToX: log(U)*log(U)
//   sumGtX: log(U)*log(U)
//   sumGteX: log(U)*log(U)
//   sumInValRange: log(U)*log(U)
//   sumKthLargestRange: log(U)*log(U)
//   sumKthSmallestRange: log(U)*log(U)
//   sumLargestK: log(U)*log(U)
//   sumLtX: log(U)*log(U)
//   sumLteX: log(U)*log(U)
//   sumSmallestK: log(U)*log(U)
//   xorGtX: log(U)*log(U)
//   xorGteX: log(U)*log(U)
//   xorInValRange: log(U)*log(U)
//   xorLtX: log(U)*log(U)
//   xorLteX: log(U)*log(U)
//   sumAll: log(U)*log(U)
//   minAll: log(U)*log(U)
//   maxAll: log(U)*log(U)
//   build: 1
// @memory:
//   layout: sparse
//   node: L[1*log(U)*log(U)] R[1*log(U)*log(U)] C[1*log(U)*log(U)] S[1*log(U)*log(U)] X[1*log(U)*log(U)]
//   tags: none
//   other: root[1*log(U)] vals[1]
//   note: any index range [lo, hi], every position starting at 0; only nonzero values are stored, and the zeros of [l, r] are counted in closed form; U = the larger of the index range and the value range [valLo, valHi]; sizes are per point update

// a[l..r] as a sorted multiset, with point updates. A Fenwick tree (BIT) over the index range [lo, hi]: BIT node j is a
// dynamic value seg tree over [valLo, valHi] holding the values of a[j - lowbit(j) .. j - 1]. The multiset of a[l..r]
// is the
// BIT prefix of r + 1 minus the prefix of l, so a query walks down those ~2 log N value trees together (pos adds, neg
// subtracts). Values are integers; query arguments (x, lowVal, ...) can be anything.
// Sparse: every position of [lo, hi] starts at 0 and only nonzero values are stored; the zeros of [l, r] (its length
// minus the stored values in it) sit between the stored negatives and positives.
// T: int, long long, ...; sums are kept in S (long long for small T).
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
struct SparseDynamicOrderStats {
    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    struct SafeHash {
        size_t operator()(long long x) const {
            static const unsigned long long seed = chrono::steady_clock::now().time_since_epoch().count();
            unsigned long long z = (unsigned long long)x + seed + 0x9e3779b97f4a7c15ULL;
            z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
            z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
            return z ^ (z >> 31);
        }
    };
    long long lo, hi, vlo, vhi;
    unordered_map<long long, T, SafeHash> vals;     // nonzero values only
    unordered_map<long long, int, SafeHash> root;   // BIT node -> its value tree (missing: empty)
    struct Node {  // a node's fields side by side: a walk reads them together (faster than one array per field)
        S Sm = S(0);
        T X = T(0);
        int L = 0;
        int R = 0;
        int C = 0;
    };
    HotVector<Node> nd;  // node 0 = the empty tree

    // O(1) -- indices: any integers in [lo, hi], every position starting at 0; every value a[i] ever holds must lie in
    // [valLo, valHi] (U = the larger of the two ranges' sizes)
    SparseDynamicOrderStats(long long lo, long long hi, long long valLo, long long valHi)
        : lo(lo), hi(hi), vlo(valLo), vhi(valHi), nd(1) {}

    // O(1) -- a[i]; 0 if never updated; needs lo <= i <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(long long i) const {
        if (i < lo || i > hi) throw out_of_range("pointGet: needs lo <= i <= hi");
        return vals.count(i) ? vals.at(i) : T(0);
    }

    // O(logU * logU) -- a[i] = v; needs lo <= i <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointAssign(long long i, T v) {
        if (i < lo || i > hi) throw out_of_range("pointAssign: needs lo <= i <= hi");
        T old = pointGet(i);
        if (v == old) return;
        if (old != T(0)) add(i, old, -1);
        if (v != T(0)) add(i, v, 1), vals[i] = v;
        else vals.erase(i);
    }

    // O(logU * logU) -- a[i] += v; needs lo <= i <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointAdd(long long i, T v) {
        if (i < lo || i > hi) throw out_of_range("pointAdd: needs lo <= i <= hi");
        pointAssign(i, pointGet(i) + v);
    }

    // O(logU * logU) -- a[i] = max(a[i], v); needs lo <= i <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmax(long long i, T v) {
        if (i < lo || i > hi) throw out_of_range("pointChmax: needs lo <= i <= hi");
        pointAssign(i, max(pointGet(i), v));
    }

    // O(logU * logU) -- a[i] = min(a[i], v); needs lo <= i <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmin(long long i, T v) {
        if (i < lo || i > hi) throw out_of_range("pointChmin: needs lo <= i <= hi");
        pointAssign(i, min(pointGet(i), v));
    }

    // O(logU * logU) -- # of i in [l, r] with a[i] == x; never-updated indices count as 0; needs lo <= l <= r <= hi,
    // else throws out_of_range
    LEETCODE_NO_SANITIZE long long countOccurrences(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countOccurrences: needs lo <= l <= r <= hi");
        return countInValRange(l, r, x, x);
    }

    // O(logU * logU) -- # of i in [l, r] with lowVal <= a[i] <= highVal; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long countInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countInValRange: needs lo <= l <= r <= hi");
        if (highVal < lowVal) return 0;
        return countBelow(l, r, ub(highVal)) - countBelow(l, r, lb(lowVal));
    }

    // O(logU * logU) -- # of values < x in a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi, else
    // throws out_of_range
    LEETCODE_NO_SANITIZE long long countLtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countLtX: needs lo <= l <= r <= hi");
        return countBelow(l, r, lb(x));
    }

    // O(logU * logU) -- # of values <= x in a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi, else
    // throws out_of_range
    LEETCODE_NO_SANITIZE long long countLteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countLteX: needs lo <= l <= r <= hi");
        return countBelow(l, r, ub(x));
    }

    // O(logU * logU) -- # of values > x in a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi, else
    // throws out_of_range
    LEETCODE_NO_SANITIZE long long countGtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countGtX: needs lo <= l <= r <= hi");
        return r - l + 1 - countBelow(l, r, ub(x));
    }

    // O(logU * logU) -- # of values >= x in a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi, else
    // throws out_of_range
    LEETCODE_NO_SANITIZE long long countGteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("countGteX: needs lo <= l <= r <= hi");
        return r - l + 1 - countBelow(l, r, lb(x));
    }

    // O(logU * logU) -- the k-th smallest of a[l..r] (k = 1 is the min); never-updated indices count as 0; needs
    // lo <= l <= r <= hi and 1 <= k <= r - l + 1, else throws out_of_range
    LEETCODE_NO_SANITIZE T kthSmallest(long long l, long long r, long long k) const {
        if (l < lo || l > r || r > hi) throw out_of_range("kthSmallest: needs lo <= l <= r <= hi");
        if (k < 1 || k > r - l + 1) throw out_of_range("kthSmallest: needs 1 <= k <= r - l + 1");
        return kth(l, r, k);
    }

    // O(logU * logU) -- min of a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE T rangeMin(long long l, long long r) const {
        if (l < lo || l > r || r > hi) throw out_of_range("rangeMin: needs lo <= l <= r <= hi");
        return kth(l, r, 1);
    }

    // O(logU * logU) -- max of a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE T rangeMax(long long l, long long r) const {
        if (l < lo || l > r || r > hi) throw out_of_range("rangeMax: needs lo <= l <= r <= hi");
        return kth(l, r, r - l + 1);
    }

    // O(logU * logU) -- smallest value >= x in a[l..r], or nullopt; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE optional<T> smallestGteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("smallestGteX: needs lo <= l <= r <= hi");
        long long c = countBelow(l, r, lb(x));
        if (c == r - l + 1) return nullopt;
        return kth(l, r, c + 1);
    }

    // O(logU * logU) -- smallest value > x in a[l..r], or nullopt; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE optional<T> smallestGtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("smallestGtX: needs lo <= l <= r <= hi");
        long long c = countBelow(l, r, ub(x));
        if (c == r - l + 1) return nullopt;
        return kth(l, r, c + 1);
    }

    // O(logU * logU) -- largest value <= x in a[l..r], or nullopt; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE optional<T> largestLteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("largestLteX: needs lo <= l <= r <= hi");
        long long c = countBelow(l, r, ub(x));
        if (c == 0) return nullopt;
        return kth(l, r, c);
    }

    // O(logU * logU) -- largest value < x in a[l..r], or nullopt; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE optional<T> largestLtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("largestLtX: needs lo <= l <= r <= hi");
        long long c = countBelow(l, r, lb(x));
        if (c == 0) return nullopt;
        return kth(l, r, c);
    }

    // O(logU * logU) -- a[l] + ... + a[r]; never-updated indices count as 0; needs lo <= l <= r <= hi, else throws
    // out_of_range
    LEETCODE_NO_SANITIZE S rangeSum(long long l, long long r) const {
        if (l < lo || l > r || r > hi) throw out_of_range("rangeSum: needs lo <= l <= r <= hi");
        return sumFirst(l, r, r - l + 1);
    }

    // O(logU * logU) -- sum of the a[i] in [l, r] with lowVal <= a[i] <= highVal; never-updated indices count as 0;
    // needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE S sumInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumInValRange: needs lo <= l <= r <= hi");
        if (highVal < lowVal) return 0;
        return sumBelow(l, r, ub(highVal)) - sumBelow(l, r, lb(lowVal));
    }

    // O(logU * logU) -- sum of the values < x in a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi,
    // else throws out_of_range
    LEETCODE_NO_SANITIZE S sumLtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumLtX: needs lo <= l <= r <= hi");
        return sumBelow(l, r, lb(x));
    }

    // O(logU * logU) -- sum of the values <= x in a[l..r]; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE S sumLteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumLteX: needs lo <= l <= r <= hi");
        return sumBelow(l, r, ub(x));
    }

    // O(logU * logU) -- sum of the values > x in a[l..r]; never-updated indices count as 0; needs lo <= l <= r <= hi,
    // else throws out_of_range
    LEETCODE_NO_SANITIZE S sumGtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumGtX: needs lo <= l <= r <= hi");
        return sumFirst(l, r, r - l + 1) - sumBelow(l, r, ub(x));
    }

    // O(logU * logU) -- sum of the values >= x in a[l..r]; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE S sumGteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumGteX: needs lo <= l <= r <= hi");
        return sumFirst(l, r, r - l + 1) - sumBelow(l, r, lb(x));
    }

    // O(logU * logU) -- sum of the k smallest values in a[l..r]; never-updated indices count as 0; needs
    // lo <= l <= r <= hi and 0 <= k <= r - l + 1, else throws out_of_range
    LEETCODE_NO_SANITIZE S sumSmallestK(long long l, long long r, long long k) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumSmallestK: needs lo <= l <= r <= hi");
        if (k < 0 || k > r - l + 1) throw out_of_range("sumSmallestK: needs 0 <= k <= r - l + 1");
        return sumFirst(l, r, k);
    }

    // O(logU * logU) -- sum of the k largest values in a[l..r]; never-updated indices count as 0; needs
    // lo <= l <= r <= hi and 0 <= k <= r - l + 1, else throws out_of_range
    LEETCODE_NO_SANITIZE S sumLargestK(long long l, long long r, long long k) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumLargestK: needs lo <= l <= r <= hi");
        long long n = r - l + 1;
        if (k < 0 || k > n) throw out_of_range("sumLargestK: needs 0 <= k <= r - l + 1");
        return sumFirst(l, r, n) - sumFirst(l, r, n - k);
    }

    // O(logU * logU) -- sum of the kFrom-th..kTo-th smallest values of a[l..r] (1-indexed, inclusive); never-updated
    // indices count as 0; needs lo <= l <= r <= hi and 1 <= kFrom <= kTo <= r - l + 1, else throws out_of_range
    LEETCODE_NO_SANITIZE S sumKthSmallestRange(long long l, long long r, long long kFrom, long long kTo) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumKthSmallestRange: needs lo <= l <= r <= hi");
        if (kFrom < 1 || kFrom > kTo || kTo > r - l + 1)
            throw out_of_range("sumKthSmallestRange: needs 1 <= kFrom <= kTo <= r - l + 1");
        return sumFirst(l, r, kTo) - sumFirst(l, r, kFrom - 1);
    }

    // O(logU * logU) -- sum of the kFrom-th..kTo-th largest values of a[l..r] (1-indexed, inclusive; (1, 3) = the 3
    // biggest); never-updated indices count as 0; needs lo <= l <= r <= hi and 1 <= kFrom <= kTo <= r - l + 1, else
    // throws out_of_range
    LEETCODE_NO_SANITIZE S sumKthLargestRange(long long l, long long r, long long kFrom, long long kTo) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumKthLargestRange: needs lo <= l <= r <= hi");
        long long n = r - l + 1;
        if (kFrom < 1 || kFrom > kTo || kTo > n)
            throw out_of_range("sumKthLargestRange: needs 1 <= kFrom <= kTo <= r - l + 1");
        return sumFirst(l, r, n - kFrom + 1) - sumFirst(l, r, n - kTo);
    }

    // O(logU * logU) -- sum of |a[i] - x| over i in [l, r]; never-updated indices count as 0; needs
    // lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE S sumAbsDiffToX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("sumAbsDiffToX: needs lo <= l <= r <= hi");
        long long rk = lb(x), c = countBelow(l, r, rk);
        S s = sumBelow(l, r, rk);
        return S(x) * c - s + (sumFirst(l, r, r - l + 1) - s) - S(x) * (r - l + 1 - c);
    }

    // O(log(U)*log(U)) -- sum of the whole array a[lo..hi] (rangeSum(lo, hi)); never-updated indices count as 0
    LEETCODE_NO_SANITIZE auto sumAll() { return rangeSum(lo, hi); }

    // O(log(U)*log(U)) -- min of the whole array a[lo..hi] (rangeMin(lo, hi)); never-updated indices count as 0
    LEETCODE_NO_SANITIZE auto minAll() { return rangeMin(lo, hi); }

    // O(log(U)*log(U)) -- max of the whole array a[lo..hi] (rangeMax(lo, hi)); never-updated indices count as 0
    LEETCODE_NO_SANITIZE auto maxAll() { return rangeMax(lo, hi); }

    // O(logU * logU) -- index of the k-th (1-indexed, left to right) i in [l, r] with lowVal <= a[i] <= highVal, or lo
    // - 1; never-updated indices count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long kthInValRange(long long l, long long r, long long k, T lowVal, T highVal) const {
        if (l < lo || l > r || r > hi) throw out_of_range("kthInValRange: needs lo <= l <= r <= hi");
        if (highVal < lowVal || k < 1) return lo - 1;
        if (l > lo) k += countInValRange(lo, l - 1, lowVal, highVal);  // now the k-th of the whole array
        bool zeroOk = lowVal <= T(0) && T(0) <= highVal;
        long long i = 0, size = hi - lo + 1, step = 1;
        while (step <= size / 2) step *= 2;
        for (; step; step >>= 1) {  // walk down the BIT: the first i indices always have fewer than k of them
            if (step > size - i) continue;
            auto it = root.find(i + step);
            int t = it == root.end() ? 0 : it->second;
            long long c = treeBelow(t, ub(highVal)) - treeBelow(t, lb(lowVal));
            if (zeroOk) c += step - nd[t].C;  // this BIT node covers step indices; the ones not stored are 0
            if (c < k) k -= c, i += step;
        }
        return i <= r - lo ? lo + i : lo - 1;
    }

    // O(logU * logU) -- index of the first i in [l, r] with lowVal <= a[i] <= highVal, or lo - 1; never-updated indices
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long leftmostInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < lo || l > r || r > hi) throw out_of_range("leftmostInValRange: needs lo <= l <= r <= hi");
        return kthInValRange(l, r, 1, lowVal, highVal);
    }

    // O(logU * logU) -- index of the last i in [l, r] with lowVal <= a[i] <= highVal, or lo - 1; never-updated indices
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE long long rightmostInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < lo || l > r || r > hi) throw out_of_range("rightmostInValRange: needs lo <= l <= r <= hi");
        return kthInValRange(l, r, countInValRange(l, r, lowVal, highVal), lowVal, highVal);
    }

    // ---- internals ----

    // a[i] = v gains d copies in every BIT node covering i
    LEETCODE_NO_SANITIZE void add(long long i, T v, int d) {
        for (long long j = i - lo + 1, m = hi - lo + 1; j <= m; j += j & -j) {
            auto it = root.find(j);
            int t = ins(it == root.end() ? 0 : it->second, v, d);
            root[j] = t;
        }
    }

    // trees to add / subtract for a[l..r]; returns the zeros in a[l..r]
    LEETCODE_NO_SANITIZE long long sides(long long l, long long r, vector<int>& pos, vector<int>& neg) const {
        for (long long j = r - lo + 1; j; j &= j - 1) if (auto it = root.find(j);
            it != root.end()) pos.push_back(it->second);
        for (long long j = l - lo; j; j &= j - 1) if (auto it = root.find(j);
            it != root.end()) neg.push_back(it->second);
        return (r - l + 1) - total(pos, neg, [&](int t) { return nd[t].C; });
    }

    // # of stored (nonzero) values < x
    LEETCODE_NO_SANITIZE long long storedBelow(const vector<int>& pos, const vector<int>& neg, long long x) const {
        if (x <= vlo) return 0;
        if (x > vhi) return total(pos, neg, [&](int t) { return nd[t].C; });
        return belowIn(pos, neg, x).first;
    }

    // the k-th smallest of a[l..r], 1 <= k <= r - l + 1
    LEETCODE_NO_SANITIZE T kth(long long l, long long r, long long k) const {
        vector<int> pos, neg;
        long long zeros = sides(l, r, pos, neg), negs = storedBelow(pos, neg, 0);
        if (k <= negs) return kthIn(pos, neg, k);
        if (k <= negs + zeros) return T(0);
        return kthIn(pos, neg, k - zeros);
    }

    // # of values < x in a[l..r]
    LEETCODE_NO_SANITIZE long long countBelow(long long l, long long r, long long x) const {
        vector<int> pos, neg;
        long long zeros = sides(l, r, pos, neg);
        return storedBelow(pos, neg, x) + (0 < x ? zeros : 0);
    }

    // sum of the k smallest of a[l..r], 0 <= k <= r - l + 1 (zeros add nothing)
    LEETCODE_NO_SANITIZE S sumFirst(long long l, long long r, long long k) const {
        vector<int> pos, neg;
        long long zeros = sides(l, r, pos, neg), negs = storedBelow(pos, neg, 0);
        return sumFirstIn(pos, neg, k <= negs ? k : max(negs, k - zeros));
    }

    // sum of the values < x in a[l..r] (zeros add nothing)
    LEETCODE_NO_SANITIZE S sumBelow(long long l, long long r, long long x) const {
        if (x <= vlo) return 0;
        vector<int> pos, neg;
        sides(l, r, pos, neg);
        return x > vhi ? total(pos, neg, [&](int t) { return nd[t].Sm; }) : belowIn(pos, neg, x).second;
    }

    // O(logU * logU) -- xor of the values < x in a[l..r] (copies count); 0 if there are none; never-updated indices
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE T xorLtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("xorLtX: needs lo <= l <= r <= hi");
        return xorBelow(l, r, lb(x));
    }

    // O(logU * logU) -- xor of the values <= x in a[l..r] (copies count); 0 if there are none; never-updated indices
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE T xorLteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("xorLteX: needs lo <= l <= r <= hi");
        return xorBelow(l, r, ub(x));
    }

    // O(logU * logU) -- xor of the values > x in a[l..r] (copies count); 0 if there are none; never-updated indices
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE T xorGtX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("xorGtX: needs lo <= l <= r <= hi");
        return xorBelow(l, r, vhi + 1) ^ xorBelow(l, r, ub(x));
    }

    // O(logU * logU) -- xor of the values >= x in a[l..r] (copies count); 0 if there are none; never-updated indices
    // count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE T xorGteX(long long l, long long r, T x) const {
        if (l < lo || l > r || r > hi) throw out_of_range("xorGteX: needs lo <= l <= r <= hi");
        return xorBelow(l, r, vhi + 1) ^ xorBelow(l, r, lb(x));
    }

    // O(logU * logU) -- xor of the a[i] in [l, r] with lowVal <= a[i] <= highVal (copies count); 0 if there are none;
    // never-updated indices count as 0; needs lo <= l <= r <= hi, else throws out_of_range
    LEETCODE_NO_SANITIZE T xorInValRange(long long l, long long r, T lowVal, T highVal) const {
        if (l < lo || l > r || r > hi) throw out_of_range("xorInValRange: needs lo <= l <= r <= hi");
        if (highVal < lowVal) return T(0);
        return xorBelow(l, r, ub(highVal)) ^ xorBelow(l, r, lb(lowVal));
    }

    // xor of the values < x in a[l..r] (the zeros add nothing)
    LEETCODE_NO_SANITIZE T xorBelow(long long l, long long r, long long x) const {
        if (x <= vlo) return T(0);
        vector<int> pos, neg;
        sides(l, r, pos, neg);
        T res = 0;
        if (x > vhi) {
            for (int t : pos) res ^= nd[t].X;
            for (int t : neg) res ^= nd[t].X;
            return res;
        }
        long long nl = vlo, nh = vhi;
        while (nl != nh) {
            long long mid = nl + (nh - nl) / 2;
            if (x <= mid) goLeft(pos), goLeft(neg), nh = mid;
            else {  // the whole left half is below x
                for (int t : pos) res ^= nd[nd[t].L].X;
                for (int t : neg) res ^= nd[nd[t].L].X;
                goRight(pos), goRight(neg), nl = mid + 1;
            }
        }
        return res;
    }

    // ---- internals: walks over the value trees in pos (added) and neg (subtracted) ----

    // # of values < x in one value tree
    LEETCODE_NO_SANITIZE long long treeBelow(int t, long long x) const {
        if (x <= vlo) return 0;
        if (x > vhi) return nd[t].C;
        long long nl = vlo, nh = vhi, cnt = 0;
        while (t && nl != nh) {
            long long mid = nl + (nh - nl) / 2;
            if (x <= mid) t = nd[t].L, nh = mid;
            else cnt += nd[nd[t].L].C, t = nd[t].R, nl = mid + 1;
        }
        return cnt;
    }

    // a value threshold as "values < this": lb(x) = x, ub(x) = x + 1 (integers)
    LEETCODE_NO_SANITIZE static long long lb(T x) { return (long long)x; }
    LEETCODE_NO_SANITIZE static long long ub(T x) { return (long long)x + 1; }

    LEETCODE_NO_SANITIZE int newNode() {
        Node n;
        n.L = 0, n.R = 0, n.C = 0, n.Sm = S(0), n.X = T(0);
        nd.push_back(n);
        return (int)nd.size() - 1;
    }

    // tree t (0: a new one) with d more copies of v
    LEETCODE_NO_SANITIZE int ins(int t, T v, int d) {
        if (!t) t = newNode();
        int top = t;
        long long nl = vlo, nh = vhi;
        while (true) {
            nd[t].C += d;
            nd[t].Sm += S(v) * d;
            if (d & 1) nd[t].X ^= v;
            if (nl == nh) return top;
            long long mid = nl + (nh - nl) / 2;
            if (v <= mid) {
                if (!nd[t].L) { int x = newNode(); nd[t].L = x; }
                t = nd[t].L, nh = mid;
            } else {
                if (!nd[t].R) { int x = newNode(); nd[t].R = x; }
                t = nd[t].R, nl = mid + 1;
            }
        }
    }

    // get(t): node t's field
    template <class F> auto total(const vector<int>& pos, const vector<int>& neg, F get) const {
        decltype(get(0)) s = 0;
        for (int t : pos) s += get(t);
        for (int t : neg) s -= get(t);
        return s;
    }
    LEETCODE_NO_SANITIZE void goLeft(vector<int>& v) const { for (int& t : v) t = nd[t].L; }
    LEETCODE_NO_SANITIZE void goRight(vector<int>& v) const { for (int& t : v) t = nd[t].R; }
    LEETCODE_NO_SANITIZE long long leftCount(const vector<int>& pos, const vector<int>& neg) const {
        long long c = 0;
        for (int t : pos) c += nd[nd[t].L].C;
        for (int t : neg) c -= nd[nd[t].L].C;
        return c;
    }

    // the k-th smallest value, 1 <= k <= the trees' count
    LEETCODE_NO_SANITIZE T kthIn(vector<int> pos, vector<int> neg, long long k) const {
        long long nl = vlo, nh = vhi;
        while (nl != nh) {
            long long mid = nl + (nh - nl) / 2, c = leftCount(pos, neg);
            if (k <= c) goLeft(pos), goLeft(neg), nh = mid;
            else k -= c, goRight(pos), goRight(neg), nl = mid + 1;
        }
        return T(nl);
    }

    // # of values < x, valLo < x <= valHi, and their sum
    LEETCODE_NO_SANITIZE pair<long long, S> belowIn(vector<int> pos, vector<int> neg, long long x) const {
        long long nl = vlo, nh = vhi, cnt = 0;
        S sm = 0;
        while (nl != nh) {
            long long mid = nl + (nh - nl) / 2;
            if (x <= mid) goLeft(pos), goLeft(neg), nh = mid;
            else {  // the whole left half is below x
                cnt += leftCount(pos, neg);
                for (int t : pos) sm += nd[nd[t].L].Sm;
                for (int t : neg) sm -= nd[nd[t].L].Sm;
                goRight(pos), goRight(neg), nl = mid + 1;
            }
        }
        return {cnt, sm};
    }

    // sum of the k smallest values, 0 <= k <= the trees' count
    LEETCODE_NO_SANITIZE S sumFirstIn(vector<int> pos, vector<int> neg, long long k) const {
        if (k <= 0) return 0;
        long long nl = vlo, nh = vhi;
        S res = 0;
        while (nl != nh) {
            long long mid = nl + (nh - nl) / 2, c = leftCount(pos, neg);
            if (k <= c) goLeft(pos), goLeft(neg), nh = mid;
            else {  // the whole left half is among the k smallest
                k -= c;
                for (int t : pos) res += nd[nd[t].L].Sm;
                for (int t : neg) res -= nd[nd[t].L].Sm;
                goRight(pos), goRight(neg), nl = mid + 1;
            }
        }
        return res + S(k) * S(nl);
    }
};
