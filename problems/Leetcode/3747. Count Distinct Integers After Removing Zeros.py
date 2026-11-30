class Solution:
    def countDistinct(self, n: int) -> int:

        s = str(n)

        @cache
        def dp(i, tight, started):
            if i == len(s):
                return 1 if started else 0
            up = int(s[i]) if tight else 9
            totHere = 0
            for nxt in range(up + 1):
                nt = tight and (nxt == up)
                if not started:
                    totHere += dp(i + 1, nt, started or nxt != 0)
                else:
                    if nxt == 0:
                        continue
                    totHere += dp(i+1,nt,True)
            return totHere

        lt = dp(0, True, False)
        dp.cache_clear()
        return lt
        # print(f'{lt=}')
        # return n - lt