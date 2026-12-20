class Solution:
    def extremumRatioSum(self, nums: list[int]) -> float:

        def dnc(l, r):
            if l == r:
                return 1
            if l > r:
                return 0
            m = (r + l) // 2

            a = l
            b = m
            
            c = m + 1
            d = r

            insideLeft = dnc(a, b)
            insideRight = dnc(c, d)

            # subarrrays where left endpoint is in a...b and right is in c...d
            cross = 0

            # for c...i for all i <= d
            rightMax = []
            rightMin = []
            mx = -inf
            mn = inf
            for i in range(c, d + 1):
                mx = max(mx, nums[i])
                mn = min(mn, nums[i])
                rightMax.append(mx)
                rightMin.append(mn)
            
            # leftMax[0] is b...b, so from b going out
            leftMax = []
            leftMin = []
            mx = -inf
            mn = inf
            for i in range(b, a - 1, -1):
                mx = max(mx, nums[i])
                mn = min(mn, nums[i])
                leftMax.append(mx)
                leftMin.append(mn)
            
            # right side contains both max and min, any subarray with 2 maxes or 2 mins tie-breaks right
            left = b # the first invalid point
            for i in range(c, d + 1):
                mx = rightMax[i - c]
                mn = rightMin[i - c]
                # while valid, expand left
                while left >= a and leftMin[b - left] >= mn and leftMax[b - left] <= mx:
                    left -= 1
                valid = b - left
                cross += (mx / mn) * valid
            
            # left side contains both max and min, strict so ties stay with the right
            right = c # the first invalid point
            for i in range(b, a - 1, -1):
                mx = leftMax[b - i]
                mn = leftMin[b - i]
                # while valid, expand right
                while right <= d and rightMin[right - c] > mn and rightMax[right - c] < mx:
                    right += 1
                valid = right - c
                cross += (mx / mn) * valid
            
            invPrefix = [0]
            for k in range(len(leftMin)):
                invPrefix.append(invPrefix[-1] + 1 / leftMin[k])
            

            # max in right, min in left
            maxInvalid = b # after the loop: first index where left max > mxR (excluded)
            minValid = b # after the loop: first index where left min < mnR (included)
            for i in range(c, d + 1):
                mxR = rightMax[i - c]
                mnR = rightMin[i - c]
                while minValid >= a and leftMin[b - minValid] >= mnR:
                    minValid -= 1
                while maxInvalid >= a and leftMax[b - maxInvalid] <= mxR:
                    maxInvalid -= 1
                if maxInvalid < minValid:
                    cross += mxR * (invPrefix[b - maxInvalid] - invPrefix[b - minValid])

            invPrefixR = [0]
            for k in range(len(rightMin)):
                invPrefixR.append(invPrefixR[-1] + 1 / rightMin[k])

            # max in left, min in right
            maxInvalidR = c # after the loop: first index where right max >= mxL (excluded)
            minValidR = c # after the loop: first index where right min <= mnL (included)
            for i in range(b, a - 1, -1):
                mxL = leftMax[b - i]
                mnL = leftMin[b - i]
                while minValidR <= d and rightMin[minValidR - c] > mnL:
                    minValidR += 1
                while maxInvalidR <= d and rightMax[maxInvalidR - c] < mxL:
                    maxInvalidR += 1
                if minValidR < maxInvalidR:
                    cross += mxL * (invPrefixR[maxInvalidR - c] - invPrefixR[minValidR - c])


            return cross + insideLeft + insideRight

        return dnc(0, len(nums) - 1)