class Solution:
    def uniqueXorTriplets(self, nums: List[int]) -> int:
        
        
        res = len(nums) # by default, we can make 1->n
        
        if len(nums) == 1:
            return 1
        
        if len(nums) == 2:
            return 2
        
        # can we make 0?
        if len(nums) >= 3:
            canMakeZero = True
        else:
            canMakeZero = False
        
        if canMakeZero:
            res += 1
            
        
        n = len(nums)
        BITS = n.bit_length()
        
        highest = (2**BITS) - 1
        
        res += highest - n
        
        return res
        
        print(BITS)
        
        
        
        # 1 -> 001
        # 2 -> 010
        # 3 -> 011
        # 4 -> 100
        # 5 -> 101
        # 6 -> 110
        # 7 -> 111
        # 8 -> 1000
        
        