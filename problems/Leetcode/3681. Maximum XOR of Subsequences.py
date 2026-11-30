def maxXorSubset(nums):
    if not nums:
        return 0
    bits = max(nums).bit_length()
    basis = [0] * bits

    for v in nums:
        for b in range(bits - 1, -1, -1):
            if (v >> b) & 1:
                if basis[b] == 0:
                    basis[b] = v
                    break
                v ^= basis[b]

    res = 0
    for b in range(bits - 1, -1, -1):
        if basis[b] and (res ^ basis[b]) > res:
            res ^= basis[b]
    return res
    
class Solution:
    def maxXorSubsequences(self, nums: List[int]) -> int:
        # all = nums + nums
        # print(all)

        # Wcan just get max xor of entire thing
        return maxXorSubset(nums)
        

        