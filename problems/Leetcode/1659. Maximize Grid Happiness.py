class Solution:
    def getMaxGridHappiness(self, m: int, n: int, introvertsCount: int, extrovertsCount: int) -> int:
        
        # 0 = NONE
        # 1 = INTRA
        # 2 = EXTRA

        pow3 = [1]
        for x in range(20):
            pow3.append(pow3[-1] * 3)

        def readTrit(mask, i):
            mask //= pow3[i]
            return mask % 3
        
        # shift left and clear out top bits
        def shiftLeft(mask, shifts):
            return (mask * pow3[shifts]) % pow3[n]
        


        @cache
        def dp(r, c, last5TritMask, extraLeft, intraLeft):
            if r == m:
                return 0
            
            nextR = r
            nextC = c + 1
            if nextC == n:
                nextC = 0
                nextR += 1
            
            # if skip
            res = dp(nextR, nextC, shiftLeft(last5TritMask, 1), extraLeft, intraLeft)

            if extraLeft:
                ifExtra = 40 + dp(nextR, nextC, shiftLeft(last5TritMask, 1) + 2, extraLeft - 1, intraLeft)
                if c != 0:
                    onLeft = readTrit(last5TritMask, 0)
                    if onLeft == 2:
                        ifExtra += 40
                    elif onLeft == 1:
                        ifExtra -= 10
                if r != 0:
                    above = readTrit(last5TritMask, n - 1)
                    if above == 2:
                        ifExtra += 40
                    elif above == 1:
                        ifExtra -= 10
                
                res = max(res, ifExtra)
            
            if intraLeft:
                ifIntra = 120 + dp(nextR, nextC, shiftLeft(last5TritMask, 1) + 1, extraLeft, intraLeft - 1)
                if c != 0:
                    onLeft = readTrit(last5TritMask, 0)
                    if onLeft == 2:
                        ifIntra -= 10
                    elif onLeft == 1:
                        ifIntra -= 60
                if r != 0:
                    above = readTrit(last5TritMask, n - 1)
                    if above == 2:
                        ifIntra -= 10
                    elif above == 1:
                        ifIntra -= 60
                
                res = max(res, ifIntra)
            
            return res
        
        return dp(0, 0, 0, extrovertsCount, introvertsCount)