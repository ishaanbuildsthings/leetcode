class Solution:
    def maximumSubsequenceCount(self, text: str, pattern: str) -> int:

        if pattern[0] == pattern[1]:
            count = 1 + sum(text[i] == pattern[0] for i in range(len(text)))
            return (count * (count - 1)) // 2

        # can insert the first letter at the beginning
        countFirstSeen = 1
        resInsertBegin = 0
        for i in range(len(text)):
            if text[i] == pattern[0]:
                countFirstSeen += 1
                continue
            if text[i] == pattern[1]:
                resInsertBegin += countFirstSeen
        
        # can insert second letter at the end
        countLastSeen = 1
        resInsertEnd = 0
        for i in range(len(text) - 1, -1, -1):
            if text[i] == pattern[1]:
                countLastSeen += 1
                continue
            if text[i] == pattern[0]:
                resInsertEnd += countLastSeen
        
        return max(resInsertBegin, resInsertEnd)