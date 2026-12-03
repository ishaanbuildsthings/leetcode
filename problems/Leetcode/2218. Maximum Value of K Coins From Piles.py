fmax = lambda x, y: x if x > y else y
class Solution:
    def maxValueOfCoins(self, piles: List[List[int]], k: int) -> int:
        @cache
        def dp(i, taken):
            if i == len(piles):
                return 0
            res = 0
            currTot = 0
            for takeHereAndGoNext in range(len(piles[i]) + 1):
                if takeHereAndGoNext > 0:
                    currTot += piles[i][takeHereAndGoNext - 1]
                if taken + takeHereAndGoNext > k:
                    break
                res = fmax(res, currTot + dp(i + 1, taken + takeHereAndGoNext))

                
            return res
        
        return dp(0,0)