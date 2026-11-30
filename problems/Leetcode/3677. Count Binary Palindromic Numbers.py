class Solution:
    def countBinaryPalindromes(self, n: int) -> int:
        # n = 10
        # n = 32
        # n = 6
        # n = 10
        # 6408 -> expect 163, i give 164
        # n = 6408

        # 1100100001000
        
        if n == 0:
            return 1
        if n == 1:
            return 2

        # 1 -> expect 2, i give 1
        # 6 -> expect 4, i give 3
        # 32 -> expect 11, i give 17
        # 10 -> expect 6, i give 5

        # 1010


        b = str(bin(n)[2:])
        length = len(b)
        print(f'{length=}')
        res = 0

        for smallerLength in range(1, length):
            if smallerLength == 1:
                res += 2
                continue
            middles = smallerLength - 2
            choices = 2**(math.ceil(middles / 2))
            # print(f'provided: {choices}')
            res += (choices)

        print(f'res from just smaller: {res}')


        @cache
        def dp(i, tight, exRight, dropRight):
            # 012 we terminate at 2
            # 0123 we terminate at 2
            if i >= length / 2:
                if not tight:
                    return 1

                # if the left matches, we need a dropped bit <= the exceeded bit
                if dropRight <= exRight:
                    return 1

                return 0
                
                # if not exRight:
                #     return 1
                # # if we exceed right, must not be tight on left
                # if not tight:
                #     return 1

                # # if mirrored half is greater meaning exRight and no dropright, and left half is same, ret 0
                # if tight and exRight and not dropRight:
                #     return 0

                # # or we dropped on the right
                # if dropRight:
                #     return 1
                    
                # return 0
                

            # if i == 0:
            #     if b[-1] == '0':
            #         return 0
            #     return dp(i + 1, True) # now we are in the middle portion with leading and trailing 1
            upper = 1 if not tight else int(b[i])

            # print(f'upper is: {upper}')

            rightI = length - 1 - i
            right = int(b[rightI])

            resHere = 0

            lower = 1 if i == 0 else 0


            for nxtDigit in range(lower, upper + 1):
                newT = tight and nxtDigit == upper
                # if we are tight and hitting our upper, but the right isnt big enough, fail
                # newEx = exRight or nxtDigit > right
                # newDrop = dropRight or ((nxtDigit < right))
                newEx = rightI if nxtDigit > right else exRight
                newDrop = rightI if nxtDigit < right else dropRight
                resHere += dp(i + 1, newT, newEx, newDrop)
                
                # if newT:
                #     if nxtDigit > right:
                #         continue
                # resHere += dp(i + 1, newT)

            return resHere

        res += dp(0, True, 100, 100)

        return res

                

                
                    
                
            