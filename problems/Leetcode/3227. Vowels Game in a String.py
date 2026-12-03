class Solution:
    def doesAliceWin(self, s: str) -> bool:
        v = sum(1 if c in 'aeiou' else 0 for c in s)
        if not v:
            return False
        return True
        if v % 2:
            return True
        return False
        turns = 0
        while True:
            if turns % 2 == 0:
                if v == 0:
                    return False
                else:
                    v -= 1
                    turns += 1
                    continue
            else:
                if v < 2:
                    return True
                else:
                    v -= 2
                    turns += 1
                    continue
                    