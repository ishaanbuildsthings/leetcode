class Solution:
    def trimTrailingVowels(self, s: str) -> str:
        resArr = list(s)
        while resArr and resArr[-1] in 'a'