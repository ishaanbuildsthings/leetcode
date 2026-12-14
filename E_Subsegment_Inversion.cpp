#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/bitset/DynamicBitset.cpp
#include <bits/stdc++.h>
using namespace std;

// DynamicBitset: n bits, n chosen at runtime and able to grow and shrink (appendBit / popBit / resize). Built on its
// own array of 64-bit words, so unlike std::bitset it also gives range ops that only touch the words in the range.
// Bit i is index i of an array of 0s and 1s, and strings read left to right like an array:
//   "1101" -> bits 0, 1, 3 set
// Nothing wraps around and nothing overflows: a shift drops the bits pushed past either end and shifts in 0s.
// Whole-set ops (countOnes, &, |, ^, shifts, ...) cost O(n/64): the bits are packed 64 to a machine word.
// Invalid calls (an index outside [0, n), sets of different sizes, a negative shift) throw with a message.
//
// DynamicBitset a(8);                 // 00000000
// DynamicBitset b("1101");            // 1101   (n = 4: bits 0, 1, 3)
// DynamicBitset c(n, true);           // n bits, all 1
//
// Subset sum, sums up to total:
//   DynamicBitset reach(total + 1);
//   reach.set(0);
//   for (int w : weights) reach.orWithShiftedUp(w);   // reach |= reach << w, in place, no temporary
//   reach.get(target)
//
// Visit every set bit, smallest first / largest first:
//   for (int i = b.minIndexOfOne(); i != -1; i = b.nextOneAfter(i)) { ... }
//   for (int i = b.maxIndexOfOne(); i != -1; i = b.prevOneBefore(i)) { ... }
// Counting uses the CPU's popcnt instruction where there is one (every x86 judge): only the counting functions get it,
// nothing else in your file changes, and other machines (ARM) compile them without it
#if defined(__x86_64__) || defined(__i386__)
#define DYNAMIC_BITSET_POPCNT __attribute__((target("popcnt")))
#else
#define DYNAMIC_BITSET_POPCNT
#endif

struct DynamicBitset {
    using Word = unsigned long long;
    int n = 0;
    vector<Word> words;   // bit i is bit (i % 64) of words[i / 64]; bits at n and above are always 0

    // O(n/64) -- n bits, all equal to fill; needs n >= 0, else throws invalid_argument
    explicit DynamicBitset(int n = 0, bool fill = false) : n(n) {
        if (n < 0) {
            throw invalid_argument("DynamicBitset: size " + to_string(n) + " is negative");
        }
        words.assign((n + 63) >> 6, fill ? ~0ULL : 0ULL);
        trim();
    }

    // O(n) -- n = s.size(), s[i] is bit i; needs only '0' / '1', else throws invalid_argument
    explicit DynamicBitset(const string& s) : DynamicBitset((int)s.size()) {
        for (int i = 0; i < n; i++) {
            if (s[i] == '1') {
                words[i >> 6] |= 1ULL << (i & 63);
            } else if (s[i] != '0') {
                throw invalid_argument("DynamicBitset: string has a character other than '0' / '1' at index "
                    + to_string(i));
            }
        }
    }

    // O(1) -- how many bits there are in total (n), not how many are 1
    int numBits() const { return n; }

    // ---- single bits: O(1), need 0 <= i < n, else throw out_of_range ----

    // O(1) -- bit i: 0 or 1
    int get(int i) const { check(i); return words[i >> 6] >> (i & 63) & 1; }

    // O(1) -- bit i = 1
    void set(int i) { check(i); words[i >> 6] |= 1ULL << (i & 63); }

    // O(1) -- bit i = 0
    void unset(int i) { check(i); words[i >> 6] &= ~(1ULL << (i & 63)); }

    // O(1) -- bit i = 1 - bit i
    void toggle(int i) { check(i); words[i >> 6] ^= 1ULL << (i & 63); }

    // O(1) -- bit i = zeroOrOne; zeroOrOne must be 0 or 1, else throws invalid_argument
    void setBit(int i, int zeroOrOne) { checkBit(zeroOrOne); zeroOrOne ? set(i) : unset(i); }

    // ---- growing and shrinking ----

    // O(1) amortized -- adds one more bit, holding zeroOrOne, past the current highest index: it becomes index n and
    // the bitset grows to n + 1 bits; zeroOrOne must be 0 or 1, else throws invalid_argument
    void appendBit(int zeroOrOne) {
        checkBit(zeroOrOne);
        if ((n & 63) == 0) {
            words.push_back(0);
        }
        n++;
        setBit(n - 1, zeroOrOne);
    }

    // O(1) -- removes the highest-index bit (index n - 1), shrinking to n - 1 bits, and returns it (0 or 1); needs
    // n >= 1, else throws out_of_range
    int popBit() {
        if (n == 0) {
            throw out_of_range("DynamicBitset: popBit on an empty bitset");
        }
        int last = get(n - 1);
        n--;
        words.resize((n + 63) >> 6);
        trim();
        return last;
    }

