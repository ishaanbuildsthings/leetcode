class Solution:
    def possibleStringCount(self, word: str) -> int:
        groups = []
        res = 1
        curr = []
        for c in word:
            if not curr:
                curr.append(c)
                continue
            if c == curr[-1]:
                curr.append(c)
                continue
            groups.append(curr)
            curr = [c]
        if curr:
            groups.append(curr)
            
        for g in groups:
            res += len(g) - 1
        
        return res
        
        # print(groups)
        