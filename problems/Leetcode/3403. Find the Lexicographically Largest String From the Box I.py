class Solution:
    def answerString(self, word: str, numFriends: int) -> str:
        big = ''
        if numFriends == 1:
            return word
                
        biggestSingleStringLengthAllowed = len(word) - (numFriends - 1)

        # print(f'biggest single string length allowed: {biggestSingleStringLengthAllowed}')

        res = ''
        if numFriends == 2:
            # all prefixes
            for size in range(1, biggestSingleStringLengthAllowed + 1):
                left = word[:size]
                if left > res:
                    res = left
                    
            # all postfixes
            for size in range(1, biggestSingleStringLengthAllowed + 1):
                right = word[-size:]
                # print(right)
                if right > res:
                    res = right
                    
            return res
        
#         @cache
#         def isJGreater(i, j):
#             if j == len(word):
#                 return False
#             if i == len(word):
#                 return True
#             if word[j] > word[i]:
#                 return True
#             if word[j] < word[i]:
#                 return False
#             return isJGreater(i + 1, j + 1)
            
        # print('h' > 'gh')
        
        res = ''
        for left in range(len(word)):
            wordHere = word[left:left+biggestSingleStringLengthAllowed]
            if wordHere > res:
                res = wordHere
        return res
        
        # resString = ''
        # for start in range(len(word)):
        #     w = word[start:start+biggestSingleStringLengthAllowed]
        #     if w > resString:
        #         resString = w
        # return resString