class Solution:
    def minCost(self, n: int) -> int:
        @cache
        def dp(num):
            if num == 1:
                return 0
            best = inf
            for a in range(1, num):
                b = num - a
                cost = a * b
                best = min(best, cost + dp(a) + dp(b))
            return best

        ans = dp(n)
        dp.cache_clear()
        return ans
                