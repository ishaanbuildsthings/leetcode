class Solution:
    def losingPlayer(self, x: int, y: int) -> str:
        xL = x
        yL = y
        turns = 0
        while True:
            if xL == 0:
                return 'Bob' if turns % 2 == 0 else 'Alice'
            if yL < 4:
                return 'Bob' if turns % 2 == 0 else 'Alice'
            xL -= 1
            yL -= 4
            turns += 1
        
            