MOD = 10**9 + 7

class Solution:
    def countSubMultisets(self, nums, l, r):
        nums.sort()
        frqs = Counter(nums)
        # zeroes just multiply the result later
        zeroes = frqs.pop(0, 0)

        uniqueList = sorted(frqs)
        if not uniqueList:
            return (zeroes + 1) % MOD if l <= 0 <= r else 0

        # maps index to frequency
        cntArr = [frqs[v] for v in uniqueList]
        U = len(uniqueList)
        W = r + 1

        maxPostfixSumAfterAndIncludingNumber = [0] * (U + 1)
        for i in range(U - 1, -1, -1):
            maxPostfixSumAfterAndIncludingNumber[i] = maxPostfixSumAfterAndIncludingNumber[i + 1] + uniqueList[i] * cntArr[i]

        prefMemo = [[-1] * W for _ in range(U + 1)]
        dpMemo   = [[-1] * W for _ in range(U + 1)]

        def pref(idx, accSum):
            if accSum > r:
                return 0
            # prune trick
            if accSum + maxPostfixSumAfterAndIncludingNumber[idx] < l:
                return 0
            if prefMemo[idx][accSum] != -1:
                return prefMemo[idx][accSum]
            # base case we run out of numbers
            if idx == U:
                result = int(l <= accSum <= r)
                return result

            ifGoNextNum = dp(idx + 1, accSum)
            ifTakeNumAndGoUp = pref(idx, accSum + uniqueList[idx]) if accSum + uniqueList[idx] <= r else 0
            resHere = ifGoNextNum + ifTakeNumAndGoUp
            resHere %= MOD
            prefMemo[idx][accSum] = resHere
            return resHere

        def dp(idx, accSum):
            # exceeded sum
            if accSum > r:
                return 0
            # prune trick
            if accSum + maxPostfixSumAfterAndIncludingNumber[idx] < l:
                return 0
            if dpMemo[idx][accSum] != -1:
                return dpMemo[idx][accSum]

            if idx == U:
                result = 1 if l <= accSum <= r else 0
                return result

            val = uniqueList[idx]
            count = cntArr[idx]

            sumIfWeTakeOneTooMany =  accSum + (count + 1) * val
            dpIfWeTakeOneTooMany = pref(idx, sumIfWeTakeOneTooMany)
            dpIfWeStart = pref(idx, accSum)
            res = (dpIfWeStart - dpIfWeTakeOneTooMany) % MOD
            dpMemo[idx][accSum] = res
            return res

        ans = dp(0, 0) * (zeroes + 1) % MOD
        return ans
