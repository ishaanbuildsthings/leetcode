class Solution:
    def maxScore(self, events: list[list[int]], transitionCost: list[list[int]], decay: list[int]) -> int:

        # curr -> nxt pays
        # curr -> same is a streak
        n = len(events)

        # choice = {}

        @cache
        def dp(i, prevState):
            if i == n:
                return 0


            res = -inf

            remain = n - i

            for nxtState in range(3):
                if nxtState == prevState:
                    continue

                firstTransition = transitionCost[prevState][nxtState] if prevState != -1 else 0
                payForStreak = 0
                totalGain = 0
                totalDecay = 0
                
                for sz in range(1, remain + 1):
                    totalDecay += decay[nxtState] * (sz - 1)

                    totalPay = totalDecay + firstTransition

                    totalGain += events[i+sz-1][nxtState]

                    tot = totalGain - totalPay + dp(i + sz, nxtState)

                    # if tot > res:
                    #     choice[i, prevState] = nxtState, sz

                    res = max(res, tot)

            return res

        

        ans = dp(0,-1)
        # print(choice)
        # print(choice[0, -1])
        dp.cache_clear()
        return ans
                    
                    

            # liveHere = events[i][currState]
            # res = -inf
            
            # for nxtState in range(3):
            #     if nxtState != currState:
            #         pay = transitionCost[currState][nxtState]
            #         gain = dp(i+1,1,nxtState)
            #         res = max(res, gain - pay + liveHere)

            #     else:
            #         pay = decay[currState] * (streak-1)
            #         gain = dp(i+1,streak+1,nxtState)
            #         res = max(res, gain - pay + liveHere)

            # return res

        # return max(
        #     dp(0,1,s) for s in range(3)
        # )
            