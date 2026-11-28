class Solution:
    def lastRemaining(self, n: int) -> int:
        l = 1
        r = n
        gap = 1
        goingRight = True
        while l < r:
            numbers = ((r - l) // gap) + 1
            if goingRight:
                lastAlive = r if numbers % 2 == 0 else r - gap
                r = lastAlive
                goingRight = False
                l = l + gap
                gap *= 2
                continue
            lastAlive = l if numbers % 2 == 0 else l + gap
            l = lastAlive
            goingRight = True
            r = r - gap
            gap *= 2
            continue
        
        return l

        