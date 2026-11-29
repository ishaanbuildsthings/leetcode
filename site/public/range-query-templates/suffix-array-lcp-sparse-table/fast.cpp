// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/suffix-array-lcp-sparse-table/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: getAll isLexicographicallyGreater longestCommonPrefix pointGet rangesEqual size
// @data-structure-type: suffix-array
// @letters: same
// @complexities:
//   getAll: N
//   isLexicographicallyGreater: 1
//   longestCommonPrefix: 1
//   pointGet: 1
//   rangesEqual: 1
//   size: 1
//   build: N*log(N)
// @memory:
//   layout: none
//   node: sa[1*N] rank[1*N] lcp[1*N] table[1*N*log(N)]
//   tags: none
//   other: arr[1*N]
//   note: the suffix array by prefix doubling (each round a counting sort, O(N), at most log N rounds), Kasai's LCP array between neighbouring suffixes, and a sparse table of LCP minimums, so the common prefix of any two suffixes is one range min; nothing is hashed, so every answer is exact

// Suffix array of a static array or string, for comparing any two ranges: are they equal, how long is their common
// prefix, which is lexicographically bigger, each O(1) and exact (no hashing, so no collisions to worry about). Built
// once in O(N log N); no updates. Values are numbers (any size, negatives included) or single characters: they are
// only compared with each other. All indices 0-based, ranges inclusive.
// Also there to read: sa[k] = the start of the k-th smallest suffix, rank[i] = where the suffix starting at i sits in
// sa, lcp[k] = the common prefix length of the suffixes at sa[k-1] and sa[k] (lcp[0] = 0).
//
// Usage:
//     string s = "banana";
//     SuffixArray<char> sa(vector<char>(s.begin(), s.end()));         // characters: T = char
//     SuffixArray<long long> nums(vector<long long>{3, 1, 4, 1, 5});  // or numbers: T = long long (or int)
//     sa.isLexicographicallyGreater(0, 2, 1, 3);                      // 1: "ban" > "ana" (-1 if smaller, 0 if equal)
//     sa.isLexicographicallyGreater(1, 2, 1, 3);                      // -1: "an" is a proper prefix of "ana", so
//     smaller
//     sa.longestCommonPrefix(1, 3);                                   // 3: "anana" and "ana" share "ana"
//     sa.rangesEqual(1, 3, 3, 5);                                     // true: "ana" == "ana"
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
struct SuffixArray {
    HotVector<T> seq;
    int n;
    HotVector<int> sa, rank, lcp;
    HotVector<vector<int>> table;  // table[p][t] = min of lcp[t .. t + 2^p - 1]

    // O(N log N) -- arr: the array (a vector of ints, long longs or chars; any values, negatives included;
    // non-empty)
    explicit SuffixArray(const vector<T>& arr) : seq(arr), n((int)arr.size()), sa(n), rank(n), lcp(n) {
        vector<T> distinct(seq);
        sort(distinct.begin(), distinct.end());
        distinct.erase(unique(distinct.begin(), distinct.end()), distinct.end());
        for (int i = 0; i < n;
            i++) rank[i] = (int)(lower_bound(distinct.begin(), distinct.end(), seq[i]) - distinct.begin());
        int classes = (int)distinct.size();
        iota(sa.begin(), sa.end(), 0);
        stable_sort(sa.begin(), sa.end(), [&](int a, int b) { return rank[a] < rank[b]; });
        vector<int> byHalf(n), start, newRank(n);
        for (int k = 1; classes < n; k *= 2) {
            // (sorted by the first k values; done once every class is a single suffix) by the second half first (a
            // suffix too short to have one comes first), then a stable counting sort by the first half
            int m = 0;
            for (int i = n - k; i < n; i++) byHalf[m++] = i;
            for (int i : sa)
                if (i >= k) byHalf[m++] = i - k;
            start.assign(classes + 1, 0);
            for (int r : rank) start[r + 1]++;
            for (int c = 0; c < classes; c++) start[c + 1] += start[c];
            for (int i : byHalf) sa[start[rank[i]]++] = i;
            auto key = [&](int i) { return make_pair(rank[i], i + k < n ? rank[i + k] : -1); };
            int c = 0;
            newRank[sa[0]] = 0;
            for (int t = 1; t < n; t++) {
                if (key(sa[t]) != key(sa[t - 1])) c++;
                newRank[sa[t]] = c;
            }
            swap(rank, newRank);
            classes = c + 1;
        }
        // Kasai: lcp[t] = common prefix of the suffixes at sa[t-1] and sa[t]; walking i in text order, it drops by at
        // most 1 per step, so O(N) in all
        for (int i = 0, h = 0; i < n; i++) {
            int t = rank[i];
            if (t == 0) {
                h = 0;
                continue;
            }
            int j = sa[t - 1];
            while (i + h < n && j + h < n && seq[i + h] == seq[j + h]) h++;
            lcp[t] = h;
            if (h) h--;
        }
        table.push_back(lcp);
        for (int p = 1; (1 << p) <= n; p++) {
            const vector<int>& last = table.back();
            vector<int> row(n - (1 << p) + 1);
            for (int t = 0; t < (int)row.size(); t++) row[t] = min(last[t], last[t + (1 << (p - 1))]);
            table.push_back(move(row));
        }
    }

