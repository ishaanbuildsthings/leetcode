// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/sets/value-tree-with-sums-gcd-lcm-minmax/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: add addCount clear count countDistinct countGtX countGteX countInValRange countLtX countLteX firstIndex gcdOfAll gcdOfGtX gcdOfGteX gcdOfInValRange gcdOfKthLargestRange gcdOfKthSmallestRange gcdOfLargestK gcdOfLtX gcdOfLteX gcdOfSmallestK kth largestLtX largestLteX lastIndex lcmOfAll lcmOfGtX lcmOfGteX lcmOfInValRange lcmOfKthLargestRange lcmOfKthSmallestRange lcmOfLargestK lcmOfLtX lcmOfLteX lcmOfSmallestK max medianHigh medianLow min pop popMax popMin remove removeAll removeCount removeInValRange removeLargestK removeSmallestK size smallestGtX smallestGteX sumAbsDiffToMedian sumAbsDiffToX sumAll sumGtX sumGteX sumInValRange sumKthLargestRange sumKthSmallestRange sumLargestK sumLtX sumLteX sumSmallestK
// @data-structure-type: value-tree
// @values: online-range
// @keys: numbers
// @tracks: minmax
// @complexities:
//   add: log(U)*log(U)
//   addCount: log(U)*log(U)
//   clear: 1 amortized
//   count: log(U)
//   countDistinct: 1
//   countGtX: log(U)
//   countGteX: log(U)
//   countInValRange: log(U)
//   countLtX: log(U)
//   countLteX: log(U)
//   firstIndex: log(U)
//   gcdOfAll: 1
//   gcdOfGtX: log(U)*log(U)
//   gcdOfGteX: log(U)*log(U)
//   gcdOfInValRange: log(U)*log(U)
//   gcdOfKthLargestRange: log(U)*log(U)
//   gcdOfKthSmallestRange: log(U)*log(U)
//   gcdOfLargestK: log(U)*log(U)
//   gcdOfLtX: log(U)*log(U)
//   gcdOfLteX: log(U)*log(U)
//   gcdOfSmallestK: log(U)*log(U)
//   kth: log(U)
//   largestLtX: log(U)
//   largestLteX: log(U)
//   lastIndex: log(U)
//   lcmOfAll: 1
//   lcmOfGtX: log(U)*log(U)
//   lcmOfGteX: log(U)*log(U)
//   lcmOfInValRange: log(U)*log(U)
//   lcmOfKthLargestRange: log(U)*log(U)
//   lcmOfKthSmallestRange: log(U)*log(U)
//   lcmOfLargestK: log(U)*log(U)
//   lcmOfLtX: log(U)*log(U)
//   lcmOfLteX: log(U)*log(U)
//   lcmOfSmallestK: log(U)*log(U)
//   max: 1
//   medianHigh: log(U)
//   medianLow: log(U)
//   min: 1
//   pop: log(U)*log(U)
//   popMax: log(U)*log(U)
//   popMin: log(U)*log(U)
//   remove: log(U)*log(U)
//   removeAll: log(U)*log(U)
//   removeCount: log(U)*log(U)
//   removeInValRange: log(U)*log(U) amortized
//   removeLargestK: log(U) amortized
//   removeSmallestK: log(U) amortized
//   size: 1
//   smallestGtX: log(U)
//   smallestGteX: log(U)
//   sumAbsDiffToMedian: log(U)
//   sumAbsDiffToX: log(U)
//   sumAll: 1
//   sumGtX: log(U)
//   sumGteX: log(U)
//   sumInValRange: log(U)
//   sumKthLargestRange: log(U)
//   sumKthSmallestRange: log(U)
//   sumLargestK: log(U)
//   sumLtX: log(U)
//   sumLteX: log(U)
//   sumSmallestK: log(U)
//   build: 1
// @memory:
//   layout: sparse
//   node: c[1*log(U)] s[1*log(U)] g[1*log(U)] m[1*log(U)]
//   tags: none
//   other: children[2*log(U)]
//   note: per add of a new value, one node per level of its root path; U = hi - lo + 1. C++: each multiset owns its node pool (node 0 = empty); Python: dicts keyed by heap index
// lcmOf... answers -1 once the LCM passes cap, so it never overflows: cap is a constructor argument, the largest T
// (2^63 - 1 for long long) by default; pass your own, e.g. FlatPool<long long> s(lo, hi, 1000000000LL). Removing
// values is safe: every node keeps the capped LCM of just its own values, so once the values that pushed it past cap
// are gone, lcmOf... is exact again. Values must be >= 0 (add / addCount of a negative one is an error). An empty
// selection gives the identity: gcd 0, LCM 1.

