class Solution:
    def numberOfWeakCharacters(self, properties: List[List[int]]) -> int:
        properties.sort(key=lambda x: (x[0], -x[1]))
        bigOnRight = -inf
        res = 0
        for i in range(len(properties) - 1, -1, -1):
            if bigOnRight > properties[i][1]:
                res += 1
            bigOnRight = max(bigOnRight, properties[i][1])
        return res