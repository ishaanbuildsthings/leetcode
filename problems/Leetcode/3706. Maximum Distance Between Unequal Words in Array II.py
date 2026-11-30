class Solution:
    def maxDistance(self, words: List[str]) -> int:
        l = None
        for i in range(1, len(words)):
            if words[i] != words[0]:
                l = i
                break
        
        r = None
        for i in range(len(words) - 2, -1, -1):
            if words[i] != words[-1]:
                r = i
                break
        
        if l is None or r is None:
            return 0
        
        if words[0] != words[-1]:
            return len(words)
                
        return max(r + 1, len(words) - l)