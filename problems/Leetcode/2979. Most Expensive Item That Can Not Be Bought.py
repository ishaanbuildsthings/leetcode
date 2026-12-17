class Solution:
    def mostExpensiveItem(self, primeOne: int, primeTwo: int) -> int:
        return ((primeOne - 1) * primeTwo) - primeOne

        # I want to find the minimum copies of primeOne, such that if I trade away all
        # those copies and get primeTwos back, I gain +1
        # same with primeTwo

        # call this reqCopies5 and reqCopies7
        # if I have <reqCopies5 and <reqCopies7 then I can't ever make a trade to get +1
        # take primes 5 and 7
        # reqCopies5 is 4, give away 20 and gain 21
        # reqCopies7 is 2, give away 14 and gain 15

        # what is the most I can hold while failing both conditions?
        # 3 copies of 5 (15) and 1 copy of 7 (7) = 22
        # any amount more must satisfy one condition, and so it can make a +1 to the next amount
        # that next amount also would satisfy the condition and can +1, so all amounts are doable

        # the 22 is not doable 