from sortedcontainers import SortedList

class Solution:
    def minThreshold(self, nums: List[int], k: int) -> int:

        # TODO, note cool segment tree on values solution, and also merge sort tree solution
        
        def numInversions(threshold):
            sl = SortedList(nums)
            inversions = 0
            for i in range(len(nums)):
                lost = nums[i]
                sl.remove(lost)
                # find the number of elements in the sl  that are < lost, and >= lost-x
                count = sl.bisect_right(lost - 1) - sl.bisect_left(lost-threshold)
                inversions += count
                if inversions >= k:
                    return inversions
            return inversions

        l = 0
        r = max(nums)
        res = None
        while l <= r:
            m = (r+l)//2
            if numInversions(m) >= k:
                res = m
                r = m - 1
            else:
                l = m + 1
        
        return res if res is not None else -1
