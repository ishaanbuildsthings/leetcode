# class Solution:
#     def numberOfUniqueGoodSubsequences(self, binary: str) -> int:
#         iToClosestFlip = {}
#         iToClosestSame = {}
#         right0 = inf
#         right1 = inf
#         for i in range(len(binary) - 1, -1, -1):
#             if binary[i] == '0':
#                 iToClosestFlip[i] = right1
#                 iToClosestSame[i] = right0
#             else:
#                 iToClosestFlip[i] = right0
#                 iToClosestSame[i] = right1
#             if binary[i] == '0':
#                 right0 = i
#             else:
#                 right1 = i

#         # # of unique subsequences where we must take the `ith`
#         @cache
#         def dp(i):
#             if i == inf:
#                 return 0
#             ifEndHere = 1
#             ifFlip = dp(iToClosestFlip[i])
#             ifSame = dp(iToClosestSame[i])
#             return (ifEndHere + ifFlip + ifSame) % (10**9 + 7)
        
#         return dp(right1) + int('0' in binary) % (10**9 + 7)



class Solution:
    def numberOfUniqueGoodSubsequences(self, binary: str) -> int:
        @cache
        def closest(i, type):
            return inf if i == len(binary) else i if binary[i] == type else closest(i + 1, type)

        @cache
        def dp(i):
            return (
                0 if i == inf else 
                (1 + dp(closest(i + 1, '1' if binary[i] == '0' else '0')) + 
                dp(closest(i + 1, '1' if binary[i] == '1' else '0'))) % (10**9 + 7)
            )
        
        return (dp(closest(0, '1')) + int('0' in binary)) % (10**9 + 7)
