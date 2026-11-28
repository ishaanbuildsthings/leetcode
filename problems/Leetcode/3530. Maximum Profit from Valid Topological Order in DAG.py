class Solution:
    def maxProfit(self, n: int, edges: List[List[int]], score: List[int]) -> int:
        pre = [0] * n # maps each node to a bitmask of required predecessors
        g = [[] for _ in range(n)]
        for a, b in edges:
            g[a].append(b)
            pre[b] |= (1 << a)
        fmask = (1 << n) - 1

        @cache
        def dp(mask):
            if mask == fmask:
                return 0
            res = 0
            for node in range(n):
                if mask & (1 << node): continue
                if pre[node] & mask != pre[node]: continue
                res = max(res, (score[node] * (mask.bit_count() + 1)) + dp(mask | (1 << node)))
            return res
        
        return dp(0)