class Solution:
    def simulateArray(self, nums: list[int], k: int) -> list[int]:
        dp = nums[:]
        for _ in range(k):
            ndp = dp[:]
            for i in range(len(nums)):
                if i > 0 and dp[i] > dp[i-1]:
                    ndp[i] += 1
                if i < len(nums) - 1 and dp[i] <= dp[i+1]:
                    ndp[i] -= 1
            dp = ndp

        return dp
                