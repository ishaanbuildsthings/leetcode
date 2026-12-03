# there is an n factor optimization for the dp bitmask

class Solution:
    def minSessions(self, tasks: List[int], sessionTime: int) -> int:
        fullMask = (1 << len(tasks)) - 1
        @cache
        def dp(mask, currTimeSpent):
            if mask == fullMask:
                return 0
            
            resThis = inf
            for i in range(len(tasks)):
                if 1 << i & mask:
                    continue
                cost = tasks[i]
                newTime = currTimeSpent + cost
                if newTime <= sessionTime:
                    nextDp = dp(mask | 1 << i, newTime)
                    resThis = min(resThis, nextDp)

            # can always start a new session
            if currTimeSpent:
                ifStartNewSession = 1 + dp(mask, 0)
                resThis = min(resThis, ifStartNewSession)
            
            return resThis
        
        return dp(0, 0) + 1