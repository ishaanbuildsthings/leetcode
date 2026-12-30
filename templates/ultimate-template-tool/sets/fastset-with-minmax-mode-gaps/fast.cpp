// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/sets/fastset-with-minmax-mode-gaps/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: add addCount clear count countDistinct largestLtX largestLteX max maxGap min minAdjacentDiff mode popMax popMin remove removeAll removeCount removeInValRange removeLargestK removeSmallestK size smallestGtX smallestGteX
// @data-structure-type: fastset
// @values: online-range
// @keys: numbers
// @tracks: minmax mode gaps
// @complexities:
//   add: log64(U) amortized
//   addCount: log64(U) amortized
//   clear: 1 amortized
//   count: 1
//   countDistinct: 1
//   largestLtX: log64(U)
//   largestLteX: log64(U)
//   max: 1
//   maxGap: 1 amortized
//   min: 1
//   minAdjacentDiff: 1 amortized
//   mode: 1
//   popMax: log64(U) amortized
//   popMin: log64(U) amortized
//   remove: log64(U) amortized
//   removeAll: log64(U) amortized
//   removeCount: log64(U) amortized
//   removeInValRange: log64(U) amortized
//   removeLargestK: log64(U) amortized
//   removeSmallestK: log64(U) amortized
//   size: 1
//   smallestGtX: log64(U)
//   smallestGteX: log64(U)
//   build: U
// @memory:
//   layout: none
//   node: cnt[1*U]
//   tags: none
//   other: none
//   note: U = hi - lo + 1: a count per value, plus the trie's U / 64 + U / 4096 + ... 64-bit words (about U / 63)

// Ordered multiset of integers in [lo, hi] (FastSet): a 64-ary bit trie over the U = hi - lo + 1 slots, a bit meaning
// "this value (or something under this word) is present", plus a count per value. add / remove / smallest >= x /
// largest <= x touch one word per level: log_64(U) levels, about 4 for U = 10^7. It keeps no ranks, so no k-th and
// no "how many below x". T: int, long long, ...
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
#ifdef __GLIBCXX__
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::reference operator[](size_t i) { return this->_M_impl._M_start[i]; }
    LEETCODE_NO_SANITIZE_INLINE typename vector<U>::const_reference operator[](size_t i) const {
        return this->_M_impl._M_start[i];
    }
    LEETCODE_NO_SANITIZE_INLINE size_t size() const { return size_t(this->_M_impl._M_finish - this->_M_impl._M_start); }
#endif
};

template <typename T>
struct FastSetMultiset {
    long long lo, hi;
    // what largestLtX, smallestGtX, ... return when nothing qualifies: compare with ms.NONE (outside [lo, hi], so never
    // a real value)
    T NONE = T(lo >= 0 ? -1 : lo > numeric_limits<T>::min() ? lo - 1 : hi + 1);
    int u;
    // seg[h][w] = 64 bits, one per word of level h - 1 (level 0: one per value)
    HotVector<HotVector<unsigned long long>> seg;
    HotVector<long long> cnt;                   // copies of lo + i
    long long n = 0, d = 0;
    struct Info { T v; long long before, c; };  // a value, copies before it, its copies
    T mn{}, mx{};  // kept current by addRaw while n > 0
    map<long long, set<T>> bk;  // mode: count -> the values with that many copies
    multiset<long long> gaps;  // differences between neighbouring distinct values
    long long dups = 0;  // values with 2+ copies

    // O(U) -- lo, hi: every value added lies in [lo, hi] (any integers, negative is fine); U = hi - lo + 1
    FastSetMultiset(long long lo, long long hi) : lo(lo), hi(hi), u(int(hi - lo + 1)), cnt(u) {
        for (int width = std::max(u, 1);;) {  // (std::: the struct's own max() hides it)
            int words = (width + 63) >> 6;
            seg.emplace_back(words, 0);
            if (words == 1) break;
            width = words;
        }
    }

