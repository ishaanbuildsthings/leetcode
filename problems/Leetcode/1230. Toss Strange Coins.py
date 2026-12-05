class Solution:
    def probabilityOfHeads(self, prob: List[float], target: int) -> float:
        @cache
        def dp(i, totalHeads):
            # early prune
            if totalHeads > target:
                return 0
            # early prune if we cannot get enough heads
            possibleHeadsLeft = len(prob) - i
            missingHeads = target - totalHeads
            if missingHeads > possibleHeadsLeft:
                return 0
            
            # base case
            if i == len(prob):
                return 1 if totalHeads == target else 0
            
            return (
                prob[i] * dp(i + 1, totalHeads + 1) + 
                (1 - prob[i]) * dp(i + 1, totalHeads)
            )
        
        return dp(0, 0)