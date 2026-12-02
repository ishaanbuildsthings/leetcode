class Solution:
    def validSubstringCount(self, word1: str, word2: str) -> int:
        curr = Counter()
        target = Counter(word2)
        have = 0
        need = len(target)
        l = 0
        res = 0
        
        for r in range(len(word1)):
            c = word1[r]
            curr[c] += 1
            if curr[c] == target[c]:
                have += 1
            if have < need:
                continue
            
            while True:
                lostChar = word1[l]
                if curr[lostChar] - 1 >= target[lostChar]:
                    curr[lostChar] -= 1
                    l += 1
                else:
                    break
            
            res += (l + 1)
        
        return res
                
            
            
            
        
        
        
#     def validSubstringCount(self, word1: str, word2: str) -> int:
        
#         target = Counter(word2)
        
#         abc = 'abcdefghijklmnopqrstuvwxyz'
#         curr = Counter()
        
#         res = 0
        
#         idxs = defaultdict(list) # maps a char to a list of its indexes
#         for i, c in enumerate(word1):
#             idxs[c].append(i)
        
#         for r in range(len(word1)):
            
#             char = word1[r]
#             if target[char]:
#                 curr[char] += 1
                        
#             skipRes = False
#             surplus = Counter() # finds out for each target letter, how much surplus we have relative to the target
#             for char in target:
#                 have = curr[char]
#                 req = target[char]
#                 surplusCount = have - req
#                 if surplusCount < 0:
#                     skipRes = True
#                     break
#                 surplus[char] = surplusCount
                
#             if skipRes:
#                 continue
            
            
#             # for each letter, we can cut off the first surplus count numbers, and then up to the next one
#             furthestLeft = inf
#             for char in surplus:
#                 count = surplus[char]
                    
#                 furthestLeft = min(furthestLeft, idxs[char][count] - 1)
            
#             res += furthestLeft + 2
        
#         return res
                
            
            
                