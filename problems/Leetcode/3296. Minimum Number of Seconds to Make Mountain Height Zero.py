class Solution:
    def minNumberOfSeconds(self, mountainHeight: int, workerTimes: List[int]) -> int:
        
        def canDepleteMountainInTime(time):
            depletions = 0
            for w in workerTimes:
                # find out how many depletions this worker can do
                l = 0
                r = mountainHeight
                res = None
                while l <= r:
                    attemptedDepletions = (r + l) // 2
                    timeCost = w * ((attemptedDepletions * (attemptedDepletions + 1)) // 2)
                    if timeCost <= time:
                        res = attemptedDepletions
                        l = attemptedDepletions + 1
                    else:
                        r = attemptedDepletions - 1
                depletions += res
            return depletions >= mountainHeight
                    
        
        
        
        # binary search for a time
        l = 0
        r = 10**20
        res = None
        while l <= r:
            timeToTry = (r + l) // 2
            if canDepleteMountainInTime(timeToTry):
                res = timeToTry
                r = timeToTry - 1
            else:
                l = timeToTry + 1
        
        return res
            
        
        
#         def canBeDoneInTime(time):
#             currDeplete = 0
#             for workerTime in workerTimes:
#                 s = 2 * time // workerTime
#                 discriminant = (4 * s) + 1
#                 sqrtDiscriminant = math.isqrt(discriminant)
#                 bigRed = (-1 + sqrtDiscriminant) // 2
#                 if bigRed < 0:
#                     bigRed = 0
#                 currDeplete += bigRed
#             return currDeplete >= mountainHeight

#         l = 0
#         r = max(workerTimes) * mountainHeight * (mountainHeight + 1) // 2 + 1
#         while l < r:
#             m = (r + l) // 2
#             if canBeDoneInTime(m):
#                 r = m
#             else:
#                 l = m + 1
#         return l