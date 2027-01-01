// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/primes/Primes.cpp
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using u64 = unsigned long long;

// @if isPrime
// isPrime(97) -> true        isPrime(1000000000000000009ULL) -> true        isPrime(561) -> false
// @endif
// @if primeFactorize
// primeFactorize(360) -> {{2, 3}, {3, 2}, {5, 1}}        primeFactorize(1) -> {}
// @endif
// @if allFactors
// allFactors(12) -> {1, 2, 4, 3, 6, 12}               // unsorted
// @endif
// @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes
// PrimeSieve sieve(1000000);                // build: O(N log(log N)); then x can be anything from 0 up to 1000000
// @endif
// @if sieveIsPrime
// sieve.isPrime(97) -> true                 // needs x <= N
// @endif
// @if sieveSmallestPrimeFactor
// sieve.smallestPrimeFactor(91) -> 7        // needs 2 <= x <= N
// @endif
// @if sieveFactorize
// sieve.primeFactorize(360) -> {{2, 3}, {3, 2}, {5, 1}}                     // needs 1 <= x <= N
// @endif
// @if sieveAllFactors
// sieve.allFactors(12) -> {1, 2, 4, 3, 6, 12}          // unsorted; needs 1 <= x <= N
// @endif
// @if sieveFactorizeUpToNSquared
// sieve.primeFactorizeUpToNSquared(999962000357) -> {{999979, 1}, {999983, 1}}    // needs 1 <= x <= N^2
// @endif
// @if sievePrimes
// sieve.primes -> {2, 3, 5, 7, ...}         // every prime <= N
// @endif
// @if divisorLists
// DivisorLists lists(1000000);              // build: O(N log(N)) time and memory
// for (int d : lists[12])  -> 1, 2, 3, 4, 6, 12        // sorted, a read-only view (no copy); needs 1 <= x <= N
// lists[12].size() -> 6        lists[12][2] -> 3
// @endif
// @if primesUpTo
// primesUpTo(20) -> {2, 3, 5, 7, 11, 13, 17, 19}
// @endif
// @if primesInRange
// primesInRange(1000000000000, 1000000000100) -> {1000000000039, 1000000000061, 1000000000063, 1000000000091}
// @endif
// @if countPrimes
// countPrimes(100) -> 25                    countPrimes(1000000000) -> 50847534
// @endif

// @if isPrime primeFactorize allFactors
// ============================================================== ONE BIG NUMBER (no setup, any x < 2^64)
// @endif
// @if isPrime primeFactorize allFactors
// multiplies mod an odd n without any division: numbers are kept in "Montgomery form", convert(a) = a * 2^64 mod n
struct Montgomery {
    u64 n, inverse, square, one, minusOne;
    explicit Montgomery(u64 n) : n(n), inverse(n) {
        for (int i = 0; i < 5; i++) inverse *= 2 - n * inverse;  // n * inverse = 1 mod 2^64
        square = -(__uint128_t)n % n;
        one = mul(1, square), minusOne = n - one;
    }
    u64 mul(u64 a, u64 b) const {
        __uint128_t product = (__uint128_t)a * b;
        u64 high = product >> 64, low = (__uint128_t)((u64)product * inverse) * n >> 64;
        return high >= low ? high - low : high - low + n;
    }
    u64 convert(u64 a) const { return mul(a % n, square); }
};

// O(log x) -- true if x is prime; deterministic Miller-Rabin, exact for every x < 2^64
bool isPrime(u64 x) {
    if (x < 2) return false;
    for (u64 p : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37})
        if (x % p == 0) return x == p;
    if (x < 41 * 41) return true;
    Montgomery mont(x);
    int s = __builtin_ctzll(x - 1);
    u64 d = (x - 1) >> s;
    auto passes = [&](u64 a) {
        if (a % x == 0) return true;
        u64 y = mont.one, base = mont.convert(a);
        for (u64 e = d; e; e >>= 1, base = mont.mul(base, base))
            if (e & 1) y = mont.mul(y, base);
        if (y == mont.one || y == mont.minusOne) return true;
        for (int i = 1; i < s; i++) {
            y = mont.mul(y, y);
            if (y == mont.minusOne) return true;
        }
        return false;
    };
    if (x < 4759123141ULL) return passes(2) && passes(7) && passes(61);  // enough for every x this small
    for (u64 a : {2ULL, 325ULL, 9375ULL, 28178ULL, 450775ULL, 9780504ULL, 1795265022ULL})
        if (!passes(a)) return false;
    return true;
}