    // O(max(old n, newN)/64) -- changes the number of bits to newN; needs newN >= 0, else throws invalid_argument
    //   smaller: cuts off the top bits (highest indexes): "11011" resized to 3 -> "110"
    //   bigger: makes room for more 0s at the top: "110" resized to 5 -> "11000"
    void resize(int newN) {
        if (newN < 0) {
            throw invalid_argument("DynamicBitset: size " + to_string(newN) + " is negative");
        }
        n = newN;
        words.resize((n + 63) >> 6, 0);
        trim();
    }

    // ---- whole set ----

    // O(n/64) -- every bit = 1
    void setAll() { fill(words.begin(), words.end(), ~0ULL); trim(); }

    // O(n/64) -- every bit = 0
    void unsetAll() { fill(words.begin(), words.end(), 0ULL); }

    // O(n/64) -- every bit flipped
    void toggleAll() {
        for (Word& w : words) {
            w = ~w;
        }
        trim();
    }

    // O(n/64) -- how many bits are 1
    DYNAMIC_BITSET_POPCNT int countOnes() const {
        const Word* w = words.data();
        int wc = (int)words.size();
        int total = 0;
        for (int i = 0; i < wc; i++) {
            total += __builtin_popcountll(w[i]);
        }
        return total;
    }

    // O(n/64) -- how many bits are 0
    int countZeros() const { return n - countOnes(); }

    // O(n/64) -- every bit is 0 (true when n = 0)
    bool allZeros() const {
        for (Word w : words) {
            if (w) {
                return false;
            }
        }
        return true;
    }

    // O(n/64) -- every bit is 1 (true when n = 0)
    bool allOnes() const { return countOnes() == n; }

    // ---- ranges [l, r] inclusive: O((r - l)/64 + 1) each; need 0 <= l <= r < n, else throw out_of_range ----

    // O((r - l)/64 + 1) -- bits l..r = 1
    void rangeSet(int l, int r) { checkRange(l, r); forRangeWords(l, r, [](Word& w, Word m) { w |= m; }); }

    // O((r - l)/64 + 1) -- bits l..r = 0
    void rangeUnset(int l, int r) { checkRange(l, r); forRangeWords(l, r, [](Word& w, Word m) { w &= ~m; }); }

    // O((r - l)/64 + 1) -- bits l..r flipped
    void rangeToggle(int l, int r) { checkRange(l, r); forRangeWords(l, r, [](Word& w, Word m) { w ^= m; }); }

    // O((r - l)/64 + 1) -- how many of bits l..r are 1
    DYNAMIC_BITSET_POPCNT int countOnesInRange(int l, int r) const {
        checkRange(l, r);
        int lw = l >> 6, rw = r >> 6;
        Word lowMask = ~0ULL << (l & 63), highMask = ~0ULL >> (63 - (r & 63));
        if (lw == rw) {
            return __builtin_popcountll(words[lw] & lowMask & highMask);
        }
        int total = __builtin_popcountll(words[lw] & lowMask) + __builtin_popcountll(words[rw] & highMask);
        for (int i = lw + 1; i < rw; i++) {
            total += __builtin_popcountll(words[i]);
        }
        return total;
    }

    // O((r - l)/64 + 1) -- how many of bits l..r are 0
    int countZerosInRange(int l, int r) const { return (r - l + 1) - countOnesInRange(l, r); }

    // ---- searches: an index, or -1 when there is none; each costs O(distance to the answer / 64 + 1), O(n/64) at
    // worst ----

    // the smallest bit index holding a 1, or -1 if every bit is 0
    int minIndexOfOne() const { return nextOneAfter(-1); }

    // the largest bit index holding a 1, or -1 if every bit is 0
    int maxIndexOfOne() const { return prevOneBefore(n); }

    // the smallest bit index above i holding a 1, or -1; needs -1 <= i < n, else throws out_of_range
    int nextOneAfter(int i) const {
        if (i < -1 || i >= n) {
            throwOutOfRange(i);
        }
        int j = i + 1;
        if (j >= n) {
            return -1;
        }
        int wi = j >> 6;
        Word w = words[wi] & (~0ULL << (j & 63));
        while (!w) {
            if (++wi == (int)words.size()) {
                return -1;
            }
            w = words[wi];
        }
        return (wi << 6) + __builtin_ctzll(w);
    }

    // the largest bit index below i holding a 1, or -1; needs 0 <= i <= n, else throws out_of_range
    int prevOneBefore(int i) const {
        if (i < 0 || i > n) {
            throwOutOfRange(i);
        }
        int j = i - 1;
        if (j < 0) {
            return -1;
        }
        int wi = j >> 6;
        Word w = words[wi] & (~0ULL >> (63 - (j & 63)));
        while (!w) {
            if (--wi < 0) {
                return -1;
            }
            w = words[wi];
        }
        return (wi << 6) + 63 - __builtin_clzll(w);
    }

