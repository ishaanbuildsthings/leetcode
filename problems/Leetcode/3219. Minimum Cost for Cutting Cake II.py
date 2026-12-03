class Solution:
    def minimumCost(self, m: int, n: int, horizontalCut: List[int], verticalCut: List[int]) -> int:
        horizontalCut.sort()
        verticalCut.sort()
        i = len(horizontalCut) - 1
        j = len(verticalCut) - 1
        horizontalCutsMade = 0
        verticalCutsMade = 0
        # make horiz cut, adds vert cuts + 1 pieces
        # to make a horiz cut, we do it vert cuts + 1 times
        res = 0
        while i >= 0 and j >= 0:
            if horizontalCut[i] >= verticalCut[j]:
                actualHorizCuts = verticalCutsMade + 1
                res += actualHorizCuts * horizontalCut[i]
                i -= 1
                horizontalCutsMade += 1
            else:
                actualVertCuts = horizontalCutsMade + 1
                res += actualVertCuts * verticalCut[j]
                j -= 1
                verticalCutsMade += 1
                
        while i >= 0:
            res += (verticalCutsMade + 1) * horizontalCut[i]
            i -= 1
        while j >= 0:
            res += (horizontalCutsMade + 1) * verticalCut[j]
            j -= 1
        return res
        