// @endif
// @if primeFactorize allFactors
u64 pollardRho(u64 n) {
    // a non-trivial factor of the composite n (randomized; Brent's version: one gcd per 128 steps)
    if (n % 2 == 0) return 2;
    static mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());
    Montgomery mont(n);
    while (true) {
        u64 c = rng() % (n - 1) + 1, y = rng() % n, x = y, saved = y, product = mont.one, d = 1;
        auto f = [&](u64 a) {
            a = mont.mul(a, a);
            return a >= n - c ? a - (n - c) : a + c;
        };
        for (ll size = 1; d == 1; size *= 2) {
            x = y;
            for (ll i = 0; i < size; i++) y = f(y);
            for (ll done = 0; done < size && d == 1; done += 128) {
                saved = y;
                for (ll i = min(128LL, size - done); i > 0; i--) {
                    y = f(y);
                    product = mont.mul(product, x > y ? x - y : y - x);
                }
                d = gcd(product, n);
            }
        }
        if (d == n) {  // both factors fell into the same batch: redo it one step at a time
            do {
                saved = f(saved);
                d = gcd(x > saved ? x - saved : saved - x, n);
            } while (d == 1);
        }
        if (d != n) return d;
    }
}

// about x^(1/4) expected (randomized) -- {{prime, exponent}, ...} sorted by prime, for any 1 <= x < 2^64
vector<pair<u64, int>> primeFactorize(u64 x) {
    if (x < 1) throw invalid_argument("primeFactorize: needs x >= 1");
    vector<u64> found;
    for (u64 p : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37})
        while (x % p == 0) x /= p, found.push_back(p);
    vector<u64> stack;
    if (x > 1) stack.push_back(x);
    while (!stack.empty()) {
        u64 m = stack.back();
        stack.pop_back();
        if (isPrime(m)) {
            found.push_back(m);
        } else {
            u64 d = pollardRho(m);
            stack.push_back(d), stack.push_back(m / d);
        }
    }
    sort(found.begin(), found.end());
    vector<pair<u64, int>> res;
    for (u64 p : found) {
        if (!res.empty() && res.back().first == p) res.back().second++;
        else res.push_back({p, 1});
    }
    return res;
}

// @endif
// @if allFactors
// primeFactorize cost + D (D = number of divisors) -- every positive divisor of x, UNSORTED (sort it yourself if you
// need an order, D log D)
vector<u64> allFactors(u64 x) {
    vector<u64> res = {1};
    for (auto [p, e] : primeFactorize(x)) {
        int size = res.size();
        u64 power = 1;
        for (int k = 1; k <= e; k++) {
            power *= p;
            for (int i = 0; i < size; i++) res.push_back(res[i] * power);
        }
    }
    return res;
}

// @endif
// @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes
// ============================================================== MANY SMALL NUMBERS (sieve once up to N)
// @endif
// @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes
struct PrimeSieve {
    int n;
    vector<int> spf;     // spf[x] = smallest prime factor of x (0 for x < 2)
    vector<int> primes;  // every prime <= N, increasing

    // O(N log(log N)), memory about 4N bytes -- sieves every number from 0 up to N, one cache-sized block at a time
    // (N = 10^8 takes ~0.35s)
    explicit PrimeSieve(int n) : n(n), spf(n + 1, 0) {
        if (n < 2) return;
        vector<ll> base, next;  // odd primes up to sqrt(N), and the next odd multiple of each still to mark
        vector<char> crossed;
        for (ll p = 3; p * p <= n; p += 2) {
            if (crossed.empty()) crossed.assign((int)sqrtl(n) + 2, 0);
            if (crossed[p]) continue;
            base.push_back(p), next.push_back(p * p);
            for (ll j = p * p; j < (ll)crossed.size(); j += 2 * p) crossed[j] = 1;
        }
        primes.reserve(n / max(1.0, log((double)n) - 1.1) + 10);
        primes.push_back(2);
        const int BLOCK = 1 << 14;
        size_t active = 0;
        for (ll lo = 0; lo <= n; lo += BLOCK) {
            ll hi = min<ll>(n, lo + BLOCK - 1);
            for (ll i = lo; i <= hi; i++) spf[i] = i % 2 ? i : 2;
            if (lo == 0) spf[0] = spf[1] = 0;
            while (active < base.size() && next[active] <= hi) active++;
            for (size_t k = active; k-- > 0;) {  // big primes first, so the smallest one writes last
                ll p = base[k], j = next[k];
                for (; j <= hi; j += 2 * p) spf[j] = p;
                next[k] = j;
            }
            for (ll i = lo + 1; i <= hi; i += 2)
                if (spf[i] == i) primes.push_back(i);
        }
    }

