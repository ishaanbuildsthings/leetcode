class Solution:
    def minimumDistance(self, word: str) -> int:
        ABC = 'abcdefghijklmnopqrstuvwxyz'.upper()
        cToPos = {}
        for i, c in enumerate(ABC):
            row = i // 6
            col = i - (row * 6)
            cToPos[c] = (row, col)
        
        def dist(p1, p2):
            return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

        @cache
        def dp(i, c1, c2):
            if i == len(word):
                return 0
            
            p1 = cToPos[c1]
            p2 = cToPos[c2]

            # if move c1 to new char
            d1 = dist(cToPos[c1], cToPos[word[i]])
            res = d1 + dp(i + 1, word[i], c2)

            # if move c2 to new char
            d2 = dist(cToPos[c2], cToPos[word[i]])
            res = min(res, d2 + dp(i + 1, c1, word[i]))

            return res
        
        cList = list(set(word))
        res = inf
        for c1 in cList:
            for c2 in cList:
                if c1 == c2:
                    continue
                res = min(res, dp(0, c1, c2))
        return res

            

            