    LEETCODE_NO_SANITIZE long long insert(T x, long long c) {  // returns x's new count
        int i = int((long long)x - lo);  // x must lie in [lo, hi]
        long long old = cnt[i];
        cnt[i] += c;
        if (!old) {  // first copy: set its bit on every level
            d++;
            for (auto& level : seg) level[i >> 6] |= 1ULL << (i & 63), i >>= 6;
        } else if (!cnt[i]) {  // last copy: clear bits upward while the word empties
            d--;
            for (auto& level : seg) {
                int j = i >> 6;
                if (level[j] &= ~(1ULL << (i & 63))) break;
                i = j;
            }
        }
        return cnt[(long long)x - lo];
    }

    LEETCODE_NO_SANITIZE long long countOf(T x) const {
        return (long long)x >= lo && (long long)x <= hi ? cnt[(long long)x - lo] : 0;
    }

    LEETCODE_NO_SANITIZE long long next(long long i) const {  // smallest present slot >= i, or -1
        if (i < 0) i = 0;
        if (i >= u) return -1;
        for (int h = 0; h < (int)seg.size(); h++) {
            long long idx = i >> 6;
            if (idx >= (long long)seg[h].size()) break;
            unsigned long long v = seg[h][idx] >> (i & 63);
            if (v) {
                i += __builtin_ctzll(v);
                for (int g = h - 1; g >= 0; g--) i = (i << 6) + __builtin_ctzll(seg[g][i]);
                return i;
            }
            i = idx + 1;
        }
        return -1;
    }

    LEETCODE_NO_SANITIZE long long prev(long long i) const {  // largest present slot <= i, or -1
        if (i >= u) i = u - 1;
        if (i < 0) return -1;
        for (int h = 0; h < (int)seg.size(); h++) {
            long long idx = i >> 6;
            unsigned long long v = seg[h][idx] & (~0ULL >> (63 - (i & 63)));
            if (v) {
                i = (idx << 6) + 63 - __builtin_clzll(v);
                for (int g = h - 1; g >= 0; g--) i = (i << 6) + 63 - __builtin_clzll(seg[g][i]);
                return i;
            }
            if (!idx) return -1;
            i = idx - 1;
        }
        return -1;
    }

    // only the min (k = 1) or the max (k = n): no ranks
    LEETCODE_NO_SANITIZE T kthAt(long long k) const { return T(lo + (k == 1 ? next(0) : prev(u - 1))); }

    // never called: this structure has no median ops
    LEETCODE_NO_SANITIZE Info kthInfo(long long k) const { return {kthAt(k), 0, 0}; }

