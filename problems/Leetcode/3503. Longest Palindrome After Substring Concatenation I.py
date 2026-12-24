class Solution:
    def longestPalindrome(self, s: str, t: str) -> int:
        res = 1
        
        lefts = set()
        for l in range(len(s)):
            for r in range(l, len(s)):
                lefts.add(s[l:r+1])
                if s[l:r+1] == s[l:r+1][::-1]:
                    res = max(res, len(s[l:r+1]))
        
        rights = set()
        for l in range(len(t)):
            for r in range(l, len(t)):
                rights.add(t[l:r+1])
                if t[l:r+1] == t[l:r+1][::-1]:
                    res = max(res, len(t[l:r+1]))
                    
        for leftString in lefts:
            for rightString in rights:
                tot = leftString + rightString
                if tot == tot[::-1]:
                    res = max(res, len(tot))
        
        return res
        
        for left in lefts:
            mirrored = left[::-1]
            if mirrored in rights:
                res = max(res, len(left) * 2)
            before = left[:len(left) - 1]
            # print(f'before={before}')
            beforeRev = before[::-1]
            if beforeRev in rights:
                res = max(res, len(left) + len(before))
        
        for right in rights:
            after = right[1:]
            afterRev = after[::-1]
            if afterRev in lefts:
                res = max(res, len(right) + len(afterRev))
        
        return res