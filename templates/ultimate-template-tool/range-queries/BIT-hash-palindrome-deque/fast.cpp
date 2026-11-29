// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/BIT-hash-palindrome-deque/fast.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: append appendLeft getAll hashAll hashAllReversed isLexicographicallyGreater isPalindrome longestCommonPrefix longestPalCenteredAtI longestPalCenteredAtIPlusOne pointAdd pointAssign pointChmax pointChmin pointGet pop popLeft rangeHash rangeHashReversed rangesEqual size
// @data-structure-type: BIT
// @letters: same
// @complexities:
//   append: log(N) amortized
//   appendLeft: log(N) amortized
//   getAll: N
//   hashAll: 1
//   hashAllReversed: 1
//   isPalindrome: log(N)
//   pointAdd: log(N)
//   pointAssign: log(N)
//   pointChmax: log(N)
//   pointChmin: log(N)
//   pointGet: 1
//   pop: log(N)
//   popLeft: log(N)
//   rangeHash: log(N)
//   rangeHashReversed: log(N)
//   rangesEqual: log(N)
//   size: 1
//   longestPalCenteredAtI: log^2(N)
//   longestPalCenteredAtIPlusOne: log^2(N)
//   longestCommonPrefix: log^2(N)
//   isLexicographicallyGreater: log^2(N)
//   build: N
// @memory:
//   layout: none
//   node: vals[2*N] F[2*N] G[2*N]
//   tags: none
//   other: none
//   note: a Fenwick tree of (code(a[k]) + offset) * base^-k gives a[l..r]'s hash as a prefix difference times base^r; a second one of (code(a[k]) + offset) * base^k gives the reversed hash; running totals keep hashAll O(1); the window sits mid-array in a tree up to twice the most it has held (+16), rebuilt around the middle in O(N) when an append finds its end full, so pushes are O(log N) amortized

// Range forward and reversed hashes with point updates, on Fenwick trees: each position holds its value times a power
// of the base, so a range's hash is a prefix difference scaled by one power (O(log N)); pointGet and hashAll are O(1).
// The window also grows and shrinks at both ends: it sits mid-array, rebuilt around the middle when an end runs out of
// room (amortized away).
// Values are numbers or single characters (then they hash by their code). All indices 0-based, ranges inclusive.
// Hashes: polynomial, mod a prime (2^61 - 1 unless you pass one), with a base and a value offset drawn at random once
// per run and shared by every FenwickHash in it, so their hashes compare; a base and mod passed to the constructor
// are that structure's own.
//
// Usage:
//     vector<long long> arr = {3, 1, 4, 1, 5};
//     unsigned long long base = 911, mod = 1000000007;            // set these only to match something else
//     FenwickHash<long long> t1(arr);                             // the defaults: negatives, large numbers, chars, the
//     run's random base
//     FenwickHash<long long> t0;                                  // or start empty
//     FenwickHash<long long> t2(arr, base);                       // your base, mod 2^61 - 1
//     FenwickHash<long long> t3(arr, nullopt, mod);               // the run's random base, your mod
//     FenwickHash<long long> t4(arr, base, mod);                  // both
//     FenwickHash<char> s(vector<char>(str.begin(), str.end()));  // characters: T = char
//     t1.pointAssign(2, 1);                                       // a = {3, 1, 1, 1, 5}
//     t1.rangesEqual(1, 2, 2, 3);                                 // true: {1, 1} == {1, 1}
//     s.isPalindrome(0, 6);                                       // true when str = "abacaba"
//     t1.appendLeft(9);                                           // a = {9, 3, 1, 1, 1, 5}
//     t1.pop();                                                   // 5; a = {9, 3, 1, 1, 1}
// The run's random base, shared by every rolling-hash structure built without one (so their hashes compare): no test
// can be built against it. Two rolling-hash templates in one file share this one copy.
#ifndef LEETGOAT_ROLLING_HASH_SHARED
#define LEETGOAT_ROLLING_HASH_SHARED
struct RollingHashShared {
    static constexpr unsigned long long HP = (1ULL << 61) - 1;  // the default mod: a prime
    static inline unsigned long long base = 0;
    static unsigned long long rnd() {
        static mt19937_64 g(chrono::steady_clock::now().time_since_epoch().count());
        return g();
    }
    static void init() {  // (the random base, the first time anything is built)
        if (!base) base = (1ULL << 40) + rnd() % (HP - (1ULL << 41));
    }
};
#endif
// The run's random value offset: a value v hashes as v + offset, so no value an update can make reliably hashes as 0
// (a 0 in front of a range would vanish).
#ifndef LEETGOAT_FENWICK_HASH_SHARED
#define LEETGOAT_FENWICK_HASH_SHARED
struct FenwickHashShared {
    static inline unsigned long long offset = 0;
    static void init() {
        if (!offset) offset = 1 + RollingHashShared::rnd() % (RollingHashShared::HP - 1);
    }
};
#endif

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
struct FenwickHash {
    using U64 = unsigned long long;
    using R = RollingHashShared;
    int n = 0, cap = 0, off = 0;
    HotVector<T> vals;  // vals[p]: the value in slot p (the window is slots off .. off + n - 1)
    HotVector<char> used;  // (is slot p in the window: an empty slot hashes as nothing)
    HotVector<U64> F;  // Fenwick over (code(a[k]) + offset) * base^-p, p = k's slot (1-indexed inside)
    HotVector<U64> G;  // Fenwick over (code(a[k]) + offset) * base^p
    U64 mod, base, baseInv, totF = 0, totG = 0, bEnd = 1, invOff = 1;

