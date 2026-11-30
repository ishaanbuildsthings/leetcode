class Solution:
    def scoreBalance(self, s: str) -> bool:
        tot = 0
        for c in s:
            tot += ord(c) - ord('a') + 1
        print(tot)

        left = 0
        for i in range(len(s) - 1):
            c = s[i]
            left += ord(c) - ord('a') + 1
            if left == tot / 2:
                return True

        return False