    // the smallest bit index holding a 0, or -1 if every bit is 1
    int minIndexOfZero() const { return nextZeroAfter(-1); }

    // the smallest bit index above i holding a 0, or -1; needs -1 <= i < n, else throws out_of_range
    int nextZeroAfter(int i) const {
        if (i < -1 || i >= n) {
            throwOutOfRange(i);
        }
        int j = i + 1;
        if (j >= n) {
            return -1;
        }
        int wi = j >> 6;
        Word w = ~words[wi] & (~0ULL << (j & 63));
        while (!w) {
            if (++wi == (int)words.size()) {
                return -1;
            }
            w = ~words[wi];
        }
        int res = (wi << 6) + __builtin_ctzll(w);
        return res < n ? res : -1;
    }

    // the largest bit index holding a 0, or -1 if every bit is 1
    int maxIndexOfZero() const { return prevZeroBefore(n); }

    // the largest bit index below i holding a 0, or -1; needs 0 <= i <= n, else throws out_of_range
    int prevZeroBefore(int i) const {
        if (i < 0 || i > n) {
            throwOutOfRange(i);
        }
        int j = i - 1;
        if (j < 0) {
            return -1;
        }
        int wi = j >> 6;
        Word w = ~words[wi] & (~0ULL >> (63 - (j & 63)));
        while (!w) {
            if (--wi < 0) {
                return -1;
            }
            w = ~words[wi];
        }
        return (wi << 6) + 63 - __builtin_clzll(w);
    }

    // O(n/64 + number of 1s) -- calls f(i) for every bit index i holding a 1, smallest bit index first
    //   DynamicBitset b("01101");
    //   b.forEachOne([&](int i) { cout << i << ' '; });   // prints 1 2 4
    template <typename F>
    void forEachOne(F f) const {
        for (int wi = 0; wi < (int)words.size(); wi++) {
            for (Word w = words[wi]; w; w &= w - 1) {
                f((wi << 6) + __builtin_ctzll(w));
            }
        }
    }

    // ---- two bitsets, used like numbers: both need the same n, else throw invalid_argument (== just compares) ----

    // O(n/64) each -- a &= b, a |= b, a ^= b change a in place, bit i = a[i] AND / OR / XOR b[i];
    // a & b, a | b, a ^ b, ~a (NOT) return a NEW bitset of the same n (one allocation)
    DynamicBitset& operator&=(const DynamicBitset& o) {
        checkSameSize(o); for (size_t i = 0; i < words.size(); i++) words[i] &= o.words[i]; return *this;
    }
    DynamicBitset& operator|=(const DynamicBitset& o) {
        checkSameSize(o); for (size_t i = 0; i < words.size(); i++) words[i] |= o.words[i]; return *this;
    }
    DynamicBitset& operator^=(const DynamicBitset& o) {
        checkSameSize(o); for (size_t i = 0; i < words.size(); i++) words[i] ^= o.words[i]; return *this;
    }
    DynamicBitset operator&(const DynamicBitset& o) const { DynamicBitset res = *this; res &= o; return res; }
    DynamicBitset operator|(const DynamicBitset& o) const { DynamicBitset res = *this; res |= o; return res; }
    DynamicBitset operator^(const DynamicBitset& o) const { DynamicBitset res = *this; res ^= o; return res; }
    DynamicBitset operator~() const { DynamicBitset res = *this; res.toggleAll(); return res; }
    // O(n/64) -- same n and same bits (different sizes are just unequal, no throw)
    bool operator==(const DynamicBitset& o) const { return n == o.n && words == o.words; }
    bool operator!=(const DynamicBitset& o) const { return !(*this == o); }

    // O(n/64) -- true if any bit is 1, like a nonzero number, so these read like int masks:
    //   if (b) / if (!b)        some bit is 1 / every bit is 0
    //   if (a & b)              a and b share a 1
    //   if ((a & b) == a)       every 1 in a is also in b
    explicit operator bool() const { return !allZeros(); }

    // ---- shifts: O(n/64), need k >= 0, else throw invalid_argument; k >= n gives all 0; n stays the same ----

    // O(n/64) -- b <<= k: bit i moves to i + k (toward the end); bits past n - 1 drop off, bits 0..k-1 become 0
    DynamicBitset& operator<<=(int k) {
        checkShift(k);
        if (k >= n) {
            unsetAll();
            return *this;
        }
        int ws = k >> 6, bs = k & 63, wc = words.size();
        if (bs == 0) {
            for (int i = wc - 1; i >= ws; i--) {
                words[i] = words[i - ws];
            }
        } else {
            for (int i = wc - 1; i > ws; i--) {
                words[i] = (words[i - ws] << bs) | (words[i - ws - 1] >> (64 - bs));
            }
            words[ws] = words[0] << bs;
        }
        fill(words.begin(), words.begin() + ws, 0ULL);
        trim();
        return *this;
    }

