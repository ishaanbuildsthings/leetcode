// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/generic-seg-trees/GenericSparseTable.complex.fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// FAST MODE drawbacks compared with GenericSparseTable.complex.cpp:
//   - sanitizers are skipped in this template and in what you fill in, so a bad access in it goes unreported
// Same public operations and answers, same limits; it needs GCC or Clang and C++17.

// LEETCODE_NO_SANITIZE skips sanitizers in a function. It only changes anything where sanitizers run, like LeetCode: on
// Codeforces it compiles and does nothing.
// This template already uses it. To go further, put it on the one function with your hot loop:
//   LEETCODE_NO_SANITIZE long long maxSum(vector<int>& nums, int k) {
// A lambda needs its own: [&](int x) LEETCODE_NO_SANITIZE { ... }. It does not carry into anything that function calls.
// Bad memory accesses in a marked function go unreported.
#ifndef LEETCODE_NO_SANITIZE
#define LEETCODE_NO_SANITIZE __attribute__((no_sanitize("address"), no_sanitize("undefined")))
#endif
#define LEETCODE_NO_SANITIZE_INLINE LEETCODE_NO_SANITIZE __attribute__((always_inline)) inline

// Any helper these functions call needs LEETCODE_NO_SANITIZE too, and so does a Node or Tag constructor.

// e.g. long long, char, pair, struct, ...
using RawVal = char;

struct Node {
    // bool seen[26];  // which letters appear (a count wouldn't work: combine must be idempotent, see below)
    // LEETCODE_NO_SANITIZE Node() {  // can make an empty constructor which runs every time a Node is made
    //     for (int c = 0; c < 26; c++) seen[c] = false;
    // }
};

LEETCODE_NO_SANITIZE Node baseFn(const RawVal& v, int i) {
    // Node res;
    // res.seen[v - 'a'] = true;
    // return res;
}

// combine MUST be idempotent: combine(x, x) == x (min, max, gcd, lcm, AND, OR, ... but NOT sum or count)
LEETCODE_NO_SANITIZE Node combine(const Node& left, const Node& right) {
    // Node res;
    // for (int c = 0; c < 26; c++) res.seen[c] = left.seen[c] || right.seen[c];
    // return res;
}

// ---- walks: ok, the condition firstFailRight / firstFailLeft test (the site's walks checkbox) ----
// What you pass to firstFailRight / firstFailLeft as x (e.g. long long, pair, struct, ...).
using OkArg = char;  // (the letter)

// The condition the walks test. node: the combined Node of the range a walk has grown so far (a[l..i] for
// firstFailRight, a[i..r] for firstFailLeft), the same Node rangeQuery returns. x: what you passed to the walk (a
// bound, a k, a budget, ...). As the range grows, ok must hold for a while and then fail for good.
bool ok(const Node& node, const OkArg& x) {
    // return !node.seen[x - 'a'];  // (no x so far: the walks stop at the first x)
}
// ---- end of walks ----

// A static array (no updates): O(N log N) build, O(1) rangeQuery (one combine call), O(N log N) Nodes of memory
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


struct SparseTable {
    int n, levels;
    HotVector<Node> t; // t[j * n + i]: the Node of a[i..i + 2^j - 1], for every i with i + 2^j <= n

    LEETCODE_NO_SANITIZE SparseTable(const vector<RawVal>& a) : n(a.size()), levels(n ? 32 - __builtin_clz(n) : 0) {
        t.resize((size_t)levels * n);
        for (int i = 0; i < n; i++) t[i] = baseFn(a[i], i);
        for (int j = 1; j < levels; j++)
            for (int i = 0; i + (1 << j) <= n; i++) t[j * n + i] = combine(t[(j - 1) * n + i],
                t[(j - 1) * n + i + (1 << (j - 1))]);
    }

    // how many elements
    LEETCODE_NO_SANITIZE int size() { return n; }

    // the Node of a[i]; needs 0 <= i < n, else out_of_range
    LEETCODE_NO_SANITIZE Node pointGet(int i) {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return t[i];
    }

