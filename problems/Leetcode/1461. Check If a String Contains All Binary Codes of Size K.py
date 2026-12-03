class Solution:
    def hasAllCodes(self, s: str, k: int) -> bool:
        curr = 0
        # generate initial window
        for i in range(k):
            if i == len(s):
                break
            curr *= 2
            if s[i] == '1':
                curr |= 1

        seen = {curr}

        for r in range(k, len(s)):
            newChar = s[r]
            
            # unset leftmost bit if set
            if curr & 1 << (k - 1):
                curr ^= 1 << (k - 1)

            # shift over bits
            curr *= 2

            # set right bit
            if newChar == '1':
                curr |= 1
            
            seen.add(curr)
                
        return len(seen) == 2**k