    // O(n/64) -- b >>= k: bit i moves to i - k (toward the start); bits below 0 drop off, the top k become 0
    DynamicBitset& operator>>=(int k) {
        checkShift(k);
        if (k >= n) {
            unsetAll();
            return *this;
        }
        int ws = k >> 6, bs = k & 63, wc = words.size();
        if (bs == 0) {
            for (int i = 0; i + ws < wc; i++) {
                words[i] = words[i + ws];
            }
        } else {
            for (int i = 0; i + ws + 1 < wc; i++) {
                words[i] = (words[i + ws] >> bs) | (words[i + ws + 1] << (64 - bs));
            }
            words[wc - ws - 1] = words[wc - 1] >> bs;
        }
        fill(words.end() - ws, words.end(), 0ULL);
        return *this;
    }

    // O(n/64) -- copies, see <<= and >>=
    DynamicBitset operator<<(int k) const { DynamicBitset res = *this; res <<= k; return res; }
    DynamicBitset operator>>(int k) const { DynamicBitset res = *this; res >>= k; return res; }

    // O(n/64) -- this |= this << k in place, with no temporary: the subset-sum / knapsack step
    void orWithShiftedUp(int k) {
        checkShift(k);
        if (k >= n) {
            return;
        }
        int ws = k >> 6, bs = k & 63, wc = words.size();
        // top word down, so each word reads lower words that have not been changed yet
        if (bs == 0) {
            for (int i = wc - 1; i >= ws; i--) {
                words[i] |= words[i - ws];
            }
        } else {
            for (int i = wc - 1; i > ws; i--) {
                words[i] |= (words[i - ws] << bs) | (words[i - ws - 1] >> (64 - bs));
            }
            words[ws] |= words[0] << bs;
        }
        trim();
    }

    // ---- conversions ----

    // O(n) -- s[i] is bit i, length n
    string toString() const {
        string s(n, '0');
        forEachOne([&](int i) { s[i] = '1'; });
        return s;
    }

    // O(n/64) -- the bits as one number, bit i -> bit i, so bits 0, 1, 3 -> 11; only works when every 1 is at index
    // 0..63, else throws overflow_error (a number only has 64 bits)
    unsigned long long toNumber() const {
        for (size_t i = 1; i < words.size(); i++) {
            if (words[i]) {
                throw overflow_error("DynamicBitset: toNumber with a 1 at bit " + to_string(nextOneAfter(63))
                    + ", past bit 63");
            }
        }
        return words.empty() ? 0 : words[0];
    }

    // ---- internals ----
    void trim() {
        if ((n & 63) && !words.empty()) {
            words.back() &= (1ULL << (n & 63)) - 1;
        }
    }
    // op(word, mask) on each word that bits l..r touch, mask = the part of l..r inside that word
    template <typename Op>
    void forRangeWords(int l, int r, Op op) {
        int lw = l >> 6, rw = r >> 6;
        Word lowMask = ~0ULL << (l & 63), highMask = ~0ULL >> (63 - (r & 63));
        if (lw == rw) {
            op(words[lw], lowMask & highMask);
            return;
        }
        op(words[lw], lowMask);
        for (int i = lw + 1; i < rw; i++) {
            op(words[i], ~0ULL);
        }
        op(words[rw], highMask);
    }
    [[noreturn]] void throwOutOfRange(int i) const {
        throw out_of_range("DynamicBitset: index " + to_string(i) + " is outside [0, " + to_string(n) + ")");
    }
    void check(int i) const {
        if ((unsigned)i >= (unsigned)n) {
            throwOutOfRange(i);
        }
    }
    void checkRange(int l, int r) const {
        if (l < 0 || r >= n || l > r) {
            throw out_of_range("DynamicBitset: range [" + to_string(l) + ", " + to_string(r) + "] is not inside [0, "
                + to_string(n) + ")");
        }
    }
    void checkSameSize(const DynamicBitset& o) const {
        if (n != o.n) {
            throw invalid_argument("DynamicBitset: sizes differ (" + to_string(n) + " vs " + to_string(o.n) + ")");
        }
    }
    static void checkBit(int zeroOrOne) {
        if (zeroOrOne != 0 && zeroOrOne != 1) {
            throw invalid_argument("DynamicBitset: bit value " + to_string(zeroOrOne) + " is not 0 or 1");
        }
    }
    static void checkShift(int k) {
        if (k < 0) {
            throw invalid_argument("DynamicBitset: shift by " + to_string(k) + ", which is negative");
        }
    }
};


// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/hash-tables/hashMap.cpp
#include <bits/stdc++.h>
#include <ext/pb_ds/assoc_container.hpp>
using namespace std;
using namespace __gnu_pbds;
using ll = long long;

