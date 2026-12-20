class Solution:
    def calculateScore(self, word: str, chars: str, limits: list[int]) -> int:
        res = 0
        cToIdx = {
            c : i for i, c in enumerate(chars)
        }
        for c in word:
            if c not in cToIdx:
                continue
            idx = cToIdx[c]
            if not limits[idx]:
                continue
            res += 1
            limits[idx] -= 1
        return res