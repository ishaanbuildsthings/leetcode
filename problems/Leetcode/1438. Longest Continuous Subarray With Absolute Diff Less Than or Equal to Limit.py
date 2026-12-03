class Solution:
    def longestSubarray(self, nums, limit):
        sl = SortedList()
        l = r = res = 0
        n = len(nums)
        while r < n:
            gain = nums[r]
            sl.add(gain)
            while sl and sl[-1] - sl[0] > limit:
                lost = nums[l]
                sl.remove(lost)
                l += 1
            res = max(res, r - l + 1)
            r += 1
        return res