// Hash for the keys: splitmix64 with a random seed picked when the program starts, so anti-hash tests can't force
// collisions. Integers cost one splitmix64; pairs two; strings one per 8 characters.
struct FastHash {
    static uint64_t splitmix64(uint64_t x) {
        x += 0x9e3779b97f4a7c15ULL;
        x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
        x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
        return x ^ (x >> 31);
    }
    static uint64_t seed() {
        static const uint64_t s = splitmix64(chrono::steady_clock::now().time_since_epoch().count());
        return s;
    }
    template <class T, enable_if_t<is_integral_v<T>, int> = 0>
    size_t operator()(T x) const { return splitmix64((uint64_t)x + seed()); }
    template <class A, class B>
    size_t operator()(const pair<A, B>& p) const { return splitmix64((*this)(p.first) ^ (uint64_t)p.second); }
    size_t operator()(const string& s) const {
        uint64_t h = seed() ^ s.size();
        size_t i = 0;
        for (; i + 8 <= s.size(); i += 8) {
            uint64_t chunk;
            memcpy(&chunk, s.data() + i, 8);
            h = splitmix64(h ^ chunk);
        }
        uint64_t tail = 0;
        memcpy(&tail, s.data() + i, s.size() - i);
        return splitmix64(h ^ tail);
    }
};

// hash_map<K, V>: an unordered map, a pb_ds gp_hash_table (open addressing), much faster than std::unordered_map and
// unhackable thanks to FastHash. Every operation below is O(1) expected.
template <class K, class V> using hash_map = gp_hash_table<K, V, FastHash>;

// ============================================================================ KEY AND VALUE TYPES
// Keys work out of the box for:
//   any integer type      hash_map<int, ...>, hash_map<ll, ...>, hash_map<char, ...>, hash_map<uint64_t, ...>, ...
//   a pair of integers    hash_map<pair<int, int>, ...>, hash_map<pair<ll, ll>, ...>, ...
//   string                hash_map<string, ...>
// Anything else as a key (tuple, vector, double, a struct) needs its own operator() added to FastHash.
// Values can be any type: hash_map<int, int>, hash_map<string, vector<int>>, hash_map<ll, pair<int, int>>,
// hash_map<int, hash_map<int, int>> (a map of maps works), ...
//
// ============================================================================ MAKING ONE
//   hash_map<int, int> cnt;                                    // empty
//   hash_map<int, int> cnt;  for (int x : arr) cnt[x]++;       // count occurrences
//   hash_map<string, vector<int>> positions;                   // values can be containers
//   hash_map<pair<int, int>, ll> best;                         // pair keys
//
// ============================================================================ ADDING, CHANGING, REMOVING
//   cnt[7] = 3;                         // set the value for 7 (adds 7 if it's new)
//   cnt[7]++;                           // a missing key starts at 0 (int, ll), "" (string), {} (vector), ...
//   positions["abc"].push_back(i);      // same: a missing key starts as an empty vector
//   best[{r, c}] = 10;                  // pair keys: braces build the pair
//   cnt.insert({7, 3});                 // add 7 -> 3 only if 7 isn't there yet (never overwrites)
//   cnt.erase(7);                       // remove key 7 (nothing happens if it isn't there)
//   bool removed = cnt.erase(7);        // true if 7 was there and got removed
//   cnt.clear();                        // remove everything
//
// ============================================================================ IS A KEY IN THE MAP?
// There is NO .count() and NO .contains() on gp_hash_table: always compare find() against end().
// Careful: reading cnt[k] to check ADDS k (with value 0). Use find when you only want to look.
//   if (cnt.find(7) != cnt.end()) { ... }        // 7 IS a key
//   if (cnt.find(7) == cnt.end()) { ... }        // 7 is NOT a key
//   bool has = cnt.find(7) != cnt.end();
//
// ============================================================================ READING A VALUE
//   int v = cnt[7];                     // the value, or adds 7 with value 0 first if it's missing
//   auto it = cnt.find(7);              // look without adding:
//   if (it != cnt.end()) { int v = it->second; }        // 7 IS a key: it->first is 7, it->second its value
//   else { }                                            // 7 is NOT a key (it == cnt.end()): nothing added
//   int v = it != cnt.end() ? it->second : -1;          // with a default when missing
//
// ============================================================================ SIZE
//   int n = cnt.size();                 // how many keys
//   if (cnt.empty()) { ... }            // no keys at all
//
// ============================================================================ LOOPING
// The order is arbitrary (it's a hash table) and can change after an insert. Don't insert or erase while looping.
//   for (auto& [key, value] : cnt) { ... }               // keys and values
//   for (auto& [key, value] : cnt) { value *= 2; }       // change values in place (the & matters)
//   for (auto& [key, _] : cnt) { ... }                   // just keys
//   for (auto& [_, value] : cnt) { ... }                 // just values
//   for (auto& [rc, value] : best) { auto [r, c] = rc; } // pair keys, unpacked
//   for (auto& kv : cnt) { kv.first; kv.second; }        // the same without structured bindings
//   vector<int> keys;  for (auto& [key, _] : cnt) keys.push_back(key);   // copy the keys out (sort if needed)
//   // to erase while scanning: collect the keys into a vector first, then erase each one afterwards
//
// ============================================================================ GOTCHAS
//   - .count(), .contains(), .at(), .reserve(), .bucket_count() don't exist (see above for find != end).
//   - cnt[k] on a missing key adds it, so checking with cnt[k] grows the map (and size()). Use find to look.
//   - The order is not insertion order and not sorted.
//   - It uses more memory than unordered_map; for small int keys in [0, n), a plain vector is faster still.
// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/rolling-hash-palindrome/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/rolling-hash-palindrome/template.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

