class Solution:
    def getMaximumXor(self, nums: List[int], maximumBit: int) -> List[int]:
        allXor = 0
        for num in nums:
            allXor ^= num
        
        res = []

        n = len(nums)
    
        for e in range(n):
            resHere = 0
            for i in range(maximumBit):
                if not (allXor >> i) & 1:
                    resHere |= (1 << i)
            res.append(resHere)
            allXor ^= nums[-(e + 1)]
        
        return res
