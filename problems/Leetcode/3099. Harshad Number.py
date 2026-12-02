class Solution:
    def sumOfTheDigitsOfHarshadNumber(self, x: int) -> int:
        digitSum = 0
        curr = x
        while curr:
            last = curr % 10
            digitSum += last
            curr //= 10
        
        return digitSum if x % digitSum == 0 else -1