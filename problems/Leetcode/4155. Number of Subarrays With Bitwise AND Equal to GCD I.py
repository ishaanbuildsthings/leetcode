class Solution:
    def countSubarrays(self, nums: list[int]) -> int:
        leftAnd = {}
        leftGcd = {}

        # maps an and to the leftmost idx it occurs

        rightAnd = {}
        rightGcd = {}

        fmin = lambda x, y : x if x < y else y
        fmax = lambda x, y : x if x > y else y

        
        res = 0
        for i, v in enumerate(nums):
            # print('----')
            nleftAnd = {}
            nleftGcd = {}

            for oldAnd, l in leftAnd.items():
                nand = v & oldAnd
                if nand not in nleftAnd:
                    nleftAnd[nand] = l
                else:
                    nleftAnd[nand] = fmin(nleftAnd[nand], l)

            for oldG, l in leftGcd.items():
                ngcd = gcd(v, oldG)
                if ngcd not in nleftGcd:
                    nleftGcd[ngcd] = l
                else:
                    nleftGcd[ngcd] = fmin(nleftGcd[ngcd], l)            

            if v not in nleftAnd:
                nleftAnd[v] = i
            if v not in nleftGcd:
                nleftGcd[v] = i

            # print(f'{nleftAnd=} {nleftGcd=}')


            # RIGHTS
            nrightAnd = {}
            nrightGcd = {}
            for oldAnd, l in rightAnd.items():
                nand = v & oldAnd
                if nand not in nrightAnd:
                    nrightAnd[nand] = l
                else:
                    nrightAnd[nand] = fmax(nrightAnd[nand], l)

            for oldG, l in rightGcd.items():
                ngcd = gcd(v, oldG)
                if ngcd not in nrightGcd:
                    nrightGcd[ngcd] = l
                else:
                    nrightGcd[ngcd] = fmax(nrightGcd[ngcd], l)   
            nrightAnd[v] = i
            nrightGcd[v] = i

            # print(f'{nrightAnd=} {nrightGcd=}')

            gain = 0
            for AND in nleftAnd:
                # print(f'trying and: {AND}')
                if AND not in nleftGcd:
                    # print(f'but not in left gcd, skip')
                    continue
                L = fmax(nleftAnd[AND], nleftGcd[AND])
                R = fmin(nrightAnd[AND], nrightGcd[AND])
                width = fmax(0, R - L + 1)
                # print(f'gaining width: {width} from value: {AND}')
                
                gain += width

            # print(f'gaining: {gain}')
            res += gain



            leftAnd = nleftAnd
            leftGcd = nleftGcd
            rightAnd = nrightAnd
            rightGcd = nrightGcd
        return res
