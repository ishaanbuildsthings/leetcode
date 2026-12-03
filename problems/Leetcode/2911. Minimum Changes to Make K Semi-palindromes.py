import functools

class Solution:
    def minimumChanges(self, s: str, k: int) -> int:
        factorMap = {} # maps a length to a set of its factors, can use array
        for width in range(1, len(s) + 1): # could use smaller than len(s) + 1
            factorSet = set()
            for factor in range(1, width): # cannot use width as per problem
                if width % factor == 0:
                    factorSet.add(factor)
            factorMap[width] = factorSet
        
        
        def getMinChanges(subarray):
            # edge case, strings of length 1 can never be semipalindromes, since there is no valid d
            if len(subarray) == 1:
                return float('inf')
            factors = factorMap[len(subarray)]
            
            minChanges = float('inf')
                        
            # try a mod group
            for factor in factors:
                skipOver = factor - 1
                changesForThisFactor = 0
                changed = False # tracks if we ever had a valid arrangement
                # initialize an index offset
                for offset in range(skipOver + 1):
                    
                    construction = []
                    for index in range(offset, len(subarray), skipOver + 1):
                        construction.append(subarray[index])
                                                
                    # compute the changes for the construction
                    l = 0
                    r = len(construction) - 1
                    while l < r:
                        if construction[l] != construction[r]:
                            changesForThisFactor += 1
                        l += 1
                        r -= 1
                minChanges = min(minChanges, changesForThisFactor)
            return minChanges
        
        minChangeMap = {} # maps 'l,r' to the min changes needed for that substring, can use a set or table instead of string key
                
                    
        for l in range(len(s)):
            acc = []
            for r in range(l, len(s)):
                acc.append(s[r])
                minChangeMap[f'{l},{r}'] = getMinChanges(acc)                
        
        @cache
        def dp(i, splitsMade):
            # base case, we have no splits left
            if splitsMade == k - 1:
                return minChangeMap[f'{i},{len(s) - 1}']
            # don't allow so many splits
            if splitsMade >= k:
                return float('inf')
            # if we reach the end, we're done
            if i == len(s):
                return float('inf')
            
            resForThis = float('inf')
            
            for splitRegion in range(i, len(s) - 1): # we can split one char on the left, it will always be infinity anyway
                # left region is i:splitRegion
                # right region is splitRegion+1:
                leftUses = minChangeMap[f'{i},{splitRegion}']
                rightUses = dp(splitRegion + 1, splitsMade + 1)
                totalUses = leftUses + rightUses
                resForThis = min(resForThis, totalUses)
                        
            return resForThis
        
        return dp(0, 0)
                
                