    LEETCODE_NO_SANITIZE void addRaw(T x, long long c) {  // c copies of x (c < 0 removes); keeps min / max current
        n += c;
        long long f = insert(x, c);  // x's new count
        long long g = f - c;  // x's old count
        {  // mode: x moves from the bucket of its old count to its new one
            if (g) {
                auto it = bk.find(g);
                it->second.erase(x);
                if (it->second.empty()) bk.erase(it);
            }
            if (f) bk[f].insert(x);
        }
        {  // gaps
            // values with 2+ copies (then the smallest difference is 0)
            if ((g >= 2) != (f >= 2)) dups += f >= 2 ? 1 : -1;
            if (!g || !f) {  // x appeared or disappeared: the gap between its neighbours splits or comes back
                T below = largestLtX(x), above = smallestGtX(x);  // (NONE is outside [lo, hi] here)
                optional<T> p, q;
                if (below != NONE) p = below;
                if (above != NONE) q = above;
                auto drop = [&](long long v) { gaps.erase(gaps.find(v)); };
                if (f) {
                    if (p && q) drop((long long)*q - (long long)*p);
                    if (p) gaps.insert((long long)x - (long long)*p);
                    if (q) gaps.insert((long long)*q - (long long)x);
                } else {
                    if (p) drop((long long)x - (long long)*p);
                    if (q) drop((long long)*q - (long long)x);
                    if (p && q) gaps.insert((long long)*q - (long long)*p);
                }
            }
        }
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

    LEETCODE_NO_SANITIZE void resetCached() {  // nothing counted: as newly built
        bk.clear();
        gaps.clear(), dups = 0;
        n = d = 0;
    }

    LEETCODE_NO_SANITIZE void clearData() {
        // zero only the trie words in use (walking down from the top through set bits)
        HotVector<pair<int, int>> st{{(int)seg.size() - 1, 0}};
        while (!st.empty()) {
            auto [h, w] = st.back();
            st.pop_back();
            unsigned long long bits = seg[h][w];
            if (!bits) continue;
            seg[h][w] = 0;
            int base = w << 6;
            for (; bits; bits &= bits - 1) {
                int b = __builtin_ctzll(bits);
                if (h) st.push_back({h - 1, base + b});
                else cnt[base + b] = 0;
            }
        }
    }

    // O(log64(U) amortized) -- add one copy of x
    LEETCODE_NO_SANITIZE void add(T x) {
        addRaw(x, 1);
    }

    // O(log64(U) amortized) -- add cnt copies of val (nothing if cnt <= 0)
    LEETCODE_NO_SANITIZE void addCount(T val, long long cnt) {
        if (cnt > 0) addRaw(val, cnt);
    }

    // O(1 amortized) -- remove everything (fine on an empty set): afterwards it is as if newly built (same constructor
    // arguments), so reuse it instead of building a new one
    LEETCODE_NO_SANITIZE void clear() {
        clearData();
        resetCached();
    }

    // O(1) -- how many copies of x (0 if x isn't there, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long count(T x) {
        return countOf(x);
    }

    // O(1) -- how many distinct values (0 if empty)
    LEETCODE_NO_SANITIZE long long countDistinct() {
        return d;
    }

    // O(log64(U)) -- largest value < x; if there is none, ms.NONE (automatically a value just outside [lo, hi])
    LEETCODE_NO_SANITIZE T largestLtX(T x) {
        long long i = prev((long long)x - lo - 1);
        if (i < 0) return NONE;
        return T(lo + i);
    }

    // O(log64(U)) -- largest value <= x; if there is none, ms.NONE (automatically a value just outside [lo, hi])
    LEETCODE_NO_SANITIZE T largestLteX(T x) {
        long long i = prev((long long)x - lo);
        if (i < 0) return NONE;
        return T(lo + i);
    }

