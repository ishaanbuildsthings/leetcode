        # 9 0 -1 4 -1
class Solution:
    def makeParityAlternating(self, nums: List[int]) -> List[int]:
        n = len(nums)


        @cache
        def dp(i, prevParity):
            if i == n:
                return 0
            par = nums[i] % 2
            if par != prevParity:
                return dp(i + 1, prevParity ^ 1)
            return 1 + dp(i + 1, prevParity ^ 1)

        startOdd = dp(0, 0)
        startEven = dp(0, 1)
        dp.cache_clear()

        res = min(startOdd, startEven)

        # print(f'{startOdd=}')
        # print(f'{startEven=}')

        # 0, 7, 4 is the answer for startEven


        mn1 = min(nums)
        mx1 = max(nums)


        def checkTwo(initOps, nums):
            # want to see if mn+1 mx-1 is doable, assuming nums[0] is set
            opsUsed = 0
            for i in range(1, n):
                par = nums[i] % 2
                prevPar = nums[i - 1] % 2
                if par != prevPar:
                    continue
                # mn1 and mn1+1 must increase
                if nums[i] <= mn1 + 1:
                    nums[i] += 1
                else:
                    nums[i] -= 1

                opsUsed += 1

            wasDoable = (max(nums) <= mx1 - 1) and (min(nums) >= mn1 + 1) and ((initOps + opsUsed) == res)

            return wasDoable


        resArr = []

        # check 2s
        twoSize = (mx1-1) - (mn1+1)
        arr1 = nums[:]
        arr1[0] += 1
        ans1Do = checkTwo(1,arr1)
        if ans1Do:
            resArr.append(twoSize)

        arr2 = nums[:]
        arr2[0] -= 1
        ans2Do = checkTwo(1,arr2)
        if ans2Do:
            resArr.append(twoSize)

        arr3 = nums[:]
        ans3Do = checkTwo(0,arr3)
        if ans3Do:
            resArr.append(twoSize)


        # check if mn+1, mx is doable, assuming nums[0] is set
        def checkMnPlus(initOps,nums):
            opsUsed = 0
            for i in range(1, n):
                par = nums[i] % 2
                prevPar = nums[i - 1] % 2
                if par != prevPar:
                    continue
                # mn1 and mn1+1 must increase
                if nums[i] <= mn1 + 1:
                    nums[i] += 1
                else:
                    nums[i] -= 1
                opsUsed += 1

            wasDoable = (max(nums) <= mx1) and (min(nums) >= mn1 + 1) and ((initOps + opsUsed) == res)

            return wasDoable

        mnPlusSize = mx1 - (mn1 + 1)
        arr4 = nums[:]
        arr4[0] += 1
        ans4Do = checkMnPlus(1,arr4)
        if ans4Do:
            resArr.append(mnPlusSize)

        arr5 = nums[:]
        arr5[0] -= 1
        ans5Do = checkMnPlus(1,arr5)
        if ans5Do:
            resArr.append(mnPlusSize)

        arr6 = nums[:]
        ans6Do = checkMnPlus(0,arr6)
        if ans6Do:
            resArr.append(mnPlusSize)

        # check if mn, mx-1 is doable
        def checkMxMinus(initOps,nums):
            opsUsed = 0
            for i in range(1, n):
                par = nums[i] % 2
                prevPar = nums[i - 1] % 2
                if par != prevPar:
                    continue
                # mx and mx-1 must decrease
                if nums[i] >= mx1-1:
                    nums[i] -= 1
                else:
                    nums[i] += 1
                opsUsed += 1

            # print(f'{nums=}')

            wasDoable = (max(nums) <= mx1 - 1) and (min(nums) >= mn1) and ((opsUsed+initOps) == res)

            # print(f'mn, mx-1 doable: {wasDoable}')

            return wasDoable

        mxMinusSize = (mx1-1) - mn1
        arr7 = nums[:]
        arr7[0] += 1
        ans7Do = checkMxMinus(1,arr7)
        if ans7Do:
            resArr.append(mxMinusSize)

        arr8 = nums[:]
        arr8[0] -= 1
        ans8Do = checkMxMinus(1,arr8)
        if ans8Do:
            resArr.append(mxMinusSize)

        arr9 = nums[:]
        ans9Do = checkMxMinus(0,arr9)
        if ans9Do:
            resArr.append(mxMinusSize)

        # cant improve anything
        if not resArr:
            if n == 1:
                return [res, 0]
            # [7, 7] -> [1, 1]
            if max(nums) == min(nums):
                return [res, 1]
                
            return [res, max(nums) - min(nums)]

        return [res, min(resArr)]

