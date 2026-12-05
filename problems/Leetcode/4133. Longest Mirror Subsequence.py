class Solution:
    def longestMirrorSubsequence(self, nums: list[int]) -> int:
        @cache
        def dp(l, r, surplus):
            if l == r:
                return 1 if not surplus else -inf
            if l > r:
                return 0 if not surplus else -inf
            skipLeft = dp(l + 1, r, surplus)
            skipRight = dp(l, r - 1, surplus)
            takeBoth = dp(l + 1, r - 1, surplus + nums[l] - nums[r]) + 2
            return max(skipLeft, skipRight, takeBoth)
        
        return dp(0, len(nums) - 1, 0)