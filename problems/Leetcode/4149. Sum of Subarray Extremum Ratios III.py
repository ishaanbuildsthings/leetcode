class Solution:
    def extremumRatioSum(self, nums: list[int]) -> int:

        res = 1
        streak = 1
        for i in range(1, len(nums)):
            v = nums[i]
            pv = nums[i-1]
            if v != pv:
                res += 1
                streak = 1
                continue

            res += (streak + 1)
            streak += 1

        return res