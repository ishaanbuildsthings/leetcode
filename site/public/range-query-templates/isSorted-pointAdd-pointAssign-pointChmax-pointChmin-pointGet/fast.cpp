// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/isSorted-pointAdd-pointAssign-pointChmax-pointChmin-pointGet/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: getAll isSorted pointAdd pointAssign pointChmax pointChmin pointGet
// @data-structure-type: fastset
// @letters: same
// @complexities:
//   getAll: N
//   isSorted: log64(N)
//   pointAdd: log64(N)
//   pointAssign: log64(N)
//   pointChmax: log64(N)
//   pointChmin: log64(N)
//   pointGet: 1
//   build: N
// @memory:
//   layout: none
//   node: none
//   tags: none
//   other: a[1*N]
//   note: the set of drops is N / 64 + N / 4096 + ... 64-bit words (about N / 63)

// "Is a[l..r] sorted?" (non-decreasing: equal neighbors are fine) with point updates.
// A drop is an index i with a[i] > a[i + 1]. a[l..r] is sorted exactly when the first drop at or after l is at r or
// later.
// The drops are a bitset, with a bitset of its nonzero words above it, and so on: 64 children per node, so 3 levels
// cover 262144 indices, and finding the next drop is one count-trailing-zeros per level. An update only touches the
// drops at i - 1 and i. T: any type with <.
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
struct RangeIsSortedPointUpdates {
    int n;
    HotVector<T> a;
    HotVector<vector<unsigned long long>> levels;  // levels[0]: bit i is set iff i is a drop

    // O(N)
    explicit RangeIsSortedPointUpdates(const vector<T>& arr) : n((int)arr.size()), a(arr) {
        for (int size = n; ; size = (size + 63) / 64) {
            levels.emplace_back((size + 63) / 64);
            if (size <= 64) break;
        }
        for (int i = 0; i + 1 < n; i++) {
            if (a[i + 1] < a[i]) setDrop(i, true);
        }
    }

    // O(log64 N) -- is a[l..r] non-decreasing; needs 0 <= l <= r < n, else throws out_of_range
    LEETCODE_NO_SANITIZE bool isSorted(int l, int r) const {
        if (l < 0 || l > r || r >= n) throw out_of_range("isSorted: needs 0 <= l <= r < n");
        return nextDrop(l) >= r;
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return a[i];
    }

    // O(N) -- the whole array (a copy)
    LEETCODE_NO_SANITIZE vector<T> getAll() const { return a; }

    // O(log64 N) -- a[i] = val; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointAssign(int i, const T& val) {
        if (i < 0 || i >= n) throw out_of_range("pointAssign: needs 0 <= i < n");
        a[i] = val;
        if (i > 0) setDrop(i - 1, a[i] < a[i - 1]);
        if (i + 1 < n) setDrop(i, a[i + 1] < a[i]);
    }

    // O(log64 N) -- a[i] += delta; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointAdd(int i, const T& delta) {
        if (i < 0 || i >= n) throw out_of_range("pointAdd: needs 0 <= i < n");
        pointAssign(i, T(a[i] + delta));
    }

    // O(log64 N) -- a[i] = max(a[i], val); needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmax(int i, const T& val) {
        if (i < 0 || i >= n) throw out_of_range("pointChmax: needs 0 <= i < n");
        if (a[i] < val) pointAssign(i, val);
    }

    // O(log64 N) -- a[i] = min(a[i], val); needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmin(int i, const T& val) {
        if (i < 0 || i >= n) throw out_of_range("pointChmin: needs 0 <= i < n");
        if (val < a[i]) pointAssign(i, val);
    }

private:
    LEETCODE_NO_SANITIZE void setDrop(int i, bool isDrop) {
        for (auto& level : levels) {
            unsigned long long& word = level[i >> 6];
            unsigned long long before = word, bit = 1ULL << (i & 63);
            word = isDrop ? word | bit : word & ~bit;
            if ((before != 0) == (word != 0)) return;  // the level above already says the right thing
            i >>= 6;
        }
    }

    LEETCODE_NO_SANITIZE int nextDrop(int i) const {  // the first drop at an index >= i, or n if there is none
        for (int h = 0; h < (int)levels.size() && (i >> 6) < (int)levels[h].size(); h++) {
            unsigned long long rest = levels[h][i >> 6] >> (i & 63);
            if (rest) {
                i += __builtin_ctzll(rest);
                while (h--) i = i * 64 + __builtin_ctzll(levels[h][i]);  // down to the first one under it
                return i;
            }
            i = (i >> 6) + 1;
        }
        return n;
    }
};
