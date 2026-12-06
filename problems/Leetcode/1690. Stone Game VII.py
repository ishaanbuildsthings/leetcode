class Solution:
    def stoneGameVII(self, stones: List[int]) -> int:
        pf = []
        curr = 0
        for s in stones:
            curr += s
            pf.append(curr)

        def query(l, r):
            return (pf[r] - pf[l - 1]) if l else pf[r]

        # biggest surplus alice can have over bob
        @cache
        def dp(l, r, isA):
            if l == r:
                return 0
            
            takeLeft = dp(l + 1, r, not isA) + (
                query(l + 1, r) if isA else -1 * query(l + 1, r)
            )
            takeRight = dp(l, r - 1, not isA) + (
                query(l, r - 1) if isA else -1 * query(l, r - 1)
            )
            return max(takeLeft, takeRight) if isA else min(takeLeft, takeRight)
        
        a = dp(0, len(stones) - 1, True)
        dp.cache_clear()
        return a