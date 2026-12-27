class Solution:
    def minimumOperations(self, nums: List[int], target: List[int]) -> int:
        n = len(nums)
        diff = [target[i]-nums[i] for i in range(n)]
        res = abs(diff[0])
        for i in range(1, n):
            v = diff[i]
            pv = diff[i-1]
            if v >= 0:
                if pv >= v:
                    continue
                res += min(v - pv, v)
                continue
            elif v <= 0:
                if pv <= v:
                    continue
                res += min(abs(v - pv), abs(v))
        return res