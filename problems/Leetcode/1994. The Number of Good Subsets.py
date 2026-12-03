class Solution:
    def numberOfGoodSubsets(self, nums: List[int]) -> int:

        c = Counter(nums)
        lst = list(set(num for num in nums if num != 1))

        @cache
        def primeFactors(n):
            factors = {}
            divisor = 2
            while n > 1:
                while n % divisor == 0:
                    if divisor in factors:
                        factors[divisor] += 1
                    else:
                        factors[divisor] = 1
                    n //= divisor
                divisor += 1
            return factors


        # 2 3 5 7 11 13 17 19 23 29

        MOD = 10**9 + 7

        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
        primeToIdx = {
            primes[i] : i for i in range(len(primes))
        }

        @cache
        def dp(i, mask, nonOneTaken):
            if i == len(lst):
                return 1 if nonOneTaken else 0

            resThis = 0
            ifSkip = dp(i + 1, mask, nonOneTaken)
            resThis += ifSkip

            # if take
            facs = primeFactors(lst[i])
            newMask = mask
            for key in facs:
                if facs[key] > 1:
                    return resThis # can never take a number with a prime factor occuring multiple times
                idx = primeToIdx[key]
                prevBit = newMask >> idx & 1
                if prevBit:
                    return resThis
                newMask |= 1 << idx
            
            resThis += dp(i + 1, newMask, nonOneTaken or lst[i] != 1) * c[lst[i]]

            return resThis
            
        
        res = dp(0, 0, False)
        res *= (2**c[1])
        res %= MOD
        dp.cache_clear()
        return res
            
            