    // O(1) -- the length of the array
    LEETCODE_NO_SANITIZE int size() const { return n; }

    // O(N) -- the whole array
    LEETCODE_NO_SANITIZE vector<T> getAll() const { return seq; }

    // O(1) -- a[i]; needs 0 <= i < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(int i) const {
        if (i < 0 || i >= size()) throw out_of_range("pointGet: needs 0 <= i < size()");
        return seq[i];
    }

    // O(1) -- how many values match going right from a[i] and a[j]: the largest k with a[i..i+k-1] == a[j..j+k-1] (0
    // when a[i] != a[j]; i == j gives n - i); needs 0 <= i < n and 0 <= j < n, else throws out_of_range
    LEETCODE_NO_SANITIZE int longestCommonPrefix(int i, int j) const {
        if (i < 0 || i >= n || j < 0
            || j >= n) throw out_of_range("longestCommonPrefix: needs 0 <= i < n and 0 <= j < n");
        return commonPrefix(i, j);
    }

    // O(1) -- are a[l1..r1] and a[l2..r2] equal (same length, and the suffixes there share at least that much); needs
    // 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE bool rangesEqual(int l1, int r1, int l2, int r2) const {
        if (l1 < 0 || l1 > r1 || r1 >= size() || l2 < 0 || l2 > r2 || r2 >= size())
            throw out_of_range("rangesEqual: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size()");
        return r1 - l1 == r2 - l2 && commonPrefix(l1, l2) > r1 - l1;
    }

    // O(1) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are equal, -1
    // if it is smaller (a proper prefix is the smaller one), not a bool: when they differ before either ends, the
    // suffixes' order in the suffix array is the answer; needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(),
    // else throws out_of_range
    LEETCODE_NO_SANITIZE int isLexicographicallyGreater(int l1, int r1, int l2, int r2) const {
        if (l1 < 0 || l1 > r1 || r1 >= size() || l2 < 0 || l2 > r2 || r2 >= size())
            throw out_of_range("isLexicographicallyGreater: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size()");
        int len1 = r1 - l1 + 1, len2 = r2 - l2 + 1;
        if (commonPrefix(l1, l2) >= min(len1, len2)) return (len1 > len2) - (len1 < len2);
        return rank[l1] > rank[l2] ? 1 : -1;
    }

    // ---- internals ----

    LEETCODE_NO_SANITIZE int commonPrefix(int i, int j) const {
        // common prefix of the suffixes at i and j: the min of lcp between their places
        if (i == j) return n - i;
        int x = rank[i], y = rank[j];
        if (x > y) swap(x, y);
        x++;
        int p = 31 - __builtin_clz(y - x + 1);
        return min(table[p][x], table[p][y - (1 << p) + 1]);
    }
};
