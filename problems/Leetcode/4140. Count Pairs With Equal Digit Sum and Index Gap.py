def countLteX(sl, x):
    return sl.bisect_right(x)
    
class Solution:
    def countPairs(self, nums: list[int], d: int) -> int:
        frq = defaultdict(SortedList)

        res = 0

        for i, v in enumerate(nums):
            tot = sum(int(x) for x in str(v))

            sl = frq[tot]

            largestJ = i - d

            res += countLteX(sl, largestJ)

            frq[tot].add(i)

        return res