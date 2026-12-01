class Solution:
    def residuePrefixes(self, s: str) -> int:
        c = Counter()
        res = 0
        for i in range(len(s)):
            character = s[i]
            c[character] += 1
            length = i + 1
            remain = length % 3
            if len(c) == remain:
                res += 1

        return res