class Solution:
    def maximizeSweetness(self, sweetness: List[int], k: int) -> int:
        def isDoable(minPerPiece):
            pieces = 0
            curr = 0
            for i in range(len(sweetness)):
                curr += sweetness[i]
                if curr >= minPerPiece:
                    pieces += 1
                    curr = 0
                if pieces >= k + 1:
                    return True
            return False
        
        l = 1
        r = sum(sweetness) - (k - 1)
        while l <= r:
            m = (r + l) // 2
            if isDoable(m):
                l = m + 1
            else:
                r = m - 1
        return r
            