class Solution:
    def uniquePaths(self, grid: List[List[int]]) -> int:
        h = len(grid)
        w = len(grid[0])
        MOD = 10**9 + 7
        
        @cache
        def dp(r, c, fromUp):
            if r < 0 or c < 0 or r >= h or c >= w:
                return 0
            if r == h - 1 and c == w - 1:
                return 1
            if grid[r][c] == 1:
                if fromUp:
                    return dp(r, c + 1, False)
                return dp(r + 1, c, True)

            down = dp(r + 1, c, True)
            right = dp(r, c + 1, False)
            return (down + right) % MOD

        ans = dp(0, 0, False)
        dp.cache_clear()
        return ans

        # 0 1 1
        # 1 1 0
            
            