class Solution:
    def countGoodArrays(self, nums: list[int]) -> int:

        MOD = 10**9 + 7
        mx = max(nums)
        dp = [0] * (mx + 1)
        for v in range(1, nums[0] + 1):
            dp[v] = 1
        
        n = len(nums)
        for i in range(1, n):
            
            ndp = [0] * (mx + 1)
                
            v = nums[i]
            for nv in range(1, v + 1):

                tot = dp[nv-1] + dp[nv]
                if nv + 1 < len(dp):
                    tot += dp[nv+1]

                tot %= MOD

                ndp[nv] = tot

            dp = ndp

        return sum(dp) % MOD
                