# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/ModCalc.py

# calc = ModCalc()                  # mod 10**9 + 7
# calc = ModCalc(mod=998244353)     # your own mod (the ops marked "mod must be prime" need a prime)
# calc.nChooseKWithMod(5, 2) -> 10
# calc.waysToPutIdenticalItemsIntoDistinctBucketsWithMod(3, 2, allowEmptyBuckets=True)   -> 4
# calc.waysToPutIdenticalItemsIntoDistinctBucketsWithMod(3, 2, allowEmptyBuckets=False)  -> 2
# GROWS LAZILY: no size to pick. The constructor builds nothing; the factorial tables grow inside the calls you make
# (doubling), so every call just works and later calls, or later test cases sharing one instance, reuse what's built.
# Each op below says which of its arguments makes the tables grow; growing costs O(the largest such value) in total.

class ModCalc:
    # O(1) -- the ops that divide (marked "mod must be prime") get inverses from Fermat's little theorem
    def __init__(self, mod=10**9 + 7):
        self.mod = mod
        self.fact = [1]  # fact[x] = x! % mod
        self.invFact = [1]  # invFact[x] = 1 / x! % mod (0 from x = mod on: no inverse there)

    def _grow(self, x):
        # afterwards the tables cover 0..x (at least doubling, so each value is built once over the instance's life)
        old = len(self.fact)
        if x < old:
            return
        size = max(x + 1, 2 * old)
        mod, fact, invFact = self.mod, self.fact, self.invFact
        for i in range(old, size):
            fact.append(fact[-1] * i % mod)
        invFact.extend([0] * (size - old))
        top = min(size - 1, mod - 1)
        if top >= old:
            invFact[top] = pow(fact[top], mod - 2, mod)
            for i in range(top, old, -1):
                invFact[i - 1] = invFact[i] * i % mod

    # O(1) amortized, lazily grows the factorial tables when called with a bigger x than before (see the top) -- x! %
    # mod (0 once x >= mod)
    def getFactorialWithMod(self, x):
        if x >= self.mod:
            return 0
        self._grow(x)
        return self.fact[x]

    # O(1) amortized, lazily grows the factorial tables when called with a bigger n (k doesn't matter) than before (see
    # the top); O(log n) once n >= mod (Lucas) -- ways to choose k of n distinct items, order ignored;
    # 0 if k < 0 or k > n; mod must be prime
    def nChooseKWithMod(self, n, k):
        if k < 0 or k > n:
            return 0
        if n >= self.mod:
            return self.nChooseKWithMod(n % self.mod, k % self.mod) * self.nChooseKWithMod(n // self.mod,
                k // self.mod) % self.mod
        self._grow(n)
        return self.fact[n] * self.invFact[k] % self.mod * self.invFact[n - k] % self.mod

    # O(1) amortized, lazily grows the factorial tables when called with a bigger items + buckets than before (see the
    # top) -- identical items into distinct buckets (stars and bars); allowEmptyBuckets (required, no default): may a
    # bucket stay empty; mod must be prime
    def waysToPutIdenticalItemsIntoDistinctBucketsWithMod(self, items, buckets, allowEmptyBuckets: bool):
        if buckets == 0:
            return 1 % self.mod if items == 0 else 0
        if allowEmptyBuckets:
            return self.nChooseKWithMod(items + buckets - 1, buckets - 1)
        return self.nChooseKWithMod(items - 1, buckets - 1)

    # O(log items) with allowEmptyBuckets, else O(buckets * log items) (that also lazily grows the factorial tables
    # when called with a bigger buckets than before, already inside this cost) -- distinct items into distinct buckets;
    # allowEmptyBuckets (required, no default): may a bucket stay empty (then it's buckets^items and works for any mod;
    # otherwise mod must be prime)
    def waysToPutDistinctItemsIntoDistinctBucketsWithMod(self, items, buckets, allowEmptyBuckets: bool):
        if allowEmptyBuckets:
            return pow(buckets, items, self.mod)
        total = 0  # inclusion-exclusion over the buckets left empty
        for empty in range(buckets + 1):
            term = self.nChooseKWithMod(buckets, empty) * pow(buckets - empty, items, self.mod) % self.mod
            total += -term if empty % 2 else term
        return total % self.mod


MAX_N = 3 * (10**5)
MOD = 998244353
calc = ModCalc(mod=MOD)
t = int(input())

DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

from collections import defaultdict
import random
import itertools


def score(s):
    pieces = []
    piece = []
    for i, v in enumerate(s):
        if not piece:
            piece.append(v)
            continue
        if piece[-1] == v:
            piece.append(v)
            continue
        pieces.append(piece)
        piece = [v]
    pieces.append(piece)
    return len(pieces)

def gen(size, valRange):
    test = []
    for _ in range(size):
        randomV = random.randint(1, valRange)
        test.append(randomV)
    return test

def brute(arr):
    res = 0
    for p in itertools.permutations(arr):
        res += score(p)
    return res


# print(brute([4, 2, 3, 3]))

def solve():
    debug('-------------')
    n = int(input())
    A = list(map(int, input().split()))
    debug(f'{A=}')

    weight = (calc.getFactorialWithMod(n) * n) % MOD
    # initial weight assuming everything is separate
    # debug(f'initial weight assuming everything is separate, n!*n: {weight=}')

    frq = defaultdict(int)
    for i, v in enumerate(A):
        v = str(v)
        frq[v] += 1
    
    res = 0

    for stringNumber, countOfStringNumber in frq.items():

        for runs in range(1, countOfStringNumber + 1):
            otherTermCount = n - countOfStringNumber
            # 3, n! for remaining value types


            inners = runs - 1
            if inners > otherTermCount:
                continue

            debug('---')
            debug(f'considering # of runs: {runs}')
            # 1, how many groups is it split into: (1, 11, 1) -> 3 weight/groups
            WEIGHT = runs

            # how many other terms there are
            
            WAYS_TO_FILL_REMAINING_VALUES = calc.getFactorialWithMod(otherTermCount)

            # 4, just n! for this number type
            ONE_COMBOS = calc.getFactorialWithMod(countOfStringNumber)

            debug(f'{WAYS_TO_FILL_REMAINING_VALUES=}')
            debug(f'{ONE_COMBOS=}')
            debug(f'{WEIGHT=}')


            innerGaps = countOfStringNumber - 1
            slots = otherTermCount
            
            # how many ways to pick runs-1 inner gaps?
            pickedInnerGaps = runs - 1
            debug(f'picked inner gaps: {pickedInnerGaps}')
            # NUMBER OF STRUCTURES
            STRUCTURES = calc.nChooseKWithMod(innerGaps, pickedInnerGaps)
            debug(f'{STRUCTURES=}, structures with this many runs')


            totalGaps = pickedInnerGaps + 2 # including outer gaps
            allEmpties = otherTermCount
            debug(f'total gaps: {totalGaps}')
            debug(f'{allEmpties=}')
            # distribute all empties to the total gaps, at least 1 per
            sources = allEmpties - pickedInnerGaps
            debug(f'sources: {sources}')

            ways = calc.waysToPutIdenticalItemsIntoDistinctBucketsWithMod(sources, totalGaps, True) * STRUCTURES
            debug(f'ways to distribute empties to support structures: {ways}')

            # WAYS = STRUCTURES * ways
            WAYS = ways

            scoring = (WEIGHT * WAYS_TO_FILL_REMAINING_VALUES * ONE_COMBOS * WAYS) % MOD
            debug(f'{scoring=}')






            res += scoring

            res %= MOD
    
    print(res % MOD)
    return res % MOD


# NUM_TESTS = 100
# for i in range(NUM_TESTS):
#     test = gen(4, 4)
#     if brute(test) != solve(test):
#         print('----')
#         print(f'brute score: {brute(test)}')
#         print(f'solve score: {solve(test)}')
#         print('FAIL')
#         print(test)

for _ in range(t):
    solve()




# 4
# 3
# 1 2 1
# 4
# 5 5 5 5
# 4
# 1 2 3 1
# 4
# 1 1 1 4



# 14
# 24
# 84
# 60