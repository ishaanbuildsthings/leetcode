class Solution:
    def climbStairs(self, n: int, costs: List[int]) -> int:
        @cache
        def dp(i):
            if i == n:
                return 0
            res = costs[i] + 1 + dp(i + 1) # one
            if i + 2 <= n:
                two = costs[i + 1] + 4 + dp(i + 2)
                res = min(res, two)
            if i + 3 <= n:
                three = costs[i + 2] + 9 + dp(i + 3)
                res = min(res, three)
            return res

        ans = dp(0)
        dp.cache_clear()
        return ans
            