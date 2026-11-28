class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        # could maybe reduce space as not every prefix needs to be saved I think
        pf = Counter()
        pf[0] = 1
        res = 0
        curr = 0
        for num in nums:
            curr += num % 2
            targetToCut = curr - k
            res += pf[targetToCut]
            pf[curr] += 1
        return res
