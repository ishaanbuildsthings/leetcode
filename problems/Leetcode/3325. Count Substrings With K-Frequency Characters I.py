class Solution:
    def numberOfSubstrings(self, s: str, k: int) -> int:
        
        res = 0
        for l in range(len(s)):
            c = Counter()
            hasK = False
            for r in range(l, len(s)):
                newChar = s[r]
                c[newChar] += 1
                if c[newChar] == k:
                    hasK = True
                res += hasK
        return res
                
        
        