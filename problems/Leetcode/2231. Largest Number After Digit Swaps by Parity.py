class Solution:
    def largestInteger(self, num: int) -> int:
        # can clean this up was racing riley
        strNum = str(num)
        c = Counter(int(char) for char in strNum)
        resArr = []
        for char in strNum:
            num = int(char)
            for d in range(9, -1, -1):
                if d % 2 != num % 2:
                    continue
                if not c[d]:
                    continue
                resArr.append(d)
                c[d] -= 1
                break
        res2 = [str(digit) for digit in resArr]
        return int(''.join(res2))