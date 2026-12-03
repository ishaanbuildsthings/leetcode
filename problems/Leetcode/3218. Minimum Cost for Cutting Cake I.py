class Solution:
    def minimumCost(self, m: int, n: int, horizontalCut: List[int], verticalCut: List[int]) -> int:
        @cache
        def dp(leftEdge, rightEdge, topEdge, bottomEdge):
            # print(f'dp called on left edge = {leftEdge} right edge = {rightEdge} top edge = {topEdge} bottom edge = {bottomEdge}')
            if topEdge + 1 == bottomEdge and leftEdge + 1 == rightEdge:
                # print(f'base case ret 0')
                return 0
            resThis = inf
            for horizontalIndex in range(topEdge + 1, bottomEdge):
                # print(f'trying horizontal index: {horizontalIndex}')
                ifCutHereCost = horizontalCut[horizontalIndex - 1]
                # print(f'cost to cut here: {ifCutHereCost}')
                topDp = dp(leftEdge, rightEdge, topEdge, horizontalIndex)
                bottomDp = dp(leftEdge, rightEdge, horizontalIndex, bottomEdge)
                resThis = min(resThis, ifCutHereCost + topDp + bottomDp)
            for verticalIndex in range(leftEdge + 1, rightEdge):
                # print(f'trying vertical index: {verticalIndex}')
                ifCutHereCost = verticalCut[verticalIndex - 1]
                # print(f'cost to cut here: {ifCutHereCost}')
                leftDp = dp(leftEdge, verticalIndex, topEdge, bottomEdge)
                rightDp = dp(verticalIndex, rightEdge, topEdge, bottomEdge)
                resThis = min(resThis, ifCutHereCost + leftDp + rightDp)
            # print(f'returning res = {resThis} for left edge = {leftEdge} right edge = {rightEdge} top edge = {topEdge} bottom edge = {bottomEdge}')
            return resThis
        res = dp(0, n, 0, m)
        dp.cache_clear()
        return res
        # return dp(0, n, 0, m)