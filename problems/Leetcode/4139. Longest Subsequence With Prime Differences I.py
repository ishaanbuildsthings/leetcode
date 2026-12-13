# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/primes/Primes.py

# isPrime(97) -> True        isPrime(10**18 + 9) -> True        isPrime(561) -> False

from itertools import compress
from math import isqrt

# ============================================================== ONE BIG NUMBER (no setup, any x < 2^64)
_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)

# O(log x) -- True if x is prime; deterministic Miller-Rabin, exact for every x < 2^64
def isPrime(x):
    if x < 2:
        return False
    for p in _SMALL:
        if x % p == 0:
            return x == p
    d, s = x - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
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


class Solution:
    def longestGoodSubsequence(self, nums: list[int]) -> int:

        @cache
        def dp(i, prevI):
            if i == len(nums):
                return 0
            if prevI is None:
                take = dp(i + 1, i) + 1
                skip = dp(i + 1, None)
                return max(take, skip)
            skip = dp(i + 1, prevI)

            d = i - prevI
            p = isPrime(d)
            if not p:
                return skip
            take = 1 + dp(i + 1, i)
            return max(skip, take)

        return dp(0,None)
            