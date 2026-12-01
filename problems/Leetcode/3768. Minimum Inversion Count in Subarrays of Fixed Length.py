from bisect import bisect_left, bisect_right

def windowInversions(a, k):
    n = len(a)
    if k > n or k <= 0:
        return []
    sl = []
    inv = 0
    for i in range(k):
        x = a[i]
        pos = bisect_right(sl, x)
        inv += len(sl) - pos
        sl.insert(pos, x)
    res = [inv]
    for i in range(k, n):
        out = a[i - k]
        lessCount = bisect_left(sl, out)
        inv -= lessCount
        posOut = bisect_left(sl, out)
        sl.pop(posOut)
        x = a[i]
        pos = bisect_right(sl, x)
        inv += len(sl) - pos
        sl.insert(pos, x)
        res.append(inv)
    return res


class Solution:
    def minInversionCount(self, nums: List[int], k: int) -> int:
        inversionStarts = windowInversions(nums, k)
        print(inversionStarts)
        return min(inversionStarts)
        