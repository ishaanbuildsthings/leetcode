class Solution:
    def minOperations(self, s: str) -> int:
        # s = 'b'

        # b -> 25
        
        c = Counter(s)
        # res = len(set([x for x in s]))
        # if 'a' in s:
        #     res -= 1
        # return res

        # earliest letter starting from B

        for letter in 'bcdefghijklmnopqrstuvwxyz':
            if c[letter]:
                order = ord(letter) - ord('a')
                return 26 - order

        return 0