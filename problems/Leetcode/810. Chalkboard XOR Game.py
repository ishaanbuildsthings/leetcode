class Solution:
    def xorGame(self, nums: list[int]) -> bool:
        # i lose when every number is the same and i have an odd amount of numbers
        
        # if current xor is 0 i win

        currXor = 0
        for v in nums:
            currXor ^= v
        
        if not currXor:
            return True
        
        return len(nums) % 2 == 0
        
