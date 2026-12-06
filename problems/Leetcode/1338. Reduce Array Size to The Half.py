class Solution:
    def minSetSize(self, arr: List[int]) -> int:
        c = Counter(arr)
        frqs = sorted(c.values(), reverse=True)
        deleted = 0
        for i in range(len(frqs)):
            deleted += frqs[i]
            if deleted >= len(arr) / 2:
                return i + 1