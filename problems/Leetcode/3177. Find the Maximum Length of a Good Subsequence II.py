class Solution:
    def maximumLength(self, nums: List[int], k: int) -> int:
        n = len(nums)
        longestSubseqEndingAtVWithBreaks = [defaultdict(int) for _ in range(k + 1)]
        breaksMax = [0] * (k + 1)

        for i, v in enumerate(nums):
            for nbreaks in range(k + 1):
                # if we join the same number
                best = 1 + longestSubseqEndingAtVWithBreaks[nbreaks][v]
                # if we join an old previous number
                if nbreaks:
                    best = max(best, 1 + breaksMax[nbreaks - 1])
                longestSubseqEndingAtVWithBreaks[nbreaks][v] = best

            for nbreaks in range(k + 1):
                breaksMax[nbreaks] = max(
                    breaksMax[nbreaks],
                    longestSubseqEndingAtVWithBreaks[nbreaks][v]
                )

        return max(breaksMax)