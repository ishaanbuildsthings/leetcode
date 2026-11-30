from sortedcontainers import SortedList

def countInRange(sl, l, r):
    return sl.bisect_right(r) - sl.bisect_left(l)
    
class Solution:
    def minArrivalsToDiscard(self, arrivals: List[int], w: int, m: int) -> int:
        dd = defaultdict(lambda: SortedList())
        discard = 0
        for i, v in enumerate(arrivals):
            prev = i - w + 1
            # find how many in prev...i
            sl = dd[v]
            c = countInRange(sl, prev, i)
            if c < m:
                sl.add(i)
            else:
                discard += 1

        return discard
            
        