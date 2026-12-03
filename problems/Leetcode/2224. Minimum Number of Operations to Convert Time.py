class Solution:
    def convertTime(self, current: str, correct: str) -> int:
        hour1 = int(current[:2])
        hour2 = int(correct[:2])
        hourDiff = hour2 - hour1

        minute1 = int(current[3:])
        minute2 = int(correct[3:])
        minuteDiff = minute2 - minute1

        overallDiff = hourDiff * 60 + minuteDiff

        res = 0
        diffs = [60, 15, 5, 1]
        i = 0
        while overallDiff:
            if overallDiff < diffs[i]:
                i += 1
                continue
            res += 1
            overallDiff -= diffs[i]
        
        return res