// @operations: append getAll hashAll hashAllReversed isLexicographicallyGreater isPalindrome longestCommonPrefix longestPalCenteredAtI longestPalCenteredAtIPlusOne pointGet pop rangeHash rangeHashReversed rangesEqual size
// @data-structure-type: rolling-hash
// @letters: same
// @complexities:
//   append: 1
//   getAll: N
//   isPalindrome: 1
//   pointGet: 1
//   pop: 1
//   rangeHash: 1
//   rangeHashReversed: 1
//   rangesEqual: 1
//   size: 1
//   hashAll: 1
//   hashAllReversed: 1
//   longestPalCenteredAtI: log(N)
//   longestPalCenteredAtIPlusOne: log(N)
//   longestCommonPrefix: log(N)
//   isLexicographicallyGreater: log(N)
//   build: N
// @memory:
//   layout: none
//   node: back[1*N] P[1*N] RB[1*N]
//   tags: none
//   other: pw[1*N] pwi[1*N]
//   note: prefix hashes read both ways; the right end only, so every op is O(1) worst case

// Rolling hashes read both ways over a window that grows and shrinks at the right end: range hashes, reversed range
// hashes and palindrome checks in O(1) worst case (the longest palindrome around a centre by binary search).
// Values are numbers or single characters (then they hash by their code). All indices 0-based, ranges inclusive.
// Hashes: polynomial, mod a prime (2^61 - 1 unless you pass one) with a base drawn at random once per run and shared by
// every structure in it, so hashes compare across structures; a base and mod passed to the constructor are that
// structure's own. The base needs no relation to the alphabet: with a 61-bit prime mod and a random base, collisions
// are chance (about 2^-61 per comparison), not structure.
//
// Usage:
//     vector<long long> arr = {3, 1, 4, 1, 5};
//     unsigned long long base = 911, mod = 1000000007;                                    // set these only to match
//     something else (unset, they are shared between structures, so hashes compare)
//     RollingHashPalindrome<long long> t1(arr);                                           // the defaults: hashing just
//     works for negatives, large numbers, chars, with the run's random base
//     RollingHashPalindrome<long long> t0;                                                // or start empty
//     RollingHashPalindrome<int> ti(vector<int>{3, 1, 4});                                // ints work too (T = int),
//     and negatives
//     RollingHashPalindrome<long long> t2(arr, base);                                     // your base, mod 2^61 - 1
//     RollingHashPalindrome<long long> t3(arr, nullopt, mod);                             // the run's random base,
//     your mod
//     RollingHashPalindrome<long long> t4(arr, base, mod);                                // both
//     RollingHashPalindrome<char> s(vector<char>(str.begin(), str.end()));                // characters: T = char
//     t1.rangeHash(0, 2) == RollingHashPalindrome<long long>({3, 1, 4}).rangeHash(0, 2);  // true: the same values,
//     base and mod (the run's)
// The run's random base, shared by every rolling-hash structure built without one (so their hashes compare): no test
// can be built against it. Two rolling-hash templates in one file share this one copy.
#ifndef LEETGOAT_ROLLING_HASH_SHARED
#define LEETGOAT_ROLLING_HASH_SHARED
struct RollingHashShared {
    static constexpr unsigned long long HP = (1ULL << 61) - 1;  // the default mod: a prime
    static inline unsigned long long base = 0;
    // the run's random value offset: a value v hashes as v + offset (not v + 1: then -1 would hash as 0, and a 0 in
    // front of a range vanishes, so {-1, 5} and {5} would hash alike)
    static inline unsigned long long offset = 0;
    static unsigned long long rnd() {
        static mt19937_64 g(chrono::steady_clock::now().time_since_epoch().count());
        return g();
    }
    static void init() {  // (the random base and offset, the first time anything is built)
        if (!base) base = (1ULL << 40) + rnd() % (HP - (1ULL << 41));
        if (!offset) offset = 1 + rnd() % (HP - 1);
    }
};
#endif