// Ordered multiset of integers in a known range [lo, hi] (values not known ahead): a dynamic tree over the value range,
// each node keeping how many copies, their sum,, their gcd, their LCM are below it. Each multiset owns its node pool
// (freed when it goes out of scope; clear() keeps it for reuse); node 0 is the empty block.
// k-th / sums of the k smallest descend by counts.
// T: int, long long, ...; sums in S (long long for small T).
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

// A minimal growable array: unlike vector, its accessors always inline, even with sanitizers skipped
template <typename U>
struct FlatPool {
    U* items = nullptr;
    int count = 0, room = 0;
    explicit FlatPool(int size = 0) { resize(size); }
    FlatPool(const FlatPool& other) { *this = other; }
    FlatPool& operator=(const FlatPool& other) {
        if (this == &other) return *this;
        delete[] items;
        count = room = other.count;
        items = count ? new U[count] : nullptr;
        std::copy(other.items, other.items + count, items);
        return *this;
    }
    ~FlatPool() { delete[] items; }
    void reserve(size_t want) {
        if ((long long)want <= room) return;
        U* grown = new U[want];
        std::copy(items, items + count, grown);
        delete[] items;
        items = grown, room = (int)want;
    }
    void resize(int size) {
        reserve(size);
        for (int i = count; i < size; i++) items[i] = U{};
        count = size;
    }
    LEETCODE_NO_SANITIZE_INLINE void push_back(const U& value) {
        if (count == room) reserve(room ? 2LL * room : 16);
        items[count++] = value;
    }
    LEETCODE_NO_SANITIZE_INLINE void pop_back() { count--; }
    LEETCODE_NO_SANITIZE_INLINE U& back() { return items[count - 1]; }
    LEETCODE_NO_SANITIZE_INLINE bool empty() const { return !count; }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return count; }
    void clear() { count = 0; }
    LEETCODE_NO_SANITIZE_INLINE U& operator[](int i) { return items[i]; }
    LEETCODE_NO_SANITIZE_INLINE const U& operator[](int i) const { return items[i]; }
};

template <typename T>
struct ValueTreeMultiset {
    T cap;  // lcmOf... is -1 past it
    T lc(T a, T b) const {
        // capped LCM: 0 if either is 0, else -1 if either is -1 (too big), else the LCM or -1 past cap
        if (a == 0 || b == 0) return 0;
        if (a < 0 || b < 0) return -1;
        T r;
        if (__builtin_mul_overflow(a / gcd(a, b), b, &r) || r > cap) return -1;
        return r;
    }
    template <class K>
    LEETCODE_NO_SANITIZE static K noneOf() {  // the lowest value of K, part by part for pairs and tuples
        if constexpr (is_arithmetic_v<K>) return numeric_limits<K>::lowest();
        else return apply([](auto... parts) { return K{noneOf<decltype(parts)>()...}; }, K{});
    }
    // what largestLtX, smallestGtX, ... return when nothing qualifies: compare with ms.NONE. It is the lowest T, so a
    // real value equal to it reads as "nothing"
    static inline const T NONE = noneOf<T>();

    using S = conditional_t<(sizeof(T) < sizeof(long long)), long long, T>;
    struct Node { long long c; S s; T gcdv; T lcmv = 1; int l, r; };  // copies, sum, gcd, LCM below
    FlatPool<Node> pool{1};  // node 0: empty, its children are itself
    long long lo, hi, n = 0, d = 0;
    struct Info { T v; long long before, c; S sb; };  // a value, copies before it, its copies, sum before it
    T mn{}, mx{};  // kept current by addRaw while n > 0
    S total = 0;
    int root = 0;

    // O(1) -- an empty multiset for values in [lo, hi] (any long long range, negative is fine)
    ValueTreeMultiset(long long lo, long long hi, T cap = numeric_limits<T>::max()) : lo(lo), hi(hi), cap(cap) {}


    // optional -- reserve room for this many nodes up front
    LEETCODE_NO_SANITIZE void reservePool(size_t nodes) { pool.reserve(nodes); }

    LEETCODE_NO_SANITIZE int make() {
        pool.push_back(Node{});
        return (int)pool.size() - 1;
    }

