# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/BIT-hash-palindrome-deque/template.py
# @operations: append appendLeft getAll hashAll hashAllReversed isLexicographicallyGreater isPalindrome longestCommonPrefix longestPalCenteredAtI longestPalCenteredAtIPlusOne pointAdd pointAssign pointChmax pointChmin pointGet pop popLeft rangeHash rangeHashReversed rangesEqual size
# @data-structure-type: BIT
# @letters: same
# @complexities:
#   append: log(N) amortized
#   appendLeft: log(N) amortized
#   getAll: N
#   hashAll: 1
#   hashAllReversed: 1
#   isPalindrome: log(N)
#   pointAdd: log(N)
#   pointAssign: log(N)
#   pointChmax: log(N)
#   pointChmin: log(N)
#   pointGet: 1
#   pop: log(N)
#   popLeft: log(N)
#   rangeHash: log(N)
#   rangeHashReversed: log(N)
#   rangesEqual: log(N)
#   size: 1
#   longestPalCenteredAtI: log^2(N)
#   longestPalCenteredAtIPlusOne: log^2(N)
#   longestCommonPrefix: log^2(N)
#   isLexicographicallyGreater: log^2(N)
#   build: N
# @memory:
#   layout: none
#   node: vals[2*N] F[2*N] G[2*N]
#   tags: none
#   other: none
#   note: a Fenwick tree of (code(a[k]) + offset) * base^-k gives a[l..r]'s hash as a prefix difference times base^r; a second one of (code(a[k]) + offset) * base^k gives the reversed hash; running totals keep hashAll O(1); the window sits mid-array in a tree up to twice the most it has held (+16), rebuilt around the middle in O(N) when an append finds its end full, so pushes are O(log N) amortized

# Range forward and reversed hashes with point updates, on Fenwick trees: each position holds its value times a power of
# the base, so a range's hash is a prefix difference scaled by one power (O(log N)); pointGet and hashAll are O(1). The
# window also grows and shrinks at both ends: it sits mid-array, rebuilt around the middle when an end runs out of room
# (amortized away).
# Values are numbers or single characters (then they hash by their code). All indices 0-based, ranges inclusive.
# Hashes: polynomial, mod a prime (2^61 - 1 unless you pass one), with a base and a value offset drawn at random once
# per run and shared by every structure in it (the rolling hash deques included), so hashes compare across structures; a
# base and mod passed to the constructor are that structure's own.
#
# Usage:
#     arr = [3, 1, 4, 1, 5]
#     t1 = FenwickHash(arr)                              # the defaults: negatives, large numbers, chars, the run's
#     random base
#     t0 = FenwickHash()                                 # or start empty
#     t2 = FenwickHash(arr, hashBase=base)               # your base, mod 2^61 - 1
#     t3 = FenwickHash(arr, hashMod=mod)                 # the run's random base, your mod
#     t4 = FenwickHash(arr, hashBase=base, hashMod=mod)  # both
#     s = FenwickHash("abacaba")                         # a string works too (values are its characters)
#     t1.pointAssign(2, 1)                               # a = [3, 1, 1, 1, 5]
#     t1.rangesEqual(1, 2, 2, 3)                         # True: [1, 1] == [1, 1]
#     s.isPalindrome(0, 6)                               # True: "abacaba"
#     t1.appendLeft(9)                                   # a = [9, 3, 1, 1, 1, 5]
#     t1.pop()                                           # 5; a = [9, 3, 1, 1, 1]
import random


_HP = (1 << 61) - 1  # the default mod: a prime
# the run's random base, drawn once when the program starts: no test can be built against it, and every structure in the
# run hashes with it, so their hashes compare (two of these templates pasted into one file share this one variable)
_HB = random.randrange(1 << 40, _HP - 1)
# the run's random value offset: a value v hashes as v + _HO (not v + 1: then -1 would hash as 0, and a 0 in front of a
# range vanishes, so [-1, 5] and [5] would hash alike); shared the same way, so hashes still compare
_HO = random.randrange(1, _HP)


