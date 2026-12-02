class Solution:
    def maxScore(self, n: int, k: int, stayScore: List[List[int]], travelScore: List[List[int]]) -> int:
        @cache
        def dp(i, curr):
            if i == k:
                return 0
            
            stay = stayScore[i][curr] + dp(i + 1, curr)
            resMove = 0
            for adj in range(n):
                if adj == curr:
                    continue
                move = travelScore[curr][adj] + dp(i + 1, adj)
                resMove = max(resMove, move)
            return max(stay, resMove)
        
        a = max(dp(0,i) for i in range(n))
        dp.cache_clear()
        return a