class Solution:
    def bowlSubarrays(self, nums: List[int]) -> int:


        # for a left edge
        # see how far right we can go just from that
        # how many in the middle range are at least that size




        # do one pass where left edge is <= right edge
        # do one pass where right edge is less than

        res = 0

        pfMx = []
        big = -1
        for i, v in enumerate(nums):
            big = max(big, v)
            pfMx.append(big)

        sfMx = [None] * len(nums)
        big = -1
        for i in range(len(nums) - 1, -1, -1):
            v = nums[i]
            big = max(big, v)
            sfMx[i] = big

        # print(f'{sfMx=}')
        

        for l in range(len(nums) - 2):
            if nums[l+1] >= nums[l]: continue
            rightMax = sfMx[l + 2]
            if rightMax >= nums[l]:
                res += 1

        # print(f'first res: {res}')
        for r in range(len(nums) - 1, -1, -1):
            if r <= 1:
                break
            if nums[r-1] >= nums[r]:
                continue
            pf = pfMx[r-2]
            # print(f'pf: {pf}')
            if pf > nums[r]:
                res += 1

        return res
            
            


        # for l in range(len(nums) - 2):
        #     if nums[l+1] >= nums[l]:
        #         continue

        #     v = nums[l]

            # find leftmost in l+2... that is >= nums[l]

            # then in the range l+2...leftmost find the # of elements >= v



        # for a left
        # is there a # on the right >=?
        # if so +1
        # for a right, is there a # on the left >?
        # if so, + 1

        