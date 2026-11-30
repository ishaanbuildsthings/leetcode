class Solution:
    def splitArray(self, nums: List[int]) -> int:
        @cache
        def inc(i):
            if i <= 0: return True
            return nums[i] > nums[i - 1] and inc(i - 1)
        @cache
        def dec(i):
            if i == len(nums) - 1: return True
            return nums[i] > nums[i + 1] and dec(i + 1)
        res = inf
        tot = sum(nums)
        left = 0
        for i in range(len(nums) - 1):
            left += nums[i]
            if inc(i) and dec(i + 1):
                res = min(res, abs((tot-left)-left))
        return res if res != inf else -1