    // @if sieveIsPrime
    // O(1) -- true if x is prime; needs 0 <= x <= N
    bool isPrime(int x) const { return x >= 2 && spf[x] == x; }

    // @endif
    // @if sieveSmallestPrimeFactor
    // O(1) -- the smallest prime dividing x; needs 2 <= x <= N, else invalid_argument
    int smallestPrimeFactor(int x) const {
        if (x < 2) throw invalid_argument("smallestPrimeFactor: needs x >= 2");
        return spf[x];
    }

    // @endif
    // @if sieveFactorize sieveFactorizeUpToNSquared
    // O(log x) -- {{prime, exponent}, ...} sorted by prime; needs 1 <= x <= N
    vector<pair<ll, int>> primeFactorize(ll x) const {
        vector<pair<ll, int>> res;
        while (x > 1) {
            int p = spf[x], e = 0;
            while (x % p == 0) x /= p, e++;
            res.push_back({p, e});
        }
        return res;
    }

    // @endif
    // @if sieveAllFactors
    // O(log x + D) (D = number of divisors) -- every positive divisor of x, UNSORTED; needs 1 <= x <= N
    vector<ll> allFactors(ll x) const {
        vector<ll> res = {1};
        int rest = x;  // (int division is faster)
        while (rest > 1) {
            int p = spf[rest], size = res.size(), from = 0;
            do {  // the last `size` divisors, each times one more p
                rest /= p;
                for (int i = 0; i < size; i++) res.push_back(res[from + i] * p);
                from += size;
            } while (rest % p == 0);
        }
        return res;
    }

    // @endif
    // @if sieveFactorizeUpToNSquared
    // O(number of primes <= sqrt(x)) -- like primeFactorize, but x can go up to N^2: trial division by the sieved
    // primes; whatever is left after the primes up to sqrt(x) is 1 or a single prime above sqrt(x)
    vector<pair<ll, int>> primeFactorizeUpToNSquared(ll x) const {
        if (x <= n) return primeFactorize(x);
        if (x > (ll)n * n) throw invalid_argument("primeFactorizeUpToNSquared: needs x <= N^2");
        vector<pair<ll, int>> res;
        for (int p : primes) {
            if ((ll)p * p > x) break;
            if (x % p == 0) {
                int e = 0;
                while (x % p == 0) x /= p, e++;
                res.push_back({p, e});
                if (x <= n) {  // small enough for the table now
                    for (auto factor : primeFactorize(x)) res.push_back(factor);
                    return res;
                }
            }
        }
        if (x > 1) res.push_back({x, 1});
        return res;
    }
    // @endif
};

// @endif
// @if divisorLists
// ============================================================== EVERY NUMBER'S DIVISORS AT ONCE
// O(N log(N)) time, memory about 4 * N * ln(N) bytes (N = 2 * 10^6: ~0.1s, ~120 MB) -- the sorted divisors of every
// number from 1 up to N, all in one flat array. Each pair d * partner = x is found once, from its smaller side: d goes
// in from the left of x's slice, partner from the right
struct DivisorLists {
    // one number's divisors, increasing; points into the DivisorLists, so it's only valid while that is alive
    struct View {
        const int *first, *last;
        const int* begin() const { return first; }
        const int* end() const { return last; }
        int size() const { return last - first; }
        int operator[](int i) const { return first[i]; }
    };
    vector<int> start;       // x's divisors are flat[start[x]] ... flat[start[x + 1] - 1]
    unique_ptr<int[]> flat;  // (not a vector: that would fill it with zeros first)