template <typename T>
struct RollingHashPalindrome {
    using U64 = unsigned long long;
    using R = RollingHashShared;
    vector<T> back;
    vector<U64> P;  // P[k]: hash of back[0..k] read left to right
    vector<U64> RB;  // RB[k]: sum of hval(back[k']) * base^k' over k' <= k: the back half read backwards
    U64 mod, base, baseInv;
    vector<U64> pw{1}, pwi{1};  // pw[k] = base^k, pwi[k] = base^-k, grown as the window grows (amortized O(1))

    // O(N) -- arr: the initial array (a vector of ints, long longs or chars; negatives are fine), or left out to start
    // empty. Hashing just works with the defaults: any 64-bit values, negatives and characters, with the run's random
    // base
    // (shared by every structure of the run, so their hashes compare) and the prime mod 2^61 - 1 (the fast one: its
    // reduction is two shifts). Set hashBase / hashMod only to match something else: then every value must be below the
    // mod, the mod a prime below 2^63, and the base in [2, mod - 2]
    explicit RollingHashPalindrome(const vector<T>& arr = {}, optional<U64> hashBase = nullopt,
        optional<U64> hashMod = nullopt) {
        R::init();
        mod = hashMod ? *hashMod : R::HP;
        base = (hashBase ? *hashBase : R::base) % mod;
        baseInv = power(base, mod - 2);
        for (const T& v : arr) append(v);
    }

    // O(1) -- the current length of the window
    int size() const { return (int)back.size(); }

    // O(N) -- the whole window
    vector<T> getAll() const {
        return back;
    }

