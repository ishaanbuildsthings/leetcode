class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        nums = [x for x in nums if x]
        if len(nums) < 2:
            return 0
        nums.sort()
        big2 = nums[-1] * nums[-2]
        res = big2 * 10**5
        res = max(res, -res)

        small2 = nums[0] * nums[1]
        res = max(res, small2 * 10**5)
        res = max(res, -res)

        ends = nums[0] * nums[-1]
        res = max(res, ends * 10**5, ends * -1 * 10**5)
        return res