class Solution:
    def countTriplets(self, A):
        mp = {0 : [1, 0]} # maps a prefix xor -> [count of prefix XORs, sumOfLengths]
        res = 0
        runningXor = 0
        for i, v in enumerate(A):
            runningXor ^= v
            
            if runningXor not in mp:
                mp[runningXor] = [1, i + 1]
                continue
            
            # we need to cut runningXor off
            startingWidthSum = mp[runningXor][0] * (i + 1)
            lostSum = mp[runningXor][1]
            nsum = startingWidthSum - lostSum # new sum of lengths
            res += nsum - mp[runningXor][0] # each subarray of length L has L-1 cut points, so we subtract 1 per subarray
            mp[runningXor] = [mp[runningXor][0] + 1, mp[runningXor][1] + i + 1]
        return res


            
