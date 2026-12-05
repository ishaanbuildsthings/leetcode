class Solution:
    def removeDuplicates(self, s: str, k: int) -> str:
        stack = [[s[0], 1]] # holds (char, prev consecutive)
        for i in range(1, len(s)):
            c = s[i]
            if not stack:
                stack.append([c, 1])
                continue
            if stack[-1][0] != c:
                stack.append([c, 1])
                continue
            prevSize = stack[-1][1]
            if prevSize < k - 1:
                stack.append([c, prevSize + 1])
                continue
            for _ in range(prevSize):
                stack.pop()
        
        return ''.join([item[0] for item in stack])