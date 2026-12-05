class Solution:
    def rearrangeArray(self, nums: list[int], k: int) -> list[int]:
        nums.sort()
        if k == sum(nums):
            return []
        
        running = 0
        for i, v in enumerate(nums):
            running += v
            if running == k:
                mx = nums[-1]
                if mx != v:
                    nums[i], nums[-1] = nums[-1], nums[i]
                    return nums
                # v and max are the same
                if nums[0] == mx:
                    return []
                nums[0], nums[-1] = nums[-1], nums[0]
                return nums
        
        return nums
            
            