    // O(1) -- a[i]; needs 0 <= i < size(), else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= size()) throw out_of_range("pointGet: needs 0 <= i < size()");
        return back[i];
    }

    // O(1) -- append v at the right end
    void append(T v) {
        U64 hv = hval(v);
        size_t k = back.size();
        P.push_back(k ? add(mul(P.back(), base), hv) : hv);
        powers(k);
        RB.push_back(add(k ? RB.back() : 0, mul(hv, pw[k])));
        back.push_back(v);
    }

    // O(1) -- remove a[size()-1] and return it; needs size() >= 1, else throws out_of_range
    T pop() {
        if (size() < 1) throw out_of_range("pop: needs size() >= 1");
        P.pop_back();
        RB.pop_back();
        T v = back.back();
        back.pop_back();
        return v;
    }

    // O(1) -- hash of a[l..r] read left to right (mod 2^61 - 1, random base): equal ranges hash equal; needs
    // 0 <= l <= r < size(), else throws out_of_range
    U64 rangeHash(int l, int r) {
        if (l < 0 || l > r || r >= size()) throw out_of_range("rangeHash: needs 0 <= l <= r < size()");
        return hash(l, r);
    }

    // O(1) -- hash of a[l..r] read right to left (what rangeHash gives for the reversed range); needs
    // 0 <= l <= r < size(), else throws out_of_range
    U64 rangeHashReversed(int l, int r) {
        if (l < 0 || l > r || r >= size()) throw out_of_range("rangeHashReversed: needs 0 <= l <= r < size()");
        return hashRev(l, r);
    }

    // O(1) -- is a[l..r] a palindrome (its two readings hash equal); needs 0 <= l <= r < size(), else throws
    // out_of_range
    bool isPalindrome(int l, int r) {
        if (l < 0 || l > r || r >= size()) throw out_of_range("isPalindrome: needs 0 <= l <= r < size()");
        return hash(l, r) == hashRev(l, r);
    }

    // O(1) -- are a[l1..r1] and a[l2..r2] equal (same length and hash); needs 0 <= l1 <= r1 < size() and
    // 0 <= l2 <= r2 < size(), else throws out_of_range
    bool rangesEqual(int l1, int r1, int l2, int r2) {
        if (l1 < 0 || l1 > r1 || r1 >= size() || l2 < 0 || l2 > r2 || r2 >= size())
            throw out_of_range("rangesEqual: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size()");
        return r1 - l1 == r2 - l2 && hash(l1, r1) == hash(l2, r2);
    }

    // O(1) -- hash of the whole array a[0..n-1]: the same base and mod as rangeHash (shared by every structure
    // this run, so it compares with another one's hashes); needs n >= 1, else throws out_of_range
    auto hashAll() {
        if (size() < 1) throw out_of_range("hashAll: needs n >= 1");
        return rangeHash(0, size() - 1);
    }

    // O(1) -- hash of the whole array reversed, a[n-1], ..., a[0] (rangeHashReversed(0, n - 1)); it uses the same base
    // and mod as rangeHash, so it equals rangeHash of any range holding those values in that order (and any structure's
    // hashes this run); needs n >= 1, else throws out_of_range
    auto hashAllReversed() {
        if (size() < 1) throw out_of_range("hashAllReversed: needs n >= 1");
        return rangeHashReversed(0, size() - 1);
    }

    // O(log(N)) -- (l, r) of the longest odd palindrome a[l..r] centred on a[i] (at least (i, i)): a binary search on
    // its radius, log N calls of isPalindrome; needs 0 <= i < n, else throws out_of_range
    pair<long long, long long> longestPalCenteredAtI(long long i) {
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

    // O(log(N)) -- (l, r) of the longest even palindrome a[l..r] centred between a[i] and a[i+1]; (i + 1, i), the empty
    // range, when there is none (so also for i = n - 1): a binary search on its radius, log N calls of isPalindrome;
    // needs 0 <= i < n, else throws out_of_range
    pair<long long, long long> longestPalCenteredAtIPlusOne(long long i) {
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

    // O(log(N)) -- how many values match going right from a[i] and a[j]: the largest k with
    // a[i..i+k-1] == a[j..j+k-1] (0 when a[i] != a[j]; i == j gives n - i): a binary search on k, log N calls of
    // rangesEqual; needs 0 <= i < n and 0 <= j < n, else throws out_of_range
    long long longestCommonPrefix(long long i, long long j) {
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

    // O(log(N)) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are
    // equal, -1 if it is smaller (a proper prefix is the smaller one), not a bool: a binary search for the first
    // difference (log N calls of rangesEqual), then pointGet on both sides of it; needs
    // 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else throws out_of_range
    int isLexicographicallyGreater(long long l1, long long r1, long long l2, long long r2) {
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

    U64 hash(int x, int y) {  // hash of a[x..y] left to right
        powers(y - x + 1);
        return sub(P[y], x ? mul(P[x - 1], pw[y - x + 1]) : 0);
    }

    U64 hashRev(int x, int y) {  // hash of a[y], a[y-1], ..., a[x]
        powers(x);
        return mul(sub(RB[y], x ? RB[x - 1] : 0), pwi[x]);
    }

    U64 mul(U64 a, U64 b) const {
        __uint128_t c = (__uint128_t)a * b;
        if (mod != R::HP) return (U64)(c % mod);
        U64 r = (U64)(c & mod) + (U64)(c >> 61);  // (2^61 - 1: two shifts instead of a division)
        r = (r & mod) + (r >> 61);
        return r >= mod ? r - mod : r;
    }
    U64 add(U64 a, U64 b) const { return a + b >= mod ? a + b - mod : a + b; }
    U64 sub(U64 a, U64 b) const { return a >= b ? a - b : a + mod - b; }
    U64 power(U64 a, U64 e) const {
        U64 r = 1;
        for (; e; e >>= 1, a = mul(a, a)) if (e & 1) r = mul(r, a);
        return r;
    }
    void powers(size_t k) {  // pw and pwi with at least k + 1 entries
        while (pw.size() <= k) pw.push_back(mul(pw.back(), base)), pwi.push_back(mul(pwi.back(), baseInv));
    }

    U64 hval(T v) const {  // the hash of value v: v + the run's random offset (see RollingHashShared)
        long long r = (long long)v % (long long)mod;
        return add(r < 0 ? (U64)(r + (long long)mod) : (U64)r, R::offset % mod);
    }
};


int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m; cin >> n >> m;

    vector<string> strings(n);
    vector<DynamicBitset> bitsets;
    for (int i = 0; i < n; i++) {
        string s; cin >> s;
        strings[i] = s;
        DynamicBitset b(s);
        bitsets.push_back(b);
    }

   

    // n^2 + m solution
    if (n <= 1) {
        ll res = 0;
        for (int i = 0; i < n; i++) {
            auto& bs1 = bitsets[i];
            for (int j = i + 1; j < n; j++) {
                auto& bs2 = bitsets[j];
                DynamicBitset XOR = bs1 ^ bs2;
                int largest = XOR.maxIndexOfOne();
                if (largest == -1) {
                    continue;
                }
                int smallest = XOR.minIndexOfOne();
                int cnt = XOR.countOnes();
                if (largest - smallest + 1 == cnt) {
                    res += 1;
                }
            }
        }
        cout << res << '\n';
    } else {
        
        ll res = 0;

        hash_map<ll, int> mp; // maps hash -> count

        for (int i = 0; i < n; i++) {
            string& s = strings[i];
            vector<int> Arr1;
            for (auto x : s) {
                if (x == '1') {
                    Arr1.push_back(1);
                } else {
                    Arr1.push_back(0);
                }
            }
            RollingHashPalindrome hasher(Arr1);

            for (int l = 0; l < m; l++) {
                // invert l...r
                // vector<char>
                vector<int> Arr;
                
                RollingHashPalindrome hm(Arr);


                for (int r = l; r < m; r++) {
                    ll h1 = l > 0 ? hasher.rangeHash(0, l - 1) : 0;
                    ll hr = r + 1 <= m - 1 ? hasher.rangeHash(r + 1, m - 1) : 0;
                    hm.append(s[r]);
                    

                    ll HASH = h1 ^ hr ^ hm.hashAll();
                    res += mp[HASH];
                    mp[HASH]++;
                }
            }
        }

        cout << res << '\n';

    }
}