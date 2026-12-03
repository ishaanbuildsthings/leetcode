# class Solution:
#     def minTimeToType(self, word: str) -> int:
#         return sum(
#             min(
#                 abs(ord(word[i]) - ord(word[i - 1] if i else 'a')),
#                 26 - abs(ord(word[i]) - ord(word[i - 1] if i else 'a'))
#             )
#             for i in range(len(word))
#           ) + len(word)


class Solution:
    def minTimeToType(self, word: str) -> int:
        return sum(
            min(
                (dist := abs(ord(word[i]) - ord(word[i - 1] if i else 'a'))), 
                26 - dist
            )
            for i in range(len(word))
        ) + len(word)