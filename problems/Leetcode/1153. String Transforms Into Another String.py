class Solution:
    def canConvert(self, str1: str, str2: str) -> bool:
        
        # a->c
        become = {} # maps a letter to what it must become
        for i in range(len(str1)):
            x = str1[i]
            y = str2[i]
            if x in become and become[x] != y:
                return False
            become[x] = y
        
        if len(set(str2)) < 26:
            return True
        
        return str1 == str2