    explicit DivisorLists(int n) : start(n + 2) {
        ll total = 0;
        for (int x = 1; x <= n; x++) total += n / x;
        if (total > INT_MAX) throw invalid_argument("DivisorLists: N is too big (over 2^31 divisors in total)");
        flat.reset(new int[total]);
        const int BLOCK = 4096;  // numbers handled at a time, so the work stays in cache
        vector<int> left(BLOCK), right(BLOCK);  // the next free spot at each end of a number's slice
        int used = 0, root = 0;
        for (int lo = 0; lo <= n; lo += BLOCK) {
            int size = min(BLOCK, n + 1 - lo);
            while ((root + 1) * (root + 1) < lo + size) root++;
            fill(left.begin(), left.end(), 0);
            for (int d = 1; d <= root; d++) {  // count each number's divisors
                int i = max(d * d, (lo + d - 1) / d * d) - lo;
                if (lo + i == d * d && i < size) left[i]--;  // d * d: a pair of equal divisors counts once
                for (; i < size; i += d) left[i] += 2;
            }
            for (int i = 0; i < size; i++) {
                int count = left[i];
                start[lo + i] = left[i] = used;
                used += count;
                right[i] = used - 1;
            }
            for (int d = 1; d <= root; d++) {
                int first = max(d * d, (lo + d - 1) / d * d), partner = first / d;
                for (int i = first - lo; i < size; i += d) {
                    flat[left[i]++] = d;
                    flat[right[i]--] = partner++;
                }
            }
        }
        start[n + 1] = used;
    }

    // O(1) -- a view of x's divisors, increasing; needs 1 <= x <= N
    View operator[](int x) const { return {flat.get() + start[x], flat.get() + start[x + 1]}; }
};

// @endif
// @if primesUpTo primesInRange countPrimes
// ============================================================== LISTING AND COUNTING PRIMES
// @endif
// @if primesUpTo
// O(N log(log N)) time, O(sqrt(N)) extra memory besides the result -- every prime <= N, increasing, for
// N up to 2^31 - 1. A segmented sieve over the odd numbers, one cache-sized block at a time: 10^9 takes ~0.6s, and its
// 50,847,534 primes take ~200 MB
vector<int> primesUpTo(ll n) {
    vector<int> res;
    if (n < 2) return res;
    if (n > INT_MAX) throw invalid_argument("primesUpTo: needs N <= 2^31 - 1");
    res.reserve(n / max(1.0, log((double)n) - 1.1) + 10);
    for (int p : {2, 3, 5, 7, 11, 13})
        if (p <= n) res.push_back(p);
    ll r = sqrtl(n);
    while (r * r > n) r--;
    while ((r + 1) * (r + 1) <= n) r++;
    // the odd number 2i + 1 sits at index i
    vector<char> small(r + 1, 1);
    vector<ll> base, next;  // sieving primes above 13, and the index of the next odd multiple of each to cross off
    for (ll i = 3; i <= r; i += 2)
        if (small[i]) {
            if (i > 13) base.push_back(i), next.push_back(i * i / 2);
            for (ll j = i * i; j <= r; j += 2 * i) small[j] = 0;
        }
    const ll count = (n + 1) / 2, SIZE = min(1LL << 15, count);  // odd numbers in total, and per block
    // multiples of 3, 5, 7, 11, 13 repeat every 15015 indices: cross them off once here, then copy
    const int CYCLE = 3 * 5 * 7 * 11 * 13;
    vector<char> pattern(SIZE < count ? SIZE + CYCLE : SIZE, 1), block(SIZE + 8);
    for (int p : {3, 5, 7, 11, 13})
        for (size_t i = p / 2; i < pattern.size(); i += p) pattern[i] = 0;
    for (ll lo = 0; lo < count; lo += SIZE) {
        ll size = min(SIZE, count - lo);
        copy_n(pattern.begin() + lo % CYCLE, size, block.begin());
        if (lo == 0) block[0] = 0;
        for (size_t k = 0; k < base.size() && base[k] * base[k] / 2 < lo + size; k++) {
            ll i = next[k] - lo;
            for (; i < size; i += base[k]) block[i] = 0;
            next[k] = lo + i;
        }
        fill(block.begin() + size, block.end(), 0);
        for (ll i = 0; i < size; i += 8) {  // 8 flags at a time: most are 0
            u64 word;
            memcpy(&word, &block[i], 8);
            for (; word; word &= word - 1) res.push_back(2 * (lo + i + __builtin_ctzll(word) / 8) + 1);
        }
    }
    return res;
}

