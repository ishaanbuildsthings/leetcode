class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        res = 2
        curr = 2
        for i in range(2, len(nums)):
            req = nums[i-1]+nums[i-2]
            if req == nums[i]:
                curr += 1
                res = max(res, curr)
            else:
                curr = 2

        return res