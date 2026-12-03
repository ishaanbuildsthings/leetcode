class Solution:
    def maximumCandies(self, candies: List[int], k: int) -> int:
        l = 1
        r = max(candies)

        def isDoable(m):
            return sum(
                candy // m for candy in candies
            ) >= k

        while l <= r:
            m = (r + l) // 2
            if isDoable(m):
                l = m + 1
            else:
                r = m - 1
        return r

        
