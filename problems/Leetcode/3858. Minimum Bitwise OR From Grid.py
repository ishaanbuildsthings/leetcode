class Solution:
    def minimumOR(self, grid: List[List[int]]) -> int:
        h = len(grid)
        w = len(grid[0])

        kept = 0

        # must keep 101

        for bit in range(23, -1, -1):
            # print(f'{bit=} num={1 << bit}')
            mustKeep = False
            # see if we can avoid this bit
            for row in grid:
                nrow = [x for x in row if not (x & (1 << bit))]
                if not nrow:
                    mustKeep = True
                    break
            # print(f'had to keep bit: {mustKeep}')
            if mustKeep:
                kept |= (1 << bit)
            if not mustKeep:
                for r in range(h):
                    grid[r] = [x for x in grid[r] if not x & (1 << bit)]

            # print(f'grid now: {grid}')

        return kept
                    
                
            