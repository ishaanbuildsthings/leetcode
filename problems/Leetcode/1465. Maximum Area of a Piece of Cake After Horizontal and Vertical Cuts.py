class Solution:
    def maxArea(self, h: int, w: int, horizontalCuts: List[int], verticalCuts: List[int]) -> int:
        horizontalCuts.sort()
        verticalCuts.sort()
        maxH = max(
            horizontalCuts[i] - (horizontalCuts[i - 1] if i else 0) for i in range(len(horizontalCuts))
        )
        maxV = max(
            verticalCuts[i] - (verticalCuts[i - 1] if i else 0) for i in range(len(verticalCuts))
        )
        maxH = max(maxH, h - horizontalCuts[-1])
        maxV = max(maxV, w - verticalCuts[-1])
        return maxH * maxV % (10**9  + 7)

