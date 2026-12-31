class Solution:
    def maxLengthSubarray(self, nums: list[int]) -> int:

        n = len(nums)
        if n == 1:
            return 1

        @cache
        def right(i):
            if i == n - 1:
                return i
            if abs(nums[i + 1] - nums[i]) <= 1:
                return right(i + 1)
            return i

        @cache
        def left(i):
            if i == 0:
                return i
            if abs(nums[i - 1] - nums[i]) <= 1:
                return left(i - 1)
            return i

        # no swaps
        res = 1
        for i in range(n):
            res = max(res, right(i) - i + 1)

        rightmostOcc = {} # maps a value to its rightmost occurrence
        leftmostOcc = {}
        for i, num in enumerate(nums):
            rightmostOcc[num] = i
            if num not in leftmostOcc:
                leftmostOcc[num] = i

        giveTakeToI = defaultdict(list) # maps (value i gives, value i accepts) -> list of i
        for i, num in enumerate(nums):
            neighbor = nums[i - 1] if i > 0 else nums[i + 1]
            for accepted in (neighbor - 1, neighbor, neighbor + 1):
                if i < n - 1 and abs(accepted - nums[i + 1]) > 1:
                    continue
                giveTakeToI[num, accepted].append(i)

        # best run if i takes a value from opts and joins the window L...R
        def bestForWindow(i, L, R, opts):
            give = nums[i]
            best = 0

            # does what im giving fit at donor, next to the cell on its i side
            def fitsTowardI(donor):
                cell = donor - 1 if donor > i else donor + 1
                # if that cell is i, it now holds the value i took
                val = nums[donor] if cell == i else nums[cell]
                return abs(give - val) <= 1

            for take in opts:
                if take not in rightmostOcc:
                    continue
                furthestLeft = leftmostOcc[take]
                furthestRight = rightmostOcc[take]

                # 1. donor is outside the window, full run
                if furthestLeft < L or furthestRight > R:
                    best = max(best, R - L + 1)
                    continue

                # 2. donor is inside and takes what im giving, full run
                # a next door spot only counts if we already fit it
                bucket = giveTakeToI.get((take, give))
                if bucket:
                    notNextDoor = bucket[0] < i - 1 or bucket[-1] > i + 1
                    if notNextDoor or abs(take - give) <= 1:
                        best = max(best, R - L + 1)
                        continue

                # 3. donor is inside and breaks the run, salvage up to it
                if furthestRight > i:
                    best = max(best, furthestRight - L + fitsTowardI(furthestRight))
                if furthestLeft < i:
                    best = max(best, R - furthestLeft + fitsTowardI(furthestLeft))

            # 4. mega extensions
            if R > i:
                for donor in (R, R + 1):
                    if donor >= n or nums[donor] not in opts or not fitsTowardI(donor):
                        continue
                    end = donor
                    if donor + 1 < n and abs(give - nums[donor + 1]) <= 1:
                        end = right(donor + 1)
                    best = max(best, end - L + 1)
            if L < i:
                for donor in (L, L - 1):
                    if donor < 0 or nums[donor] not in opts or not fitsTowardI(donor):
                        continue
                    end = donor
                    if donor - 1 >= 0 and abs(give - nums[donor - 1]) <= 1:
                        end = left(donor - 1)
                    best = max(best, R - end + 1)

            return best

        for i in range(n):
            optsLeft = set()
            optsRight = set()
            if i > 0:
                pv = nums[i - 1]
                optsLeft = {pv - 1, pv, pv + 1}
            if i < n - 1:
                nv = nums[i + 1]
                optsRight = {nv - 1, nv, nv + 1}

            # extend left only
            if i > 0:
                res = max(res, bestForWindow(i, left(i - 1), i, optsLeft))
            # extend right only
            if i < n - 1:
                res = max(res, bestForWindow(i, i, right(i + 1), optsRight))
            # join both sides
            if 0 < i < n - 1:
                res = max(res, bestForWindow(i, left(i - 1), right(i + 1), optsLeft & optsRight))

        return res