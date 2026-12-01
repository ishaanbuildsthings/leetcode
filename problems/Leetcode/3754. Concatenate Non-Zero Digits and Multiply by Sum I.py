class Solution:
    def sumAndMultiply(self, n: int) -> int:
        re = []
        for v in str(n):
            if v != '0':
                re.append(v)
        int2 = int(''.join(re)) if re else 0
        tot = sum(int(digit) for digit in str(n))
        return int2 * tot