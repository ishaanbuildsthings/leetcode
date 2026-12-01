class Solution:
    def countPairs(self, words: List[str]) -> int:
        c = Counter() # hashed word -> count

        def h(w):
            o1 = ord(w[0])
            diff = o1 - ord('a')
            output = []
            base = ord('a')
            for c in w:
                output.append(chr(base + (ord(c) - base - diff) % 26))
            return ''.join(output)

        res = 0
        for w in words:
            hashed = h(w)
            res += c[hashed]
            c[hashed] += 1

        return res
            