    LEETCODE_NO_SANITIZE long long insert(T x, long long c) {  // returns x's new count
        if (!root) root = make();
        int path[130], dep = 0, y = root;
        long long a = lo, b = hi;
        while (true) {
            path[dep++] = y;
            if (a == b) break;
            long long m = a + (b - a) / 2;
            bool right = x > m;
            int ch = right ? pool[y].r : pool[y].l;
            if (!ch) {
                ch = make();
                (right ? pool[y].r : pool[y].l) = ch;
            }
            y = ch;
            if (right) a = m + 1;
            else b = m;
        }
        long long old = pool[y].c;
        long long pres = (old + c > 0) - (old > 0);
        d += pres;
        for (int k = 0; k < dep; k++) {
            Node& v = pool[path[k]];
            v.c += c;
            v.s += S(c) * x;
        }
        if (pres) {  // x appeared or disappeared: the gcd / LCM up its path
            pool[y].gcdv = pres > 0 ? x : T(0);
            pool[y].lcmv = pres > 0 ? lc(T(1), x) : T(1);
            for (int k = dep - 2; k >= 0; k--) {
                Node& v = pool[path[k]];
                v.gcdv = gcd(pool[v.l].gcdv, pool[v.r].gcdv);
                v.lcmv = lc(pool[v.l].lcmv, pool[v.r].lcmv);
            }
        }
        return old + c;
    }

    // (copies, sum) of the values < x
    LEETCODE_NO_SANITIZE pair<long long, S> prefix(T x) const {
        if (x <= lo) return {0, 0};
        if (x > hi) return {pool[root].c, pool[root].s};
        long long cnt = 0;
        S sum = 0;
        int y = root;
        long long a = lo, b = hi;
        while (y && a < b) {
            long long m = a + (b - a) / 2;
            if (x <= m) y = pool[y].l, b = m;
            else {
                const Node& L = pool[pool[y].l];
                cnt += L.c, sum += L.s;
                y = pool[y].r, a = m + 1;
            }
        }
        return {cnt, sum};  // y is now the leaf of x (or empty): values < x only
    }

    LEETCODE_NO_SANITIZE long long lt(T x) { return prefix(x).first; }
    LEETCODE_NO_SANITIZE long long le(T x) { return prefix(x + 1).first; }

    LEETCODE_NO_SANITIZE long long countOf(T x) const {  // walk to the leaf of x
        if (x < lo || x > hi) return 0;
        int y = root;
        long long a = lo, b = hi;
        while (y && a < b) {
            long long m = a + (b - a) / 2;
            if (x <= m) y = pool[y].l, b = m;
            else y = pool[y].r, a = m + 1;
        }
        return pool[y].c;
    }
    LEETCODE_NO_SANITIZE S slt(T x) { return prefix(x).second; }
    LEETCODE_NO_SANITIZE S sle(T x) { return prefix(x + 1).second; }

    LEETCODE_NO_SANITIZE T kthAt(long long k) {
        int y = root;
        long long a = lo, b = hi;
        while (a < b) {
            long long m = a + (b - a) / 2;
            long long cl = pool[pool[y].l].c;
            if (k <= cl) y = pool[y].l, b = m;
            else k -= cl, y = pool[y].r, a = m + 1;
        }
        return T(a);
    }

    LEETCODE_NO_SANITIZE Info kthInfo(long long k) {  // the k-th smallest, copies before it, its copies, sum before it
        int y = root;
        long long a = lo, b = hi, before = 0;
        S acc = 0;
        while (a < b) {
            long long m = a + (b - a) / 2;
            const Node& L = pool[pool[y].l];
            if (k <= before + L.c) y = pool[y].l, b = m;
            else before += L.c, acc += L.s, y = pool[y].r, a = m + 1;
        }
        return {T(a), before, pool[y].c, acc};
    }

    LEETCODE_NO_SANITIZE void addRaw(T x, long long c) {  // c copies of x (c < 0 removes); keeps min / max current
        n += c;
        total += S(c) * x;
        long long f = insert(x, c);  // x's new count
        if (c > 0) {
            if (n == c) {  // the set was empty
                mn = mx = x;
                return;
            }
            if (x < mn) mn = x;
            if (x > mx) mx = x;
        } else {
            if (!n) return;
            if (!f) {  // x is gone: it may have been the min / max
                if (x == mn) mn = kthAt(1);
                if (x == mx) mx = kthAt(n);
            }
        }
    }

    LEETCODE_NO_SANITIZE S sumFirst(long long k) {  // sum of the k smallest values
        if (k <= 0) return 0;
        Info f = kthInfo(k);
        return f.sb + S(k - f.before) * f.v;
    }

    LEETCODE_NO_SANITIZE void resetCached() {  // nothing counted: as newly built
        n = d = 0;
        total = 0;
    }

