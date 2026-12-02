class Solution:
    def countWinningSequences(self, s: str) -> int:
        @cache
        def dp(i, bobSurplus, bobPrev):
            # base case
            if i == len(s):
                return 1 if bobSurplus > 0 else 0
            resHere = 0
            alice = s[i]
            

            if 'F' != bobPrev:
                if alice == 'W':
                    resHere += dp(i + 1, bobSurplus - 1, 'F') # BOB LOSE
                elif alice == 'F':
                    resHere += dp(i + 1, bobSurplus, 'F') # DRAW BOB
                else:
                    resHere += dp(i + 1, bobSurplus + 1, 'F') # BOB WIN
            if 'W' != bobPrev:
                if alice == 'W':
                    resHere += dp(i + 1, bobSurplus, 'W') # DRAW BOB
                elif alice == 'F':
                    resHere += dp(i + 1, bobSurplus + 1, 'W') # BOB WIN
                else:
                    resHere += dp(i + 1, bobSurplus - 1, 'W') # BOB LOSE
            if 'E' != bobPrev:
                if alice == 'W':
                    resHere += dp(i + 1, bobSurplus + 1, 'E') # BOB WIN
                elif alice == 'F':
                    resHere += dp(i + 1, bobSurplus - 1, 'E') # BOB LOSE
                else:
                    resHere += dp(i + 1, bobSurplus, 'E') # DRAW BOB
            return resHere % (10**9 + 7)
        r = dp(0, 0, None)
        dp.cache_clear()
        return r % (10**9 + 7)