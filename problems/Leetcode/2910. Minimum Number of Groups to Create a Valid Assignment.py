class Solution:
    def minGroupsForValidAssignment(self, nums: List[int]) -> int:
        counts = collections.Counter(nums)
        # print(f'counts: {counts}')
        sortedKeys = sorted(counts.keys())
        # print(f'sorted keys={sortedKeys}')
        low = min(counts.values())
        # print(f'low is {low}')

        
        rootCeil = math.ceil(math.sqrt(low))
        # print(f'root ceil: {rootCeil}')
        
        uppers = set() # represent uppers we can use
        for i in range(1, rootCeil + 1):
            smaller = i
            larger = math.ceil(low / smaller)
            uppers.add(smaller)
            uppers.add(larger)
            # if its a perfect factor we can just use one bigger
            if low % i == 0:
                uppers.add(i + 1)
        uppers.add(low + 1)
        uppers.add(low)
        
        # print(f'uppers are {uppers}')
        
        # is doable with upper factor
        def isDoable(num, factor):
            if factor == 0:
                return False
            # edge case
            # print(f'is doable, num={num} factor={factor}')
            upperGroups = math.ceil(num / factor)
            upperOverflow = upperGroups * factor
            lowerUnderflow = upperGroups * (factor - 1)
            if lowerUnderflow <= num and upperOverflow >= num:
                # print(f'true')
                return True
            # print(f'false')
            return False
        
        for key in counts:
            num = counts[key]
            toBeRemoved = set()
            for factor in uppers:
                if isDoable(num, factor):
                    continue
                else:
                    toBeRemoved.add(factor)
            for item in toBeRemoved:
                uppers.remove(item)
        
        biggestSize = max(uppers)
        # print(f'biggest size={biggestSize}')
        
        res = 0
        for key in counts:
            groupSize = counts[key]
            # print(f'group size is: {groupSize}')
            groupsUsed = math.ceil(groupSize / biggestSize)
            # print(f'groups used is: {groupsUsed}')
            res += groupsUsed
    
        return res
            
                
                
            
        