// @endif
// @if primesInRange
// O((hi - lo) log(log hi) + sqrt(hi)) -- every prime p with lo <= p <= hi, increasing. A segmented
// sieve: it crosses off multiples of the primes up to sqrt(hi) inside just that window, so hi can be ~10^12 as long as
// hi - lo is about 10^7 or less
vector<ll> primesInRange(ll lo, ll hi) {
    lo = max(lo, 2LL);
    if (lo > hi) return {};
    ll r = sqrtl(hi);
    while (r * r > hi) r--;
    while ((r + 1) * (r + 1) <= hi) r++;
    vector<ll> res;
    if (lo == 2) res.push_back(2);
    // only odd numbers: 2i + 1 sits at index i
    ll first = lo / 2, count = (hi + 1) / 2 - first;
    vector<char> small(r / 2 + 1, 1);
    vector<ll> base, next;  // odd sieving primes, and the index (from first) of the next odd multiple of each
    for (ll p = 3; p <= r; p += 2) {
        if (!small[p / 2]) continue;
        for (ll j = p * p / 2; j <= r / 2; j += p) small[j] = 0;
        ll times = max(p, (lo + p - 1) / p) | 1;
        if (p * times <= hi) base.push_back(p), next.push_back(p * times / 2 - first);
    }
    const ll SIZE = max(1LL, min(1LL << 17, count));  // odd numbers per block
    vector<char> block(SIZE + 8);
    for (ll from = 0; from < count; from += SIZE) {
        ll size = min(SIZE, count - from);
        fill(block.begin(), block.begin() + size, 1);
        fill(block.begin() + size, block.end(), 0);
        for (size_t k = 0; k < base.size(); k++) {
            ll i = next[k] - from;
            for (; i < size; i += base[k]) block[i] = 0;
            next[k] = from + i;
        }
        for (ll i = 0; i < size; i += 8) {  // 8 flags at a time: most are 0
            u64 word;
            memcpy(&word, &block[i], 8);
            for (; word; word &= word - 1) res.push_back(2 * (first + from + i + __builtin_ctzll(word) / 8) + 1);
        }
    }
    return res;
}

// @endif
// @if countPrimes
// O(n^(3/4)) time, O(sqrt(n)) memory (Lucy_Hedgehog, over odd numbers with no small factor left) -- how many primes are
// <= n, without listing them; n = 10^12 takes ~0.1s, 10^13 ~0.4s
ll countPrimes(ll n) {
    if (n < 3) return n == 2;
    ll r = sqrtl(n);
    while (r * r > n) r--;
    while ((r + 1) * (r + 1) <= n) r++;
    // dividing doubles is faster, and exact while n < 2^53
    bool small = n < (1LL << 53);
    auto divide = [&](ll a, ll b) -> ll { return small ? (ll)((double)a / b) : a / b; };
    // counts are of odd numbers > 1 not yet crossed off: up to 2i + 1 at lowCount[i], up to n / rough[k] at
    // highCount[k]
    int size = (r + 1) / 2, used = 0;  // used = odd primes crossed off so far
    vector<int> lowCount(size), rough(size);
    vector<ll> highCount(size);
    for (int i = 0; i < size; i++) {
        lowCount[i] = i, rough[i] = 2 * i + 1;
        highCount[i] = (n / rough[i] - 1) / 2;
    }
    vector<char> crossed(r + 1);
    for (ll p = 3; p * p * p * p <= n; p += 2) {
        if (crossed[p]) continue;
        crossed[p] = 1;
        for (ll i = p * p; i <= r; i += 2 * p) crossed[i] = 1;
        int kept = 0;
        for (int k = 0; k < size; k++) {
            if (crossed[rough[k]]) continue;
            ll d = rough[k] * p;
            ll lost = d <= r ? highCount[lowCount[d / 2] - used] : lowCount[(divide(n, d) - 1) / 2];
            highCount[kept] = highCount[k] - lost + used;
            rough[kept++] = rough[k];
        }
        size = kept;
        ll i = (r - 1) / 2;
        for (ll times = (r / p - 1) | 1; times >= p; times -= 2) {
            int lost = lowCount[times / 2] - used;
            for (ll end = times * p / 2; i >= end; i--) lowCount[i] -= lost;
        }
        used++;
    }
    // what's left uncrossed has at most two prime factors: take away the ones that are a product of two
    ll res = highCount[0] + (ll)(size + 2 * (used - 1)) * (size - 1) / 2;
    for (int k = 1; k < size; k++) res -= highCount[k];
    for (int k = 1; k < size; k++) {
        ll rest = n / rough[k];
        int end = lowCount[(rest / rough[k] - 1) / 2] - used;
        if (end <= k) break;
        for (int j = k + 1; j <= end; j++) res += lowCount[(divide(rest, rough[j]) - 1) / 2];
        res -= (ll)(end - k) * (used + k - 1);
    }
    return res + 1;
}
// @endif
