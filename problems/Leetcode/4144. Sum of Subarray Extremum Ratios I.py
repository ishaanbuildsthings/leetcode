class Solution:
    def extremumRatioSum(self, nums: list[int]) -> float:
        res = 0
        for l in range(len(nums)):
            mx = nums[l]
            mn = nums[l]
            for r in range(l, len(nums)):
                mx = max(mx,nums[r])
                mn = min(mn,nums[r])
                res += mx / mn
        return res