    // O(N) -- arr: the initial array (a vector of ints, long longs or chars; negatives are fine), or left out to start
    // empty. Hashing just works with the defaults: any 64-bit values, negatives and characters, with the run's random
    // base (shared by every structure of the run, so their hashes compare) and the prime mod 2^61 - 1 (the fast one:
    // its reduction is two shifts). Set hashBase / hashMod only to match something else: then the mod must be a prime
    // below 2^63 and the base in [2, mod - 2]
    explicit FenwickHash(const vector<T>& arr = {}, optional<U64> hashBase = nullopt, optional<U64> hashMod = nullopt) {
        R::init();
        FenwickHashShared::init();
        mod = hashMod ? *hashMod : R::HP;
        base = (hashBase ? *hashBase : R::base) % mod;
        baseInv = power(base, mod - 2);
        int cap0 = 2 * (int)arr.size() + 16;
        build(arr, cap0, (cap0 - (int)arr.size()) / 2);
    }

    // O(1) -- the current length of the array
    LEETCODE_NO_SANITIZE int size() const { return n; }

    // O(N) -- the whole array
    LEETCODE_NO_SANITIZE vector<T> getAll() const { return vector<T>(vals.begin() + off, vals.begin() + off + n); }

    // O(1) -- a[i]; needs 0 <= i < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE T pointGet(int i) const {
        if (i < 0 || i >= size()) throw out_of_range("pointGet: needs 0 <= i < size()");
        return vals[off + i];
    }

    // O(log N) -- a[i] = v; needs 0 <= i < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE void pointAssign(int i, T v) {
        if (i < 0 || i >= size()) throw out_of_range("pointAssign: needs 0 <= i < size()");
        setSlot(off + i, v);
    }

    // O(log N) -- a[i] += v; needs 0 <= i < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE void pointAdd(int i, T v) {
        if (i < 0 || i >= size()) throw out_of_range("pointAdd: needs 0 <= i < size()");
        setSlot(off + i, vals[off + i] + v);
    }

    // O(log N) -- a[i] = max(a[i], v); needs 0 <= i < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmax(int i, T v) {
        if (i < 0 || i >= size()) throw out_of_range("pointChmax: needs 0 <= i < size()");
        if (v > vals[off + i]) setSlot(off + i, v);
    }

    // O(log N) -- a[i] = min(a[i], v); needs 0 <= i < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE void pointChmin(int i, T v) {
        if (i < 0 || i >= size()) throw out_of_range("pointChmin: needs 0 <= i < size()");
        if (v < vals[off + i]) setSlot(off + i, v);
    }

    // O(log N) -- hash of a[l..r] read left to right (mod 2^61 - 1, random base): equal ranges hash equal; needs
    // 0 <= l <= r < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE U64 rangeHash(int l, int r) const {
        if (l < 0 || l > r || r >= size()) throw out_of_range("rangeHash: needs 0 <= l <= r < size()");
        int pl = off + l, pr = off + r;
        return mul(sub(pre(F, pr + 1), pre(F, pl)), power(base, pr));
    }

    // O(log N) -- are a[l1..r1] and a[l2..r2] equal (by hash); needs
    // 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE bool rangesEqual(int l1, int r1, int l2, int r2) const {
        if (l1 < 0 || l1 > r1 || r1 >= size() || l2 < 0 || l2 > r2 || r2 >= size())
            throw out_of_range("rangesEqual: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size()");
        return r1 - l1 == r2 - l2 && rangeHash(l1, r1) == rangeHash(l2, r2);
    }

    // O(1) -- hash of the whole array (rangeHash(0, n - 1); 0 when empty)
    LEETCODE_NO_SANITIZE U64 hashAll() const { return mul(mul(totF, bEnd), baseInv); }

    // O(log N) -- hash of a[l..r] read right to left: rangeHashReversed(l, r) == rangeHash of the reversed values;
    // needs 0 <= l <= r < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE U64 rangeHashReversed(int l, int r) const {
        if (l < 0 || l > r || r >= size()) throw out_of_range("rangeHashReversed: needs 0 <= l <= r < size()");
        int pl = off + l, pr = off + r;
        return mul(sub(pre(G, pr + 1), pre(G, pl)), power(baseInv, pl));
    }

    // O(1) -- hash of the whole array read right to left (0 when empty)
    LEETCODE_NO_SANITIZE U64 hashAllReversed() const { return mul(totG, invOff); }

    // O(log N) -- is a[l..r] a palindrome (its two hashes agree); needs 0 <= l <= r < size(), else throws
    // out_of_range
    LEETCODE_NO_SANITIZE bool isPalindrome(int l, int r) const {
        if (l < 0 || l > r || r >= size()) throw out_of_range("isPalindrome: needs 0 <= l <= r < size()");
        return rangeHash(l, r) == rangeHashReversed(l, r);
    }

    // O(log N) amortized -- append v at the right end
    LEETCODE_NO_SANITIZE void append(T v) {
        if (off + n == cap) recenter();
        setSlot(off + n, v);
        n++;
        bEnd = mul(bEnd, base);
    }

    // O(log N) amortized -- insert v at the left end (it becomes a[0]; every index shifts up by 1)
    LEETCODE_NO_SANITIZE void appendLeft(T v) {
        if (off == 0) recenter();
        off--;
        n++;
        invOff = mul(invOff, base);
        setSlot(off, v);
    }

    // O(log N) -- remove the last value and return it; needs size() >= 1, else throws out_of_range
    LEETCODE_NO_SANITIZE T pop() {
        if (n < 1) throw out_of_range("pop: needs size() >= 1");
        int p = off + n - 1;
        T v = vals[p];
        clearSlot(p);
        n--;
        bEnd = mul(bEnd, baseInv);
        return v;
    }

    // O(log N) -- remove a[0] and return it (every index shifts down by 1); needs size() >= 1, else throws out_of_range
    LEETCODE_NO_SANITIZE T popLeft() {
        if (n < 1) throw out_of_range("popLeft: needs size() >= 1");
        int p = off;
        T v = vals[p];
        clearSlot(p);
        off++;
        n--;
        invOff = mul(invOff, baseInv);
        return v;
    }

    // O(log^2(N)) -- (l, r) of the longest odd palindrome a[l..r] centred on a[i] (at least (i, i)): a binary search on
    // its radius, log N calls of isPalindrome; needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE pair<long long, long long> longestPalCenteredAtI(long long i) {
        long long len = size();
        if (i < 0 || i >= len) throw out_of_range("longestPalCenteredAtI: needs 0 <= i < n");
        long long lo = 0, hi = min(i, len - 1 - i);
        while (lo < hi) {
            long long mid = (lo + hi + 1) / 2;
            if (isPalindrome(i - mid, i + mid)) lo = mid;
            else hi = mid - 1;
        }
        return {i - lo, i + lo};
    }

    // O(log^2(N)) -- (l, r) of the longest even palindrome a[l..r] centred between a[i] and a[i+1]; (i + 1, i), the
    // empty
    // range, when there is none (so also for i = n - 1): a binary search on its radius, log N calls of isPalindrome;
    // needs 0 <= i < n, else throws out_of_range
    LEETCODE_NO_SANITIZE pair<long long, long long> longestPalCenteredAtIPlusOne(long long i) {
        long long len = size();
        if (i < 0 || i >= len) throw out_of_range("longestPalCenteredAtIPlusOne: needs 0 <= i < n");
        long long lo = 0, hi = min(i + 1, len - 1 - i);
        while (lo < hi) {
            long long mid = (lo + hi + 1) / 2;
            if (isPalindrome(i - mid + 1, i + mid)) lo = mid;
            else hi = mid - 1;
        }
        return {i - lo + 1, i + lo};
    }

    // O(log^2(N)) -- how many values match going right from a[i] and a[j]: the largest k with
    // a[i..i+k-1] == a[j..j+k-1] (0 when a[i] != a[j]; i == j gives n - i): a binary search on k, log N calls of
    // rangesEqual; needs 0 <= i < n and 0 <= j < n, else throws out_of_range
    LEETCODE_NO_SANITIZE long long longestCommonPrefix(long long i, long long j) {
        long long len = size();
        if (i < 0 || i >= len || j < 0 || j >= len)
            throw out_of_range("longestCommonPrefix: needs 0 <= i < n and 0 <= j < n");
        long long lo = 0, hi = len - max(i, j);
        while (lo < hi) {
            long long mid = (lo + hi + 1) / 2;
            if (rangesEqual(i, i + mid - 1, j, j + mid - 1)) lo = mid;
            else hi = mid - 1;
        }
        return lo;
    }

    // O(log^2(N)) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are
    // equal, -1 if it is smaller (a proper prefix is the smaller one), not a bool: a binary search for the first
    // difference (log N calls of rangesEqual), then pointGet on both sides of it; needs
    // 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else throws out_of_range
    LEETCODE_NO_SANITIZE int isLexicographicallyGreater(long long l1, long long r1, long long l2, long long r2) {
        if (l1 < 0 || l1 > r1 || r1 >= size() || l2 < 0 || l2 > r2 || r2 >= size())
            throw out_of_range("isLexicographicallyGreater: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size()");
        long long len1 = r1 - l1 + 1, len2 = r2 - l2 + 1, shorter = min(len1, len2);
        long long lo = 0, hi = shorter;
        while (lo < hi) {
            long long mid = (lo + hi + 1) / 2;
            if (rangesEqual(l1, l1 + mid - 1, l2, l2 + mid - 1)) lo = mid;
            else hi = mid - 1;
        }
        if (lo == shorter) return (len1 > len2) - (len1 < len2);
        return pointGet(l1 + lo) > pointGet(l2 + lo) ? 1 : -1;
    }

    // ---- internals ----

    LEETCODE_NO_SANITIZE void build(const vector<T>& arr, int cap0, int off0) {
        // arr at slots off0.., in a tree of cap0 slots, O(cap0)
        n = (int)arr.size();
        cap = cap0;
        off = off0;
        vals.assign(cap, T());
        used.assign(cap, 0);
        F.assign(cap + 1, 0);
        G.assign(cap + 1, 0);
        totF = 0;
        totG = 0;
        U64 wi = power(baseInv, off), wb = power(base, off);
        for (int k = 0; k < n; k++) {
            vals[off + k] = arr[k];
            used[off + k] = 1;
            U64 c = hval(arr[k]);
            F[off + k + 1] = mul(c, wi);
            totF = add(totF, F[off + k + 1]);
            wi = mul(wi, baseInv);
            G[off + k + 1] = mul(c, wb);
            totG = add(totG, G[off + k + 1]);
            wb = mul(wb, base);
        }
        for (int i = 1; i <= cap; i++) {  // (the linear Fenwick build: each node hands its sum to its parent)
            int j = i + (i & -i);
            if (j <= cap) {
                F[j] = add(F[j], F[i]);
                G[j] = add(G[j], G[i]);
            }
        }
        bEnd = power(base, off + n);  // base^(one past the last slot): hashAll's scale, times base^-1
        invOff = power(baseInv, off);  // base^-(the first slot): hashAllReversed's scale
    }

    LEETCODE_NO_SANITIZE void recenter() {
        // an end is full: the window, mid-array in a tree twice its size (+16), O(N)
        vector<T> cur = getAll();
        int cap0 = 2 * (int)cur.size() + 16;
        build(cur, cap0, (cap0 - (int)cur.size()) / 2);
    }

    LEETCODE_NO_SANITIZE void clearSlot(int p) {  // slot p back to empty (it hashes as nothing)
        addAt(p, mod - hval(vals[p]));
        used[p] = 0;
        vals[p] = T();
    }

    LEETCODE_NO_SANITIZE void setSlot(int p, T v) {  // slot p holds v
        U64 d = sub(hval(v), used[p] ? hval(vals[p]) : 0);
        vals[p] = v;
        used[p] = 1;
        if (d) addAt(p, d);
    }

    LEETCODE_NO_SANITIZE void addAt(int p, U64 d) {  // slot p's code + offset goes up by d
        U64 x = mul(d, power(baseInv, p));
        totF = add(totF, x);
        U64 y = mul(d, power(base, p));
        totG = add(totG, y);
        for (int i = p + 1; i <= cap; i += i & -i) {
            F[i] = add(F[i], x);
            G[i] = add(G[i], y);
        }
    }

    LEETCODE_NO_SANITIZE U64 pre(const vector<U64>& tree, int i) const {  // sum of the first i slots
        U64 s = 0;
        for (; i > 0; i &= i - 1) s = add(s, tree[i]);
        return s;
    }

    LEETCODE_NO_SANITIZE U64 hval(T v) const {
        // a value's code + the run's offset, mod mod (characters by their code, negatives wrapped)
        long long x = (long long)v % (long long)mod;
        if (x < 0) x += (long long)mod;
        return add((U64)x, FenwickHashShared::offset % mod);
    }

    LEETCODE_NO_SANITIZE U64 add(U64 a, U64 b) const {
        a += b;
        return a >= mod ? a - mod : a;
    }

    LEETCODE_NO_SANITIZE U64 sub(U64 a, U64 b) const { return a >= b ? a - b : a + mod - b; }

    LEETCODE_NO_SANITIZE U64 mul(U64 a, U64 b) const {
        unsigned __int128 x = (unsigned __int128)a * b;
        if (mod == R::HP) {  // (2^61 - 1: two shifts instead of a division)
            U64 y = (U64)(x & R::HP) + (U64)(x >> 61);
            y = (y & R::HP) + (y >> 61);
            return y >= R::HP ? y - R::HP : y;
        }
        return (U64)(x % mod);
    }

    LEETCODE_NO_SANITIZE U64 power(U64 b, long long e) const {
        U64 r = 1;
        for (b %= mod; e > 0; e >>= 1, b = mul(b, b))
            if (e & 1) r = mul(r, b);
        return r;
    }
};
