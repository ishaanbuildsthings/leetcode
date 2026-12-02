class Solution:
    def minConnectedGroups(self, intervals: List[List[int]], k: int) -> int:
        # might as well binary search if sorting :P
        intervals.sort()

        def merge(i: List[List[int]]) -> List[List[int]]:
            i.sort()

            res = []

            currStart = i[0][0]
            currEnd = i[0][1]
            for j in range(1, len(i)):
                start, end = i[j]
                if start <= currEnd:
                    currEnd = max(currEnd, end)
                else:
                    res.append([currStart, currEnd])
                    currStart = start
                    currEnd = end
            res.append([currStart, currEnd])

            return res

        merged = merge(intervals)
        l = r = 0
        resCombined = 1
        while r < len(merged):
            gainedInterval = merged[r]
            right = gainedInterval[0]
            while right - merged[l][1] > k and r > l:
                l += 1
            resCombined = max(resCombined, r - l + 1)
            r += 1
        return len(merged) - resCombined + 1