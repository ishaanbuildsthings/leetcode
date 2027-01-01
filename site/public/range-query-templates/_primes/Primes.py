# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/primes/Primes.py

# @if isPrime
# isPrime(97) -> True        isPrime(10**18 + 9) -> True        isPrime(561) -> False
# @endif
# @if primeFactorize
# primeFactorize(360) -> [(2, 3), (3, 2), (5, 1)]        primeFactorize(1) -> []
# @endif
# @if allFactors
# allFactors(12) -> [1, 2, 4, 3, 6, 12]               # unsorted
# @endif
# @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes
# sieve = PrimeSieve(10**6)                  # build: O(N log(log N)); then x can be anything from 0 up to 10**6
# @endif
# @if sieveIsPrime
# sieve.isPrime(97) -> True                  # needs x <= N
# @endif
# @if sieveSmallestPrimeFactor
# sieve.smallestPrimeFactor(91) -> 7         # needs 2 <= x <= N
# @endif
# @if sieveFactorize
# sieve.primeFactorize(360) -> [(2, 3), (3, 2), (5, 1)]                  # needs 1 <= x <= N
# @endif
# @if sieveAllFactors
# sieve.allFactors(12) -> [1, 2, 4, 3, 6, 12]          # unsorted; needs 1 <= x <= N
# @endif
# @if sieveFactorizeUpToNSquared
# sieve.primeFactorizeUpToNSquared(999962000357) -> [(999979, 1), (999983, 1)]    # needs 1 <= x <= N^2
# @endif
# @if sievePrimes
# sieve.primes -> [2, 3, 5, 7, ...]          # every prime <= N
# @endif
# @if divisorLists
# lists = DivisorLists(10**6)                # build: O(N log(N)) time and memory
# lists[12] -> array of 1, 2, 3, 4, 6, 12    # sorted, a copy; needs 1 <= x <= N
# @endif
# @if primesUpTo
# primesUpTo(20) -> [2, 3, 5, 7, 11, 13, 17, 19]
# @endif
# @if primesInRange
# primesInRange(10**12, 10**12 + 100) -> [1000000000039, 1000000000061, 1000000000063, 1000000000091]
# @endif
# @if countPrimes
# countPrimes(100) -> 25                     countPrimes(10**9) -> 50847534
# @endif

# @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes primesUpTo primesInRange
from itertools import compress
# @endif
from math import isqrt
# @if primeFactorize allFactors
import random
from math import gcd
# @endif
# @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes divisorLists
from array import array
# @endif

# @if isPrime primeFactorize allFactors
# ============================================================== ONE BIG NUMBER (no setup, any x < 2^64)
# @endif
# @if isPrime primeFactorize allFactors
_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