    LEETCODE_NO_SANITIZE void clearData() {  // drop every node but keep the pool's memory for the next adds
        pool.resize(1), root = 0;
    }

    LEETCODE_NO_SANITIZE T gcdWalk(int y, long long a, long long b, long long ql, long long qr) const {
        // gcd of node y's values in [ql, qr]
        if (!y || qr < a || b < ql) return T(0);
        if (ql <= a && b <= qr) return pool[y].gcdv;
        long long m = a + (b - a) / 2;
        return gcd(gcdWalk(pool[y].l, a, m, ql, qr), gcdWalk(pool[y].r, m + 1, b, ql, qr));
    }

    // gcd of the values in [ql, qr]
    LEETCODE_NO_SANITIZE T gcdIn(T ql, T qr) const { return gcdWalk(root, lo, hi, ql, qr); }
    LEETCODE_NO_SANITIZE T gcdLe(T x) const { return gcdWalk(root, lo, hi, lo, x); }  // gcd of the values <= x
    LEETCODE_NO_SANITIZE T gcdGe(T x) const { return gcdWalk(root, lo, hi, x, hi); }  // gcd of the values >= x

    LEETCODE_NO_SANITIZE T lcmWalk(int y, long long a, long long b, long long ql, long long qr) const {
        // LCM of node y's values in [ql, qr]
        if (!y || qr < a || b < ql) return T(1);
        if (ql <= a && b <= qr) return pool[y].lcmv;
        long long m = a + (b - a) / 2;
        return lc(lcmWalk(pool[y].l, a, m, ql, qr), lcmWalk(pool[y].r, m + 1, b, ql, qr));
    }

    // capped LCM of the values in [ql, qr]
    LEETCODE_NO_SANITIZE T lcmIn(T ql, T qr) const { return lcmWalk(root, lo, hi, ql, qr); }
    LEETCODE_NO_SANITIZE T lcmLe(T x) const { return lcmWalk(root, lo, hi, lo, x); }  // capped LCM of the values <= x
    LEETCODE_NO_SANITIZE T lcmGe(T x) const { return lcmWalk(root, lo, hi, x, hi); }  // capped LCM of the values >= x

    // O(logU * logU) -- add one copy of x; throws invalid_argument if x < 0
    LEETCODE_NO_SANITIZE void add(T x) {
        if (x < 0) throw invalid_argument("FlatPool::add: negative value (the LCM needs values >= 0)");
        addRaw(x, 1);
    }

    // O(logU * logU) -- add cnt copies of val (nothing if cnt <= 0); throws invalid_argument if val < 0
    LEETCODE_NO_SANITIZE void addCount(T val, long long cnt) {
        if (val < 0) throw invalid_argument("FlatPool::addCount: negative value (the LCM needs values >= 0)");
        if (cnt > 0) addRaw(val, cnt);
    }

