class RangeSumQuery1d:
    def __init__(self, iterable):
        self.runningSum = 0
        self.prefixSums = []
        for num in iterable:
            self.runningSum += num
            self.prefixSums.append(self.runningSum)

    def sumQuery(self, l, r):
        if l == 0:
            return self.prefixSums[r]
        return self.prefixSums[r] - self.prefixSums[l - 1]

class Solution:
    def sumAndMultiply(self, s: str, queries: List[List[int]]) -> List[int]:
        M = 10**9 + 7
        arr = [int(x) for x in list(s)]
        arr2 = [] # non zero numbers
        idxs = {} # maps the original index to the index in arr2
        for i, v in enumerate(s):
            v = int(v)
            if v != 0:
                arr2.append(v)
                idxs[i] = len(arr2) - 1
        n = len(s)
        n2 = len(arr2)

        nxt = [n] * (n) # next non-zero on the right, inclusive
        latest = n
        for i in range(n- 1, -1, -1):
            if arr[i] != 0:
                latest = i
            nxt[i] = latest

        prev = [-1] * n # previous non-zero, inclusive
        early = -1
        for i in range(n):
            if arr[i] != 0:
                early = i
            prev[i] = early

        p10 = [1] * (n2 + 1)
        for i in range(1, n2 + 1):
            p10[i] = (p10[i-1] * 10) % M

        pf = [0] * (n2+1)
        for i in range(1, n2 + 1):
            digit = arr2[i-1]
            pf[i] = (pf[i-1] * 10 + digit)
            pf[i] %= M

        def rangeMult(l, r):
            width = r - l + 1
            res2 = pf[r + 1] - (pf[l] * p10[width] % M)
            res2 %= M
            return res2






        
        qq = RangeSumQuery1d(arr)
        M = 10**9 + 7

        res = []
        for l, r in queries:
            l1 = nxt[l]
            if l1 > r:
                res.append(0)
                continue
            r1 = prev[r]
            if r1 < l:
                res.append(0)
                continue
            l2 = idxs[l1]
            r2 = idxs[r1]

            tot = qq.sumQuery(l, r)
            # print(f'{tot=}')
            mult = rangeMult(l2, r2)
            res.append(tot * mult % M)

        return res

        # 1234 % M is
        # 1000 % M + 200 & M + 30 % M + 4 & M
        # 1000 * 200 * 30 * 4 all modded
        