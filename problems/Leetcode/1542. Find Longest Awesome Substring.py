class Solution:
    def longestAwesome(self, s: str) -> int:
        BITS = 10

        bitmaskToEarliest = { 0 : -1 }
        mask = res = 0
        for i, num in enumerate(s):
            # update the mask with the new number
            mask = mask ^ (1 << int(num))
            if not mask in bitmaskToEarliest:
                bitmaskToEarliest[mask] = i
            
            # make everything even
            sizeForEven = i - bitmaskToEarliest[mask]
            res = max(res, sizeForEven)

            # make one digit odd, for all digits
            for oddDigit in range(10):
                lopOffMask = mask ^ (1 << oddDigit)
                if lopOffMask in bitmaskToEarliest:
                    width = i - bitmaskToEarliest[lopOffMask]
                    res = max(res, width)
        
        return res
