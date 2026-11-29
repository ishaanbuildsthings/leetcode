class Solution:
    def minimumCost(self, nums: List[int]) -> int:
        @cache
        def dp(i, finished):
            if i == len(nums):
                if finished == 2:
                    return 0
                return inf
            
            if i > 0 and finished < 2:
                ifFinishPrev = nums[i] + dp(i + 1, finished + 1)
                ifCont = dp(i + 1, finished)
                return min(ifFinishPrev, ifCont)
            elif i == 0:
                return nums[i] + dp(i + 1, 0)
            if finished == 2:
                return dp(i + 1, finished)
        
        return dp(0,0)