    // the Node of a[l..r]: the combine of the two largest power-of-two blocks starting at l and ending at r (they
    // overlap, which is why combine must be idempotent); needs 0 <= l <= r < n, else out_of_range
    LEETCODE_NO_SANITIZE Node rangeQuery(int l, int r) {
        if (l < 0 || r >= n || l > r) throw out_of_range("rangeQuery: needs 0 <= l <= r < n");
        int j = 31 - __builtin_clz(r - l + 1);
        if (l + (1 << j) - 1 == r) return t[j * n + l];
        return combine(t[j * n + l], t[j * n + r - (1 << j) + 1]);
    }

    // the Node of the whole array; needs n >= 1, else out_of_range
    LEETCODE_NO_SANITIZE Node rangeQueryAll() {
        if (n == 0) throw out_of_range("rangeQueryAll: needs n >= 1");
        return rangeQuery(0, n - 1);
    }

    // ---- walks: firstFailRight / firstFailLeft (the site's walks checkbox) ----
    // Walks: grow a range from one fixed end and find where ok (the function you fill in at the top) stops holding.
    // O(log N) calls to ok and combine; any combine works here, not just idempotent ones (the pieces it combines never
    // overlap).
    //
    // Both return an index, never a Node or a value:
    //   firstFailRight(l, x)  the first i >= l where ok(rangeQuery(l, i), x) is false, or n if there's none
    //   firstFailLeft(r, x)   the last i <= r where ok(rangeQuery(i, r), x) is false, or -1 if there's none
    // You get l (or r) back when ok already fails on that one element. ok holds on everything before the answer (i - 1
    // or i + 1 is the last good end; that's l - 1 or r + 1, an empty range, when you got l or r back).
    //
    // There's no counter to keep. A walk written by hand for the k-th one from l keeps one: seen = 0, skip a whole node
    // while seen + (its count) < k, then seen += (its count). The node ok gets is everything from l combined, so its
    // count already is seen plus the next piece, and ok is just:
    //     return node.cnt < x;  (cnt: whatever field of your Node counts them, x: the k)
    //
    // With the example ok above:
    //   st.firstFailRight(l, 'e')  the first 'e' at or after l (n if none)
    //   st.firstFailLeft(r, 'e')   the last 'e' at or before r (-1 if none)
    // Other oks for the example Node:
    //   for (int c = 0; c < 26; c++) if (!node.seen[c]) return true; return false;  (a letter is still missing)
    //     st.firstFailRight(l, x)  the first i >= l where a[l..i] holds every letter, x unused (n if none)
    //
    // the first i >= l where ok(rangeQuery(l, i), x) is false, or n; needs 0 <= l < n, else out_of_range
    LEETCODE_NO_SANITIZE int firstFailRight(int l, const OkArg& x) {
        if (l < 0 || l >= n) throw out_of_range("firstFailRight: needs 0 <= l < n");
        Node acc;  // the Node of a[l..i-1], everything absorbed so far (got: there is some yet)
        bool got = false;
        int i = l;
        for (int j = levels - 1; j >= 0; j--) {  // blocks of 2^j, the biggest first: each size is taken at most once
            if (i + (1 << j) > n) continue;
            Node cand = got ? combine(acc, t[j * n + i]) : t[j * n + i];
            if (ok(cand, x)) acc = cand, got = true, i += 1 << j;
        }
        return i;
    }

    // the last i <= r where ok(rangeQuery(i, r), x) is false, or -1; needs 0 <= r < n, else out_of_range
    LEETCODE_NO_SANITIZE int firstFailLeft(int r, const OkArg& x) {
        if (r < 0 || r >= n) throw out_of_range("firstFailLeft: needs 0 <= r < n");
        Node acc;  // the Node of a[i+1..r], everything absorbed so far (got: there is some yet)
        bool got = false;
        int i = r;
        for (int j = levels - 1; j >= 0; j--) {  // blocks of 2^j, the biggest first: each size is taken at most once
            if (i - (1 << j) + 1 < 0) continue;
            const Node& block = t[j * n + i - (1 << j) + 1];
            Node cand = got ? combine(block, acc) : block;
            if (ok(cand, x)) acc = cand, got = true, i -= 1 << j;
        }
        return i;
    }
    // ---- end of walks ----
};
