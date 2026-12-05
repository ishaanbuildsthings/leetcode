class Solution:
    def decryptMessage(self, s: str) -> str:
        words = s.split(' ')
        res = []

        def solveWord(w):
            idx = w.index('#')
            num = int(w[idx+1:])
            out = []
            for i, v in enumerate(w):
                if v == '#':
                    break
                i1 = ord(v) - ord('a')
                i2 = (i1 - num) % 26
                v2 = chr(ord('a') + i2)
                out.append(v2)
            return ''.join(out)
                
        for w in words:
            res.append(solveWord(w))
        
        return ' '.join(res)
