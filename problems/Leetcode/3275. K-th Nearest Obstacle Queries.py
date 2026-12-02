from sortedcontainers import SortedList
class Solution:
    def resultsArray(self, queries: List[List[int]], k: int) -> List[int]:
        sl = SortedList()
        res = []
        for x, y in queries:
            dist = abs(x) + abs(y)
            sl.add(dist)
            if len(sl) >= k:
                res.append(sl[k - 1])
            else:
                res.append(-1)
        return res