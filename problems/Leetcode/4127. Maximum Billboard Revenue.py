class Solution:
    def maxRevenue(self, positions: list[int], revenue: list[int], gap: int, boost: int) -> int:

        n = len(positions)

        # for each city, if i build here, whats the closest J i can build at
        nxt = [n] * n
        nxt2 = [n] * n
        for i, pos in enumerate(positions):
            l = i + 1
            r = n - 1
            resI = None
            while l <= r:
                m = (l + r) // 2
                if positions[m] - pos >= gap:
                    resI = m
                    r = m - 1
                else:
                    l = m + 1
            if resI is not None:
                nxt[i] = resI

            l = i + 1
            r = n - 1
            resI = None
            while l <= r:
                m = (l + r) // 2
                if positions[m] - pos >= 2 * gap:
                    resI = m
                    r = m - 1
                else:
                    l = m + 1
            if resI is not None:
                nxt2[i] = resI

        # print(f'{nxt=} {nxt2=}')

        prev = [-1] * n
        prev2 = [-1] * n # biggest J < i where we build at i
        for i, pos in enumerate(positions):
            l = 0
            r = i - 1
            resI = None
            while l <= r:
                m = (l + r) // 2
                if positions[m] + gap <= pos:
                    resI = m
                    l = m + 1
                else:
                    r = m - 1
            if resI is not None:
                prev[i] = resI

            l = 0
            r = i - 1
            resI = None
            while l <= r:
                m = (l + r) // 2
                if positions[m] + (2 * gap) <= pos:
                    resI = m
                    l = m + 1
                else:
                    r = m - 1
            if resI is not None:
                prev2[i] = resI

            
        # print(f'{prev=} {prev2=}')

        # most where i can build at i
        @cache
        def suff(i):
            if i == n:
                return 0

            ifBuild = revenue[i] + suff(nxt[i])
            ifSkip = suff(i + 1)
            return max(ifBuild, ifSkip)

        @cache
        def pref(i):
            if i == -1:
                return 0
            ifSkip = pref(i - 1)
            ifBuild = revenue[i] + pref(prev[i])
            return max(ifSkip, ifBuild)

        res = 0

        # with boost
        for i, pos in enumerate(positions):
            boostScore = boost * revenue[i]
            RIGHT = suff(nxt2[i])
            LEFT = pref(prev2[i])
            res = max(res, boostScore + RIGHT + LEFT)

        noBoost = suff(0)
        res = max(res, noBoost)

        pref.cache_clear()
        suff.cache_clear()

        return res
            

        # ans = dp(0, False)
        # dp.cache_clear()
        # return res

            

            

            
            