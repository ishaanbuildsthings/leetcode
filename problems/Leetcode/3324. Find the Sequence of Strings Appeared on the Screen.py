class Solution:
    def stringSequence(self, target: str) -> List[str]:
        def nextC(c):
            if c == 'z':
                return 'a'
            return chr(ord(c) + 1)
        
        currArr = []
        res = []
        for i in range(len(target)):
            currArr.append('a')
            res.append(''.join(currArr))
            while currArr[-1] != target[i]:
                currArr[-1] = nextC(currArr[-1])
                res.append(''.join(currArr))
        return res
                