class Solution:
    def findPermutationDifference(self, s: str, t: str) -> int:
        vtoi1 = defaultdict(list)
        vtoi2 = defaultdict(list)
        for i, v in enumerate(s):
            vtoi1[v].append(i)
        for i, v in enumerate(t):
            vtoi2[v].append(i)
        res = 0
        for v in vtoi1:
            b1 = vtoi1[v]
            b2 = vtoi2[v]
            for i in range(len(b1)):
                res += abs(b1[i]-b2[i])
        return res