    // O(1) -- largest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T max() {
        if (!n) throw out_of_range("max: the set is empty");
        return mx;
    }

    // O(1 amortized) -- largest difference between two neighbouring distinct values; -1 if fewer than 2 distinct values
    LEETCODE_NO_SANITIZE long long maxGap() {
        if (d < 2) return -1;
        return *gaps.rbegin();
    }

    // O(1) -- smallest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T min() {
        if (!n) throw out_of_range("min: the set is empty");
        return mn;
    }

    // O(1 amortized) -- smallest difference between two values in the set (0 if some value has 2+ copies); -1 if fewer
    // than 2 values
    LEETCODE_NO_SANITIZE long long minAdjacentDiff() {
        if (n < 2) return -1;
        if (dups) return 0LL;
        return *gaps.begin();
    }

    // O(1) -- (a most frequent value, its count); throws out_of_range if empty. C++ returns the smallest of the most
    // frequent values
    LEETCODE_NO_SANITIZE pair<T, long long> mode() {
        if (!n) throw out_of_range("mode: the set is empty");
        auto& [f, vs] = *bk.rbegin();
        return pair<T, long long>{*vs.begin(), f};
    }

    // O(log64(U) amortized) -- remove and return the largest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T popMax() {
        if (!n) throw out_of_range("popMax: the set is empty");
        T v = mx;
        addRaw(v, -1);
        return v;
    }

    // O(log64(U) amortized) -- remove and return the smallest value; throws out_of_range if empty
    LEETCODE_NO_SANITIZE T popMin() {
        if (!n) throw out_of_range("popMin: the set is empty");
        T v = mn;
        addRaw(v, -1);
        return v;
    }

    // O(log64(U) amortized) -- remove one copy of x if present; returns how many were removed (0 or 1: 0 if x isn't
    // there, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long remove(T x) {
        if (!count(x)) return 0;
        addRaw(x, -1);
        return 1;
    }

    // O(log64(U) amortized) -- remove every copy of val; returns how many were removed (0 if val isn't there, e.g. on
    // an empty set)
    LEETCODE_NO_SANITIZE long long removeAll(T val) {
        long long k = count(val);
        if (k) addRaw(val, -k);
        return k;
    }

    // O(log64(U) amortized) -- remove min(cnt, count(val)) copies of val; returns how many were removed (0 if val isn't
    // there, e.g. on an empty set)
    LEETCODE_NO_SANITIZE long long removeCount(T val, long long cnt) {
        long long k = std::min(cnt, count(val));
        if (k <= 0) return 0;
        addRaw(val, -k);
        return k;
    }

    // O(log64(U) amortized) -- remove every value v with lo <= v <= hi; returns how many copies were removed
    // (0 if lo > hi)
    LEETCODE_NO_SANITIZE long long removeInValRange(T lo, T hi) {
        if (hi < lo) return 0;
        long long removed = 0;
        for (long long i = next((long long)lo - this->lo); i >= 0 && this->lo + i <= (long long)hi; i = next(i + 1)) {
            // each present value in [lo, hi]
            long long k = cnt[i];
            addRaw(T(this->lo + i), -k), removed += k;
        }
        return removed;
    }

    // O(log64(U) amortized) -- remove the k largest values; k is a COUNT and copies count (a value with 5 copies is 5
    // of the k): k <= 0 removes nothing, k >= size removes everything; returns how many copies were removed,
    // min(k, size)
    LEETCODE_NO_SANITIZE long long removeLargestK(long long k) {
        long long removed = 0;
        while (n && removed < k) {  // the largest value: drop its copies, or only as many as are still to go
            T v = mx;
            long long c = std::min(countOf(v), k - removed);
            addRaw(v, -c), removed += c;
        }
        return removed;
    }

    // O(log64(U) amortized) -- remove the k smallest values; k is a COUNT and copies count (a value with 5 copies is 5
    // of the k): k <= 0 removes nothing, k >= size removes everything; returns how many copies were removed,
    // min(k, size)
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

    // O(N log64(U)) -- for cerr << ms: every value in sorted order, copies repeated: [2, 2, 5]
    friend ostream& operator<<(ostream& os, FastSetMultiset& ms) {
        os << "[";
        long long seen = 0;
        for (T v = ms.smallestGteX(T(ms.lo)); seen < ms.size(); v = ms.smallestGtX(v))
            for (long long c = ms.count(v); c--; seen++) os << (seen ? ", " : "") << v;
        return os << "]";
    }

    // O(distinctValues log64(U)) -- prints value: frequency to cerr
    LEETCODE_NO_SANITIZE void printCollapseDupes() {
        cerr << "{";
        long long seen = 0;
        for (T v = smallestGteX(T(lo)); seen < size(); v = smallestGtX(v)) {
            long long c = count(v);
            cerr << (seen ? ", " : "") << v << ": " << c;
            seen += c;
        }
        cerr << "}\n";
    }

    // O(log64(U)) -- smallest value > x; if there is none, ms.NONE (automatically a value just outside [lo, hi])
    LEETCODE_NO_SANITIZE T smallestGtX(T x) {
        long long i = next((long long)x - lo + 1);
        if (i < 0) return NONE;
        return T(lo + i);
    }

    // O(log64(U)) -- smallest value >= x; if there is none, ms.NONE (automatically a value just outside [lo, hi])
    LEETCODE_NO_SANITIZE T smallestGteX(T x) {
        long long i = next((long long)x - lo);
        if (i < 0) return NONE;
        return T(lo + i);
    }
};
