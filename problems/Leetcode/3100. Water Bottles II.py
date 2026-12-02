class Solution:
    def maxBottlesDrunk(self, numBottles: int, numExchange: int) -> int:
        res = 0
        currFull = numBottles
        currEmpty = 0
        currNumExchange = numExchange
        while True:
            res += currFull
            currEmpty += currFull
            currFull = 0
            if currEmpty < currNumExchange:
                return res
            while currEmpty >= currNumExchange:
                currEmpty -= currNumExchange
                currNumExchange += 1
                currFull += 1
