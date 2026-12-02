class Solution:
    def reportSpam(self, message: List[str], bannedWords: List[str]) -> bool:
        mSet = set(message)
        bSet = set(bannedWords)
        c = 0
        for w in message:
            if w in bSet:
                c += 1
        return c >= 2