    // O(1) -- LCM (-1 once it passes cap) of all values; 1 if empty
    LEETCODE_NO_SANITIZE T lcmOfAll() {
        return pool[root].lcmv;
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the values > x; 1 if there are none
    LEETCODE_NO_SANITIZE T lcmOfGtX(T x) {
        if (x == numeric_limits<T>::max()) return T(1);
        return lcmGe(x + 1);
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the values >= x; 1 if there are none
    LEETCODE_NO_SANITIZE T lcmOfGteX(T x) {
        return lcmGe(x);
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the values v with lo <= v <= hi; 1 if there are none
    LEETCODE_NO_SANITIZE T lcmOfInValRange(T lo, T hi) {
        return lo <= hi ? lcmIn(lo, hi) : T(1);
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the kFrom-th through kTo-th largest values; RANKS, 1-indexed and
    // inclusive: (1, 1) is just the largest, (5, 8) the 5th, 6th, 7th and 8th largest, (1, size) every value (copies
    // count); throws out_of_range unless 1 <= kFrom <= kTo <= size
    LEETCODE_NO_SANITIZE T lcmOfKthLargestRange(long long kFrom, long long kTo) {
        if (kFrom < 1 || kFrom > kTo
            || kTo > n) throw out_of_range("lcmOfKthLargestRange: needs 1 <= kFrom <= kTo <= size");
        T a = kthAt(n - kTo + 1);
        return lcmIn(a, kthAt(n - kFrom + 1));
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the kFrom-th through kTo-th smallest values; RANKS, 1-indexed
    // and inclusive: (1, 1) is just the smallest, (2, 4) the 2nd, 3rd and 4th smallest, (1, size) every value (copies
    // count); throws out_of_range unless 1 <= kFrom <= kTo <= size
    LEETCODE_NO_SANITIZE T lcmOfKthSmallestRange(long long kFrom, long long kTo) {
        if (kFrom < 1 || kFrom > kTo
            || kTo > n) throw out_of_range("lcmOfKthSmallestRange: needs 1 <= kFrom <= kTo <= size");
        T a = kthAt(kFrom);
        return lcmIn(a, kthAt(kTo));
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the k largest values; k is a COUNT, not an index: k = 0 takes no
    // values (returns 1),
    // k = 1 just the largest, k = size every value (copies count: in {2, 5, 5}, k = 2 takes 5 and 5);
    // throws out_of_range unless 0 <= k <= size
    LEETCODE_NO_SANITIZE T lcmOfLargestK(long long k) {
        if (k < 0 || k > n) throw out_of_range("lcmOfLargestK: needs 0 <= k <= size");
        return k ? lcmGe(kthAt(n - k + 1)) : T(1);
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the values < x; 1 if there are none
    LEETCODE_NO_SANITIZE T lcmOfLtX(T x) {
        if (x == numeric_limits<T>::min()) return T(1);
        return lcmLe(x - 1);
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the values <= x; 1 if there are none
    LEETCODE_NO_SANITIZE T lcmOfLteX(T x) {
        return lcmLe(x);
    }

    // O(logU * logU) -- LCM (-1 once it passes cap) of the k smallest values; k is a COUNT, not an index: k = 0 takes
    // no values (returns 1),
    // k = 1 just the smallest, k = size every value (copies count: in {2, 2, 5}, k = 2 takes 2 and 2);
    // throws out_of_range unless 0 <= k <= size
    LEETCODE_NO_SANITIZE T lcmOfSmallestK(long long k) {
        if (k < 0 || k > n) throw out_of_range("lcmOfSmallestK: needs 0 <= k <= size");
        return k ? lcmLe(kthAt(k)) : T(1);
    }

    // O(1 amortized) -- remove everything (fine on an empty set): afterwards it is as if newly built (same constructor
    // arguments), so reuse it instead of building a new one
    LEETCODE_NO_SANITIZE void clear() {
        clearData();
        resetCached();
    }

    // O(logU) -- how many copies of x (0 if x isn't there, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long count(T x) {
        return countOf(x);
    }

    // O(1) -- how many distinct values (0 if empty)
    LEETCODE_NO_SANITIZE long long countDistinct() {
        return d;
    }

    // O(logU) -- how many values > x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long countGtX(T x) {
        return n - le(x);
    }

    // O(logU) -- how many values >= x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long countGteX(T x) {
        return n - lt(x);
    }

    // O(logU) -- how many values v with lo <= v <= hi (0 if lo > hi)
    LEETCODE_NO_SANITIZE long long countInValRange(T lo, T hi) {
        return lo <= hi ? le(hi) - lt(lo) : 0;
    }

    // O(logU) -- how many values < x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long countLtX(T x) {
        return lt(x);
    }

    // O(logU) -- how many values <= x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long countLteX(T x) {
        return le(x);
    }

    // O(logU) -- 0-indexed position of the first copy of x in sorted order (= how many values < x); -1 if x is not in
    // the set
    LEETCODE_NO_SANITIZE long long firstIndex(T x) {
        return countOf(x) ? lt(x) : -1;
    }

    // O(logU) -- the value at sorted position i, 0-indexed: kth(0) is the smallest, kth(1) the 2nd smallest,
    // kth(size - 1) the largest (copies count: in {2, 2, 5}, kth(1) is 2); throws out_of_range unless 0 <= i < size
    LEETCODE_NO_SANITIZE T kth(long long i) {
        if (i < 0 || i >= n) throw out_of_range("kth: needs 0 <= i < size");
        return kthAt(i + 1);
    }

    // O(logU) -- largest value < x; if there is none, ms.NONE (automatically the lowest value of T)
    LEETCODE_NO_SANITIZE T largestLtX(T x) {
        long long c = lt(x);
        if (!c) return NONE;
        return kthAt(c);
    }

    // O(logU) -- largest value <= x; if there is none, ms.NONE (automatically the lowest value of T)
    LEETCODE_NO_SANITIZE T largestLteX(T x) {
        long long c = le(x);
        if (!c) return NONE;
        return kthAt(c);
    }

    // O(logU) -- 0-indexed position of the last copy of x in sorted order (= how many values <= x, minus 1); -1 if x is
    // not in the set
    LEETCODE_NO_SANITIZE long long lastIndex(T x) {
        return countOf(x) ? le(x) - 1 : -1;
    }

    // O(1) -- largest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T max() {
        if (!n) throw out_of_range("max: the set is empty");
        return mx;
    }

    // O(logU) -- upper median: the (floor(size/2) + 1)-th smallest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T medianHigh() {
        if (!n) throw out_of_range("medianHigh: the set is empty");
        return kthAt(n / 2 + 1);
    }

    // O(logU) -- lower median: the ceil(size/2)-th smallest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T medianLow() {
        if (!n) throw out_of_range("medianLow: the set is empty");
        return kthAt((n + 1) / 2);
    }