class FenwickHash:
    # O(N) -- arr: the initial array (a list of ints, negatives included, or a string / list of single characters), or
    # left out to start empty. Hashing just works with the defaults: any values, negatives and characters, with the
    # run's random base (shared by every structure of the run, so their hashes compare) and the prime mod 2^61 - 1. Set
    # hashBase / hashMod only to match something else: then the mod must be a prime and the base in [2, mod - 2]
    def __init__(self, arr=(), hashBase=None, hashMod=None):
        self.mod = _HP if hashMod is None else hashMod
        self.base = (_HB if hashBase is None else hashBase) % self.mod
        self.inv = pow(self.base, self.mod - 2, self.mod)
        self._code = self._firstCode  # (characters hash by their code, numbers as they are: the first value decides)
        vals = list(arr)
        cap = 2 * len(vals) + 16
        self._build(vals, cap, (cap - len(vals)) // 2)

    # O(1) -- the current length of the array
    def size(self):
        return self.n

    # O(N) -- the whole array as a list
    def getAll(self):
        return self.vals[self.off:self.off + self.n]

    # O(1) -- a[i]; needs 0 <= i < size(), else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.size():
            raise IndexError(f"pointGet: needs 0 <= i < size(), got i = {i}, n = {self.size()}")
        return self.vals[self.off + i]

    # O(log N) -- a[i] = v; needs 0 <= i < size(), else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.size():
            raise IndexError(f"pointAssign: needs 0 <= i < size(), got i = {i}, n = {self.size()}")
        self._set(self.off + i, v)

    # O(log N) -- a[i] += v; needs 0 <= i < size(), else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.size():
            raise IndexError(f"pointAdd: needs 0 <= i < size(), got i = {i}, n = {self.size()}")
        p = self.off + i
        self._set(p, self.vals[p] + v)

    # O(log N) -- a[i] = max(a[i], v); needs 0 <= i < size(), else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.size():
            raise IndexError(f"pointChmax: needs 0 <= i < size(), got i = {i}, n = {self.size()}")
        p = self.off + i
        if v > self.vals[p]:
            self._set(p, v)

    # O(log N) -- a[i] = min(a[i], v); needs 0 <= i < size(), else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.size():
            raise IndexError(f"pointChmin: needs 0 <= i < size(), got i = {i}, n = {self.size()}")
        p = self.off + i
        if v < self.vals[p]:
            self._set(p, v)

    # O(log N) -- hash of a[l..r] read left to right (mod 2^61 - 1, random base): equal ranges hash equal; needs
    # 0 <= l <= r < size(), else IndexError
    def rangeHash(self, l, r):
        if not 0 <= l <= r < self.size():
            raise IndexError(f"rangeHash: needs 0 <= l <= r < size(), got l = {l}, r = {r}, n = {self.size()}")
        pl, pr = self.off + l, self.off + r
        return (self._pre(self.F, pr + 1) - self._pre(self.F, pl)) * pow(self.base, pr, self.mod) % self.mod

    # O(log N) -- are a[l1..r1] and a[l2..r2] equal (by hash); needs
    # 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else IndexError
    def rangesEqual(self, l1, r1, l2, r2):
        if not (0 <= l1 <= r1 < self.size() and 0 <= l2 <= r2 < self.size()):
            raise IndexError(f"rangesEqual: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), got "
                             f"l1 = {l1}, r1 = {r1}, l2 = {l2}, r2 = {r2}, n = {self.size()}")
        return r1 - l1 == r2 - l2 and self.rangeHash(l1, r1) == self.rangeHash(l2, r2)

    # O(1) -- hash of the whole array (rangeHash(0, n - 1); 0 when empty)
    def hashAll(self):
        return self.totF * self.bEnd % self.mod * self.inv % self.mod

    # O(log N) -- hash of a[l..r] read right to left: rangeHashReversed(l, r) == rangeHash of the reversed values;
    # needs 0 <= l <= r < size(), else IndexError
    def rangeHashReversed(self, l, r):
        if not 0 <= l <= r < self.size():
            raise IndexError(f"rangeHashReversed: needs 0 <= l <= r < size(), got l = {l}, r = {r}, n = {self.size()}")
        pl, pr = self.off + l, self.off + r
        return (self._pre(self.G, pr + 1) - self._pre(self.G, pl)) * pow(self.inv, pl, self.mod) % self.mod

    # O(1) -- hash of the whole array read right to left (0 when empty)
    def hashAllReversed(self):
        return self.totG * self.invOff % self.mod

    # O(log N) -- is a[l..r] a palindrome (its two hashes agree); needs 0 <= l <= r < size(), else IndexError
    def isPalindrome(self, l, r):
        if not 0 <= l <= r < self.size():
            raise IndexError(f"isPalindrome: needs 0 <= l <= r < size(), got l = {l}, r = {r}, n = {self.size()}")
        return self.rangeHash(l, r) == self.rangeHashReversed(l, r)

    # O(log N) amortized -- append v at the right end
    def append(self, v):
        if self.off + self.n == self.cap:
            self._recenter()
        self._set(self.off + self.n, v)
        self.n += 1
        self.bEnd = self.bEnd * self.base % self.mod

    # O(log N) amortized -- insert v at the left end (it becomes a[0]; every index shifts up by 1)
    def appendLeft(self, v):
        if self.off == 0:
            self._recenter()
        self.off -= 1
        self.n += 1
        self.invOff = self.invOff * self.base % self.mod
        self._set(self.off, v)

    # O(log N) -- remove the last value and return it; needs size() >= 1, else raises IndexError
    def pop(self):
        if self.n < 1:
            raise IndexError("pop: needs size() >= 1")
        p = self.off + self.n - 1
        v = self.vals[p]
        self._clear(p)
        self.n -= 1
        self.bEnd = self.bEnd * self.inv % self.mod
        return v

    # O(log N) -- remove a[0] and return it (every index shifts down by 1); needs size() >= 1, else raises IndexError
    def popLeft(self):
        if self.n < 1:
            raise IndexError("popLeft: needs size() >= 1")
        p = self.off
        v = self.vals[p]
        self._clear(p)
        self.off += 1
        self.n -= 1
        self.invOff = self.invOff * self.inv % self.mod
        return v

    # O(log^2(N)) -- (l, r) of the longest odd palindrome a[l..r] centred on a[i] (at least (i, i)): a binary search on
    # its radius, log N calls of isPalindrome; needs 0 <= i < n, else raises IndexError
    def longestPalCenteredAtI(self, i):
        n = self.size()
        if not 0 <= i < n:
            raise IndexError(f"longestPalCenteredAtI: needs 0 <= i < n, got i = {i}, n = {n}")
        lo, hi = 0, min(i, n - 1 - i)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.isPalindrome(i - mid, i + mid):
                lo = mid
            else:
                hi = mid - 1
        return i - lo, i + lo

    # O(log^2(N)) -- (l, r) of the longest even palindrome a[l..r] centred between a[i] and a[i+1]; (i + 1, i), the
    # empty
    # range, when there is none (so also for i = n - 1): a binary search on its radius, log N calls of isPalindrome;
    # needs 0 <= i < n, else raises IndexError
    def longestPalCenteredAtIPlusOne(self, i):
        n = self.size()
        if not 0 <= i < n:
            raise IndexError(f"longestPalCenteredAtIPlusOne: needs 0 <= i < n, got i = {i}, n = {n}")
        lo, hi = 0, min(i + 1, n - 1 - i)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.isPalindrome(i - mid + 1, i + mid):
                lo = mid
            else:
                hi = mid - 1
        return i - lo + 1, i + lo

    # O(log^2(N)) -- how many values match going right from a[i] and a[j]: the largest k with
    # a[i..i+k-1] == a[j..j+k-1] (0 when a[i] != a[j]; i == j gives n - i): a binary search on k, log N calls of
    # rangesEqual; needs 0 <= i < n and 0 <= j < n, else raises IndexError
    def longestCommonPrefix(self, i, j):
        n = self.size()
        if not (0 <= i < n and 0 <= j < n):
            raise IndexError(f"longestCommonPrefix: needs 0 <= i < n and 0 <= j < n, got i = {i}, j = {j}, n = {n}")
        lo, hi = 0, n - max(i, j)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.rangesEqual(i, i + mid - 1, j, j + mid - 1):
                lo = mid
            else:
                hi = mid - 1
        return lo

    # O(log^2(N)) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are
    # equal, -1 if it is smaller (a proper prefix is the smaller one), not a bool: a binary search for the first
    # difference (log N calls of rangesEqual), then pointGet on both sides of it; needs
    # 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), else IndexError
    def isLexicographicallyGreater(self, l1, r1, l2, r2):
        if not (0 <= l1 <= r1 < self.size() and 0 <= l2 <= r2 < self.size()):
            raise IndexError(
                f"isLexicographicallyGreater: needs 0 <= l1 <= r1 < size() and 0 <= l2 <= r2 < size(), got "
                             f"l1 = {l1}, r1 = {r1}, l2 = {l2}, r2 = {r2}, n = {self.size()}")
        len1, len2 = r1 - l1 + 1, r2 - l2 + 1
        shorter = min(len1, len2)
        lo, hi = 0, shorter
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.rangesEqual(l1, l1 + mid - 1, l2, l2 + mid - 1):
                lo = mid
            else:
                hi = mid - 1
        if lo == shorter:
            return (len1 > len2) - (len1 < len2)
        return 1 if self.pointGet(l1 + lo) > self.pointGet(l2 + lo) else -1

    # ---- internals ----

    def _build(self, vals, cap, off):  # vals at positions off.., in a tree of cap slots, O(cap)
        mod, base, inv = self.mod, self.base, self.inv
        n = self.n = len(vals)
        self.cap, self.off = cap, off
        self.vals = [None] * off + vals + [None] * (cap - off - n)
        F = self.F = [0] * (cap + 1)  # F: Fenwick over (code(a[k]) + offset) * base^-p, p = k's slot
        G = self.G = [0] * (cap + 1)  # G: Fenwick over (code(a[k]) + offset) * base^p
        wi = pow(inv, off, mod)
        wb = pow(base, off, mod)
        totF = totG = 0
        for k, v in enumerate(vals):
            c = (self._code(v) + _HO) % mod
            F[off + k + 1] = x = c * wi % mod
            totF += x
            wi = wi * inv % mod
            G[off + k + 1] = x = c * wb % mod
            totG += x
            wb = wb * base % mod
        for i in range(1, cap + 1):  # (the linear Fenwick build: each node hands its sum to its parent)
            j = i + (i & -i)
            if j <= cap:
                F[j] = (F[j] + F[i]) % mod
                G[j] = (G[j] + G[i]) % mod
        self.totF = totF % mod
        self.totG = totG % mod
        self.bEnd = pow(base, off + n, mod)  # base^(one past the last slot): hashAll's scale, times base^-1
        self.invOff = pow(inv, off, mod)  # base^-(the first slot): hashAllReversed's scale

    def _recenter(self):  # an end is full: the window, mid-array in a tree twice its size (+16), O(N)
        vals = self.getAll()
        cap = 2 * len(vals) + 16
        self._build(vals, cap, (cap - len(vals)) // 2)

    def _clear(self, p):  # slot p back to empty (it hashes as nothing)
        self._addAt(p, -((self._code(self.vals[p]) + _HO) % self.mod))
        self.vals[p] = None

    def _set(self, p, v):  # slot p holds v
        old = self.vals[p]
        d = (self._code(v) + _HO) % self.mod - (0 if old is None else (self._code(old) + _HO) % self.mod)
        self.vals[p] = v
        if d:
            self._addAt(p, d)

    def _addAt(self, p, d):  # slot p's code + offset goes up by d
        mod = self.mod
        x = d * pow(self.inv, p, mod) % mod
        self.totF = (self.totF + x) % mod
        y = d * pow(self.base, p, mod) % mod
        self.totG = (self.totG + y) % mod
        F, G = self.F, self.G
        i, cap = p + 1, self.cap
        while i <= cap:
            F[i] = (F[i] + x) % mod
            G[i] = (G[i] + y) % mod
            i += i & -i

    def _pre(self, T, i):  # sum of the first i slots
        s = 0
        while i:
            s += T[i]
            i &= i - 1
        return s % self.mod

    def _firstCode(self, v):  # the first value decides how values hash (so starting empty works): characters by code
        self._code = ord if isinstance(v, str) else int
        return self._code(v)
