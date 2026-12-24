
    
    
class Solution:
    def longestPalindrome(self, s: str, t: str) -> int:
        
        def longestPalindrome2(s: str) -> str:
            if not s:
                return ""

            start = 0
            end = 0

            def expandAroundCenter(s: str, left: int, right: int) -> int:
                L, R = left, right
                while L >= 0 and R < len(s) and s[L] == s[R]:
                    L -= 1
                    R += 1
                return R - L - 1

            for i in range(len(s)):
                len1 = expandAroundCenter(s, i, i)
                len2 = expandAroundCenter(s, i, i + 1)
                maxLen = max(len1, len2)
                if maxLen > end - start:
                    start = i - (maxLen - 1) // 2
                    end = i + maxLen // 2

            return s[start:end + 1]



#         h
#         ooh

        longLeft = longestPalindrome2(s)
        longRight = longestPalindrome2(t)
        
        
        # string slice hacking
        longestStarts = defaultdict(int)
        for l in range(len(s)):
            for r in range(l, len(s)):
                if s[l:r+1] == s[l:r+1][::-1]:
                    longestStarts[l] = max(longestStarts[l], r - l + 1)
                    
        longestEnds = defaultdict(int)
        for l in range(len(t)):
            for r in range(l, len(t)):
                if t[l:r+1] == t[l:r+1][::-1]:
                    longestEnds[r] = max(longestEnds[r], r - l + 1)
                    

        @cache
        def dp(l, r, isGoing):
            if l == len(s):
                # return 0
                # we can only subtract from r
                return longestEnds[r]
            
            if r == -1:
                # return 0
                # we can only add onto L
                return longestStarts[l]
                
            if isGoing:
                if s[l] != t[r]:
                    # return 0
                    return max(longestEnds[r], longestStarts[l])
                
                return 2 + dp(l + 1, r - 1, True)
            
            skipLeft = dp(l + 1, r, False)
            skipRight = dp(l, r - 1, False)
            
            if s[l] == t[r]:
                startNow = 2 + dp(l + 1, r - 1, True)
            else:
                startNow = -inf
            
            return max(skipLeft, skipRight, startNow)
        
        a = dp(0, len(t) - 1, False)
        dp.cache_clear()
        
        return max(len(longLeft), len(longRight), a)
            
            
        