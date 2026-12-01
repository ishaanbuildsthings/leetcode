class Solution:
    def numberOfRoutes(self, grid: List[str], d: int) -> int:
        MOD = 10**9 + 7
        HEIGHT = len(grid)
        WIDTH = len(grid[0])

        dist = math.isqrt((d**2) - 1)

        dp = [1 if grid[HEIGHT-1][c] == '.' else 0 for c in range(WIDTH)]
        ndp = [0] * WIDTH
        for c in range(WIDTH):
            if grid[HEIGHT-1][c] == '#':
                continue
            score = 0
            for i in range(max(0, c - d), min(WIDTH, c + d + 1)):
                if i == c:
                    continue
                score += grid[HEIGHT-1][i] == '.'
            ndp[c] = (score + dp[c]) % MOD
        
        dp = ndp

        for r in range(HEIGHT - 2, -1, -1):
            # compute prefix of below row
            pf = []
            curr = 0
            for v in dp:
                curr += v
                pf.append(curr)
                        
            # now compute ways to arrive at this row based on below cells
            ndp = [0] * WIDTH
            for c in range(WIDTH):
                if grid[r][c] == '#':
                    continue
                # we can reach this from c-dist to c+dist
                right = min(WIDTH - 1, c + dist)
                left = max(0, c - dist)
                nscore = pf[right] - (pf[left-1] if left else 0)
                ndp[c] = nscore % MOD
                dp = ndp
            
            pf = []
            curr = 0
            for v in dp:
                curr += v
                pf.append(curr)
            
            # now do a second pass with horizontal summing
            ndp = [0] * WIDTH
            for c in range(WIDTH):
                if grid[r][c] == '#':
                    continue
                right = min(WIDTH - 1, c + d)
                left = max(0, c - d)
                nscore = pf[right] - (pf[left-1] if left else 0)
                ndp[c] = nscore % MOD

            dp = ndp
            
            
        
        return sum(dp) % MOD
        


            