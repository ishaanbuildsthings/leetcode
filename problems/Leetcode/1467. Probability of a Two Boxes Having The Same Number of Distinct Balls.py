class Solution:
    def getProbability(self, balls: List[int]) -> float:
        half = sum(balls) // 2

        @cache
        def dp(leftUnique, rightUnique, leftBalls, rightBalls, i):
            if i == len(balls):
                if leftUnique == rightUnique and leftBalls == half and rightBalls == half:
                    return (1, 1) # returns probability, total comboes
                if leftUnique != rightUnique and leftBalls == half and rightBalls == half:
                    return (0, 1)
                return (0, 0)
            
            totalWays = 0 # how many ways can we distribute these balls into the buckets
            iterSuccess = 0 # some weird probability thing my brain is fried

            for numberGoingIntoLeft in range(balls[i] + 1):
                newLeftUnique = leftUnique + 1 if numberGoingIntoLeft else leftUnique
                newRightUnique = rightUnique + 1 if numberGoingIntoLeft < balls[i] else rightUnique
                numberGoingInRight = balls[i] - numberGoingIntoLeft
                newLeftBalls = leftBalls + numberGoingIntoLeft
                newRightBalls = rightBalls + numberGoingInRight

                leftCombos = math.comb(balls[i], numberGoingIntoLeft)
                
                thatDp, thatCombos = dp(newLeftUnique, newRightUnique, newLeftBalls, newRightBalls, i + 1)
                totalWays += (leftCombos * thatCombos)
                iterSuccess += thatDp * (leftCombos * thatCombos)
            
            return (iterSuccess / totalWays, totalWays) if totalWays else (0, 0)
        
        return dp(0,0,0,0,0)[0]