    // O(1) -- smallest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T min() {
        if (!n) throw out_of_range("min: the set is empty");
        return mn;
    }

    // O(1) -- gcd of all values; 0 if empty
    LEETCODE_NO_SANITIZE T gcdOfAll() {
        return pool[root].gcdv;
    }

    // O(logU * logU) -- gcd of the values > x; 0 if there are none
    LEETCODE_NO_SANITIZE T gcdOfGtX(T x) {
        if (x == numeric_limits<T>::max()) return T(0);
        return gcdGe(x + 1);
    }

    // O(logU * logU) -- gcd of the values >= x; 0 if there are none
    LEETCODE_NO_SANITIZE T gcdOfGteX(T x) {
        return gcdGe(x);
    }

    // O(logU * logU) -- gcd of the values v with lo <= v <= hi; 0 if there are none
    LEETCODE_NO_SANITIZE T gcdOfInValRange(T lo, T hi) {
        return lo <= hi ? gcdIn(lo, hi) : T(0);
    }

    // O(logU * logU) -- gcd of the kFrom-th through kTo-th largest values; RANKS, 1-indexed and inclusive: (1, 1) is
    // just the largest, (5, 8) the 5th, 6th, 7th and 8th largest, (1, size) every value (copies count); throws
    // out_of_range unless 1 <= kFrom <= kTo <= size
    LEETCODE_NO_SANITIZE T gcdOfKthLargestRange(long long kFrom, long long kTo) {
        if (kFrom < 1 || kFrom > kTo
            || kTo > n) throw out_of_range("gcdOfKthLargestRange: needs 1 <= kFrom <= kTo <= size");
        T a = kthAt(n - kTo + 1);
        return gcdIn(a, kthAt(n - kFrom + 1));
    }

    // O(logU * logU) -- gcd of the kFrom-th through kTo-th smallest values; RANKS, 1-indexed and inclusive: (1, 1) is
    // just the smallest, (2, 4) the 2nd, 3rd and 4th smallest, (1, size) every value (copies count); throws
    // out_of_range unless 1 <= kFrom <= kTo <= size
    LEETCODE_NO_SANITIZE T gcdOfKthSmallestRange(long long kFrom, long long kTo) {
        if (kFrom < 1 || kFrom > kTo
            || kTo > n) throw out_of_range("gcdOfKthSmallestRange: needs 1 <= kFrom <= kTo <= size");
        T a = kthAt(kFrom);
        return gcdIn(a, kthAt(kTo));
    }

    // O(logU * logU) -- gcd of the k largest values; k is a COUNT, not an index: k = 0 takes no values (returns 0), k =
    // 1 just the largest, k = size every value (copies count: in {2, 5, 5}, k = 2 takes 5 and 5); throws out_of_range
    // unless 0 <= k <= size
    LEETCODE_NO_SANITIZE T gcdOfLargestK(long long k) {
        if (k < 0 || k > n) throw out_of_range("gcdOfLargestK: needs 0 <= k <= size");
        return k ? gcdGe(kthAt(n - k + 1)) : T(0);
    }

    // O(logU * logU) -- gcd of the values < x; 0 if there are none
    LEETCODE_NO_SANITIZE T gcdOfLtX(T x) {
        if (x == numeric_limits<T>::min()) return T(0);
        return gcdLe(x - 1);
    }

    // O(logU * logU) -- gcd of the values <= x; 0 if there are none
    LEETCODE_NO_SANITIZE T gcdOfLteX(T x) {
        return gcdLe(x);
    }

    // O(logU * logU) -- gcd of the k smallest values; k is a COUNT, not an index: k = 0 takes no values (returns 0), k
    // = 1 just the smallest, k = size every value (copies count: in {2, 2, 5}, k = 2 takes 2 and 2); throws
    // out_of_range unless 0 <= k <= size
    LEETCODE_NO_SANITIZE T gcdOfSmallestK(long long k) {
        if (k < 0 || k > n) throw out_of_range("gcdOfSmallestK: needs 0 <= k <= size");
        return k ? gcdLe(kthAt(k)) : T(0);
    }

    // O(logU * logU) -- remove and return the value at sorted position i, 0-indexed: pop(0) removes the smallest (=
    // popMin()),
    // pop(size - 1) the largest (copies count); throws out_of_range unless 0 <= i < size
    LEETCODE_NO_SANITIZE T pop(long long i) {
        if (i < 0 || i >= n) throw out_of_range("pop: needs 0 <= i < size");
        T v = kthAt(i + 1);
        addRaw(v, -1);
        return v;
    }

    // O(logU * logU) -- remove and return the largest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T popMax() {
        if (!n) throw out_of_range("popMax: the set is empty");
        T v = mx;
        addRaw(v, -1);
        return v;
    }

    // O(logU * logU) -- remove and return the smallest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T popMin() {
        if (!n) throw out_of_range("popMin: the set is empty");
        T v = mn;
        addRaw(v, -1);
        return v;
    }

    // O(logU * logU) -- remove one copy of x if present; returns how many were removed (0 or 1: 0 if x isn't there,
    // e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long remove(T x) {
        if (!count(x)) return 0;
        addRaw(x, -1);
        return 1;
    }

    // O(logU * logU) -- remove every copy of val; returns how many were removed (0 if val isn't there, e.g. on an empty
    // set)
    LEETCODE_NO_SANITIZE long long removeAll(T val) {
        long long k = count(val);
        if (k) addRaw(val, -k);
        return k;
    }

    // O(logU * logU) -- remove min(cnt, count(val)) copies of val; returns how many were removed (0 if val isn't there,
    // e.g.
    // on an empty set)
    LEETCODE_NO_SANITIZE long long removeCount(T val, long long cnt) {
        long long k = std::min(cnt, count(val));
        if (k <= 0) return 0;
        addRaw(val, -k);
        return k;
    }

    // O(logU * logU amortized) -- remove every value v with lo <= v <= hi; returns how many copies were removed (0 if
    // lo > hi)
    LEETCODE_NO_SANITIZE long long removeInValRange(T lo, T hi) {
        if (hi < lo) return 0;
        long long removed = 0;
        while (n) {  // the smallest value >= lo, while it is <= hi: drop all its copies
            long long c = lt(lo);
            if (c == n) break;
            T v = kthAt(c + 1);
            if (hi < v) break;
            long long k = countOf(v);
            addRaw(v, -k), removed += k;
        }
        return removed;
    }

    // O(logU amortized) -- remove the k largest values; k is a COUNT and copies count (a value with 5 copies is 5 of
    // the k): k <= 0 removes nothing, k >= size removes everything; returns how many copies were removed, min(k, size)
    LEETCODE_NO_SANITIZE long long removeLargestK(long long k) {
        long long removed = 0;
        while (n && removed < k) {  // the largest value: drop its copies, or only as many as are still to go
            T v = mx;
            long long c = std::min(countOf(v), k - removed);
            addRaw(v, -c), removed += c;
        }
        return removed;
    }

    // O(logU amortized) -- remove the k smallest values; k is a COUNT and copies count (a value with 5 copies is 5 of
    // the k): k <= 0 removes nothing, k >= size removes everything; returns how many copies were removed, min(k, size)
    LEETCODE_NO_SANITIZE long long removeSmallestK(long long k) {
        long long removed = 0;
        while (n && removed < k) {  // the smallest value: drop its copies, or only as many as are still to go
            T v = mn;
            long long c = std::min(countOf(v), k - removed);
            addRaw(v, -c), removed += c;
        }
        return removed;
    }

    // O(1) -- how many values (copies count; 0 if empty)
    LEETCODE_NO_SANITIZE long long size() {
        return n;
    }

    // O(N logU) -- for cerr << ms: every value in sorted order, copies repeated: [2, 2, 5]
    friend ostream& operator<<(ostream& os, ValueTreeMultiset& ms) {
        os << "[";
        for (long long i = 0; i < ms.size(); i++) os << (i ? ", " : "") << ms.kth(i);
        return os << "]";
    }

    // O(distinctValues logU) -- prints value: frequency to cerr
    LEETCODE_NO_SANITIZE void printCollapseDupes() {
        cerr << "{";
        for (long long i = 0; i < size();) {
            T v = kth(i);
            long long c = count(v);
            cerr << (i ? ", " : "") << v << ": " << c;
            i += c;
        }
        cerr << "}\n";
    }

    // O(logU) -- smallest value > x; if there is none, ms.NONE (automatically the lowest value of T)
    LEETCODE_NO_SANITIZE T smallestGtX(T x) {
        long long c = le(x);
        if (c == n) return NONE;
        return kthAt(c + 1);
    }

    // O(logU) -- smallest value >= x; if there is none, ms.NONE (automatically the lowest value of T)
    LEETCODE_NO_SANITIZE T smallestGteX(T x) {
        long long c = lt(x);
        if (c == n) return NONE;
        return kthAt(c + 1);
    }

    // O(logU) -- sum of |v - medianLow()| over all values (min total moves to make all equal); 0 if empty
    LEETCODE_NO_SANITIZE S sumAbsDiffToMedian() {
        if (!n) return 0;
        Info m = kthInfo((n + 1) / 2);
        return S(m.v) * m.before - m.sb + (total - m.sb - S(m.v) * m.c) - S(m.v) * (n - m.before - m.c);
    }

    // O(logU) -- sum of |v - x| over all values (0 if empty)
    LEETCODE_NO_SANITIZE S sumAbsDiffToX(T x) {
        long long c = lt(x);
        S s = slt(x);
        return S(x) * c - s + (total - s) - S(x) * (n - c);
    }

    // O(1) -- sum of all values (0 if empty)
    LEETCODE_NO_SANITIZE S sumAll() {
        return total;
    }

    // O(logU) -- sum of the values > x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE S sumGtX(T x) {
        return total - sle(x);
    }

    // O(logU) -- sum of the values >= x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE S sumGteX(T x) {
        return total - slt(x);
    }

    // O(logU) -- sum of the values v with lo <= v <= hi (0 if lo > hi)
    LEETCODE_NO_SANITIZE S sumInValRange(T lo, T hi) {
        return lo <= hi ? sle(hi) - slt(lo) : S(0);
    }

    // O(logU) -- sum of the kFrom-th through kTo-th largest values; RANKS, 1-indexed and inclusive: (1, 1) is just the
    // largest, (5, 8) the 5th, 6th, 7th and 8th largest, (1, size) every value (copies count); throws out_of_range
    // unless 1 <= kFrom <= kTo <= size
    LEETCODE_NO_SANITIZE S sumKthLargestRange(long long kFrom, long long kTo) {
        if (kFrom < 1 || kFrom > kTo
            || kTo > n) throw out_of_range("sumKthLargestRange: needs 1 <= kFrom <= kTo <= size");
        return sumFirst(n - kFrom + 1) - sumFirst(n - kTo);
    }

    // O(logU) -- sum of the kFrom-th through kTo-th smallest values; RANKS, 1-indexed and inclusive: (1, 1) is just the
    // smallest, (2, 4) the 2nd, 3rd and 4th smallest, (1, size) every value (copies count); throws out_of_range unless
    // 1 <= kFrom <= kTo <= size
    LEETCODE_NO_SANITIZE S sumKthSmallestRange(long long kFrom, long long kTo) {
        if (kFrom < 1 || kFrom > kTo
            || kTo > n) throw out_of_range("sumKthSmallestRange: needs 1 <= kFrom <= kTo <= size");
        return sumFirst(kTo) - sumFirst(kFrom - 1);
    }

    // O(logU) -- sum of the k largest values; k is a COUNT, not an index: k = 0 takes no values (returns 0), k = 1 just
    // the largest, k = size every value (copies count: in {2, 5, 5}, k = 2 takes 5 and 5); throws out_of_range unless 0
    // <= k <= size
    LEETCODE_NO_SANITIZE S sumLargestK(long long k) {
        if (k < 0 || k > n) throw out_of_range("sumLargestK: needs 0 <= k <= size");
        return total - sumFirst(n - k);
    }

    // O(logU) -- sum of the values < x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE S sumLtX(T x) {
        return slt(x);
    }

    // O(logU) -- sum of the values <= x (0 if there are none, e.g. on an empty set)
    LEETCODE_NO_SANITIZE S sumLteX(T x) {
        return sle(x);
    }

    // O(logU) -- sum of the k smallest values; k is a COUNT, not an index: k = 0 takes no values (returns 0), k = 1
    // just the smallest, k = size every value (copies count: in {2, 2, 5}, k = 2 takes 2 and 2); throws out_of_range
    // unless 0 <= k <= size
    LEETCODE_NO_SANITIZE S sumSmallestK(long long k) {
        if (k < 0 || k > n) throw out_of_range("sumSmallestK: needs 0 <= k <= size");
        return sumFirst(k);
    }
};