# O(log x) -- True if x is prime; deterministic Miller-Rabin, exact for every x < 2^64
def isPrime(x):
    if x < 2:
        return False
    for p in _SMALL:
        if x % p == 0:
            return x == p
    if x < 41 * 41:
        return True
    d, s = x - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    # (2, 3, 5, 7 are enough for every x below 3215031751)
    for a in (2, 3, 5, 7) if x < 3215031751 else (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % x == 0:
            continue
        y = pow(a, d, x)
        if y == 1 or y == x - 1:
            continue
        for _ in range(s - 1):
            y = y * y % x
            if y == x - 1:
                break
        else:
            return False
    return True


# @endif
# @if primeFactorize allFactors
def _pollardRho(n):
    # a non-trivial factor of the composite n (randomized; Brent's version: one gcd per 64 steps)
    if n % 2 == 0:
        return 2
    root = isqrt(n)
    if root * root == n:
        return root
    while True:
        c = random.randrange(1, n)
        y = random.randrange(0, n)
        d = product = size = 1
        while d == 1:
            x = y
            for _ in range(size):
                y = (y * y + c) % n
            done = 0
            while done < size and d == 1:
                saved = y
                for _ in range(min(64, size - done)):
                    y = (y * y + c) % n
                    product = product * abs(x - y) % n
                d = gcd(product, n)
                done += 64
            size *= 2
        if d == n:  # both factors fell into the same batch: redo it one step at a time
            d = 1
            while d == 1:
                saved = (saved * saved + c) % n
                d = gcd(abs(x - saved), n)
        if d != n:
            return d


# about x^(1/4) expected (randomized) -- [(prime, exponent), ...] sorted by prime, for any 1 <= x < 2^64
def primeFactorize(x):
    if x < 1:
        raise ValueError(f"primeFactorize: needs x >= 1, got {x}")
    counts = {}
    for p in _SMALL:
        while x % p == 0:
            x //= p
            counts[p] = counts.get(p, 0) + 1
    stack = [x] if x > 1 else []
    while stack:
        m = stack.pop()
        if isPrime(m):
            counts[m] = counts.get(m, 0) + 1
        else:
            d = _pollardRho(m)
            stack += [d, m // d]
    return sorted(counts.items())


# @endif
# @if allFactors
# primeFactorize cost + D (D = number of divisors) -- every positive divisor of x, UNSORTED (sort it yourself if you
# need an order, D log D)
def allFactors(x):
    res = [1]
    for p, e in primeFactorize(x):
        size, power = len(res), 1
        for _ in range(e):
            power *= p
            res += [res[i] * power for i in range(size)]
    return res


# @endif
# @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes
# ============================================================== MANY SMALL NUMBERS (sieve once up to N)
# @endif
# @if sieveIsPrime sieveSmallestPrimeFactor sieveFactorize sieveFactorizeUpToNSquared sieveAllFactors sievePrimes
class PrimeSieve:
    # O(N log(log N)), memory about 5N bytes plus the primes -- sieves every number from 0 up to N (Python: N = 10^7
    # takes ~0.3s)
    def __init__(self, n):
        self.n = n
        flags = bytearray([1]) * ((n + 1) // 2)  # only odd numbers: 2i + 1 sits at index i
        flags[:1] = b"\x00"[: len(flags)]
        base = []  # odd primes up to sqrt(N)
        for p in range(3, isqrt(n) + 1, 2):
            if flags[p // 2]:
                base.append(p)
                flags[p * p // 2 :: p] = bytes(len(range(p * p // 2, len(flags), p)))
        self.primes = [2] if n >= 2 else []  # every prime <= N, increasing
        self.primes.extend(compress(range(1, n + 1, 2), flags))
        # @if sieveIsPrime
        self._isPrime = bytearray(n + 1)  # one flag for every number (N more bytes)
        self._isPrime[1::2] = flags
        self._isPrime[2:3] = b"\x01"[: len(self._isPrime[2:3])]
        # @endif
        # spf[x] = smallest prime factor of x: going from big primes to small, the smallest one writes last
        spf = array("i", range(n + 1))
        for p in reversed(base):
            spf[p * p :: 2 * p] = array("i", [p]) * len(range(p * p, n + 1, 2 * p))
        spf[4::2] = array("i", [2]) * len(range(4, n + 1, 2))
        self._spf = spf

    # @if sieveIsPrime
    # O(1) -- True if x is prime; needs 0 <= x <= N
    def isPrime(self, x):
        return self._isPrime[x] == 1

    # @endif
    # @if sieveSmallestPrimeFactor
    # O(1) -- the smallest prime dividing x; needs 2 <= x <= N
    def smallestPrimeFactor(self, x):
        if x < 2:
            raise ValueError(f"smallestPrimeFactor: needs x >= 2, got {x}")
        return self._spf[x]

    # @endif
    # @if sieveFactorize sieveFactorizeUpToNSquared
    # O(log x) -- [(prime, exponent), ...] sorted by prime; needs 1 <= x <= N
    def primeFactorize(self, x):
        spf = self._spf
        res = []
        while x > 1:
            p = spf[x]
            e = 0
            while x % p == 0:
                x //= p
                e += 1
            res.append((p, e))
        return res

    # @endif
    # @if sieveAllFactors
    # O(log x + D) (D = number of divisors) -- every positive divisor of x, UNSORTED; needs 1 <= x <= N
    def allFactors(self, x):
        spf = self._spf
        res = [1]
        while x > 1:
            p = spf[x]
            size = len(res)
            start = 0
            while x % p == 0:  # the last `size` divisors, each times one more p
                x //= p
                for i in range(start, start + size):
                    res.append(res[i] * p)
                start += size
        return res

    # @endif
    # @if sieveFactorizeUpToNSquared
    # O(number of primes <= sqrt(x)) -- like primeFactorize, but x can go up to N^2: trial division by the sieved
    # primes; whatever is left after the primes up to sqrt(x) is 1 or a single prime above sqrt(x)
    def primeFactorizeUpToNSquared(self, x):
        if x <= self.n:
            return self.primeFactorize(x)
        if x > self.n * self.n:
            raise ValueError(f"primeFactorizeUpToNSquared: needs x <= N^2 = {self.n * self.n}, got {x}")
        res = []
        for p in self.primes:
            if p * p > x:
                break
            if x % p == 0:
                e = 0
                while x % p == 0:
                    x //= p
                    e += 1
                res.append((p, e))
                if x <= self.n:  # small enough for the table now
                    return res + self.primeFactorize(x)
        if x > 1:
            res.append((x, 1))
        return res
    # @endif


# @endif
# @if divisorLists
# ============================================================== EVERY NUMBER'S DIVISORS AT ONCE
# O(N log(N)) time, memory about 4 * N * ln(N) bytes (PyPy: N = 2 * 10^6 takes ~0.15s, ~120 MB) -- the sorted divisors
# of every number from 1 up to N, all in one flat array. Each pair d * partner = x is found once, from its smaller side:
# d goes in from the left of x's slice, partner from the right
class DivisorLists:
    def __init__(self, n):
        total = 0
        for x in range(1, n + 1):
            total += n // x
        start = array("i", [0]) * (n + 2)  # x's divisors are flat[start[x] : start[x + 1]]
        flat = array("i", [0]) * total
        BLOCK = 1 << 14  # numbers handled at a time, so the work stays in cache
        left = array("i", [0]) * BLOCK  # the next free spot at each end of a number's slice
        right = array("i", [0]) * BLOCK
        used = 0
        for lo in range(0, n + 1, BLOCK):
            size = min(BLOCK, n + 1 - lo)
            root = isqrt(lo + size - 1)
            for i in range(size):
                left[i] = 0
            for d in range(1, root + 1):  # count each number's divisors
                first = d * d
                if first >= lo:
                    left[first - lo] -= 1  # a pair of equal divisors counts once
                else:
                    first = (lo + d - 1) // d * d
                for i in range(first - lo, size, d):
                    left[i] += 2
            for i in range(size):
                count = left[i]
                start[lo + i] = left[i] = used
                used += count
                right[i] = used - 1
            for d in range(1, root + 1):
                first = d * d
                if first < lo:
                    first = (lo + d - 1) // d * d
                partner = first // d
                for i in range(first - lo, size, d):
                    spot = left[i]
                    flat[spot] = d
                    left[i] = spot + 1
                    spot = right[i]
                    flat[spot] = partner
                    right[i] = spot - 1
                    partner += 1
        start[n + 1] = used
        self._start = start
        self._flat = flat

    # O(D) (D = number of divisors) -- a copy of x's divisors, increasing; needs 1 <= x <= N
    def __getitem__(self, x):
        return self._flat[self._start[x] : self._start[x + 1]]


# @endif
# @if primesUpTo primesInRange countPrimes
# ============================================================== LISTING AND COUNTING PRIMES
# @endif
# @if primesUpTo
# O(N log(log N)), memory about N / 2 bytes plus the list -- every prime <= N, increasing (Python: N = 10^8
# takes ~1.2s)
def primesUpTo(n):
    if n < 2:
        return []
    flags = bytearray([1]) * ((n + 1) // 2)  # only odd numbers: 2i + 1 sits at index i
    flags[0] = 0
    for p in range(3, isqrt(n) + 1, 2):
        if flags[p // 2]:
            flags[p * p // 2 :: p] = bytes(len(range(p * p // 2, len(flags), p)))
    res = [2]
    res.extend(compress(range(1, n + 1, 2), flags))
    return res


# @endif
# @if primesInRange
# O((hi - lo) log(log hi) + sqrt(hi)) -- every prime p with lo <= p <= hi, increasing. A segmented
# sieve: it crosses off multiples of the primes up to sqrt(hi) inside just that window, so hi can be ~10^12 as long as
# hi - lo is about 10^7 or less
def primesInRange(lo, hi):
    lo = max(lo, 2)
    if lo > hi:
        return []
    res = [2] if lo == 2 else []
    # only odd numbers: small[i] is for 2i + 1, block[i] for lo + 2i
    lo |= 1
    r = isqrt(hi)
    small = bytearray([1]) * (r // 2 + 1)
    block = bytearray([1]) * len(range(lo, hi + 1, 2))
    for p in range(3, r + 1, 2):
        if small[p // 2]:
            small[p * p // 2 :: p] = bytes(len(range(p * p // 2, len(small), p)))
            start = (max(p, (lo + p - 1) // p) | 1) * p
            block[(start - lo) // 2 :: p] = bytes(len(range(start, hi + 1, 2 * p)))
    res.extend(compress(range(lo, hi + 1, 2), block))
    return res


# @endif
# @if countPrimes
# O(n^(3/4)) time, O(sqrt(n)) memory (Lucy_Hedgehog, over odd numbers with no small factor left) -- how many primes are
# <= n, without listing them (Python: n = 10^10 takes ~0.4s, 10^11 ~2s; the C++ version does 10^13 in ~0.4s)
def countPrimes(n):
    if n < 3:
        return int(n == 2)
    r = isqrt(n)
    # counts are of odd numbers > 1 not yet crossed off: up to 2i + 1 at lowCount[i], up to n // rough[k] at
    # highCount[k]
    size = (r + 1) // 2
    used = 0  # odd primes crossed off so far
    lowCount = list(range(size))
    rough = list(range(1, 2 * size, 2))
    highCount = [(n // x - 1) // 2 for x in rough]
    crossed = bytearray(r + 1)
    p = 3
    while p**4 <= n:
        if not crossed[p]:
            crossed[p] = 1
            for i in range(p * p, r + 1, 2 * p):
                crossed[i] = 1
            kept = 0
            for k in range(size):
                x = rough[k]
                if crossed[x]:
                    continue
                d = x * p
                lost = highCount[lowCount[d // 2] - used] if d <= r else lowCount[(n // d - 1) // 2]
                highCount[kept] = highCount[k] - lost + used
                rough[kept] = x
                kept += 1
            size = kept
            i = (r - 1) // 2
            for times in range((r // p - 1) | 1, p - 1, -2):
                lost = lowCount[times // 2] - used
                end = times * p // 2
                while i >= end:
                    lowCount[i] -= lost
                    i -= 1
            used += 1
        p += 2
    # what's left uncrossed has at most two prime factors: take away the ones that are a product of two
    res = highCount[0] + (size + 2 * (used - 1)) * (size - 1) // 2
    for k in range(1, size):
        res -= highCount[k]
    for k in range(1, size):
        rest = n // rough[k]
        end = lowCount[(rest // rough[k] - 1) // 2] - used
        if end <= k:
            break
        for j in range(k + 1, end + 1):
            res += lowCount[(rest // rough[j] - 1) // 2]
        res -= (end - k) * (used + k - 1)
    return res + 1
# @endif
