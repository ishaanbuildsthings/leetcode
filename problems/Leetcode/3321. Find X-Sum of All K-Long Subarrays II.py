

from sortedcontainers import SortedList

class Solution:
    def findXSum(self, nums: List[int], k: int, x: int) -> List[int]:
        # holds (frq, val)
        bottom = SortedList()
        topX = SortedList()
        currSum = 0
        res = []
        c = Counter()
        
        for r in range(len(nums)):
            newNum = nums[r]
            oldFrq = c[newNum]

            # remove the old frequency of the new number, if it exists
            if oldFrq:
                try:
                    bottom.remove((oldFrq, newNum))
                except:
                    topX.remove((oldFrq, newNum))
                    currSum -= oldFrq * newNum
                    
            # add new frequency of new number
            c[newNum] += 1
            newTup = (c[newNum], newNum)
            bottom.add(newTup)
            
            l = r - k + 1
            
            # remove the lost number old frequency
            if l > 0:
                lostNum = nums[l - 1]
                lostNumFrq = c[lostNum]
                c[lostNum] -= 1
                lostNumTup = (lostNumFrq, lostNum)
                try:
                    bottom.remove(lostNumTup)
                except:
                    topX.remove(lostNumTup)
                    currSum -= lostNum * lostNumFrq
                
                # add the lost number new frequency
                if c[lostNum]:
                    newLostNumTup = (c[lostNum], lostNum)
                    bottom.add(newLostNumTup)
                    
            # REBALANCING SIZES
            # fill in topX as needed
            while len(topX) < x and len(bottom) > 0:
                tup = bottom.pop()
                topX.add(tup)
                currSum += tup[0] * tup[1]
            # fill in bottom as needed
            while len(topX) > x:
                first = topX.pop(0)
                currSum -= first[0] * first[1]
                bottom.add(first)
            
            # REBALANCING VALUES
            while topX and bottom and topX[0] < bottom[-1]:
                bottomPop = bottom.pop()
                topXLost = topX.pop(0)
                currSum -= topXLost[0] * topXLost[1]
                currSum += bottomPop[0] * bottomPop[1]
                topX.add(bottomPop)
                bottom.add(topXLost)
            if r >= k - 1:
                res.append(currSum)
        
        return res