class Solution:
    def minNumberOfSemesters(self, n: int, relations: List[List[int]], k: int) -> int:
        for tup in relations:
            tup[0] -= 1
            tup[1] -= 1

        courseToRequiredMask = defaultdict(int)
        for prev, nextC in relations:
            courseToRequiredMask[nextC] |= 1 << prev
        
        fullMask = (1 << n) - 1
        @cache
        def dp(mask):
            if mask == fullMask:
                return 0
            
            # these are the courses we can take this round
            invertedMask = mask ^ fullMask
            # but we also should take out the ones we cant take due to prereqs, here, because its faster to do it here
            for offset in range(n):
                if not invertedMask >> offset:
                    continue
                prereqMask = courseToRequiredMask[offset]
                # if we don't fully swallow these prereqs, this option is not allowed
                if mask & prereqMask != prereqMask:
                    invertedMask ^= 1 << offset

            resHere = inf

            # check all submasks of the inverted mask, meaning we are taking new courses
            submask = invertedMask
            while submask > 0:
                # If we took more than k courses, skip
                if submask.bit_count() > k:
                    submask = submask = (submask - 1) & invertedMask
                    continue
                
                resHere = min(resHere, 1 + dp(mask | submask))
                submask = (submask - 1) & invertedMask

            
            return resHere
        
        return dp(0)



