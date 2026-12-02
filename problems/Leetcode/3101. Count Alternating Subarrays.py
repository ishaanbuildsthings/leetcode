class Solution:
    def countAlternatingSubarrays(self, nums: List[int]) -> int:
        res = size = 1
        for i in range(1, len(nums)):
            size = 1 if nums[i] == nums[i - 1] else size + 1
            res += size
        return res