class Solution:
    def minStepsToTarget(self, grid: list[list[int]], target: list[int]) -> int:

        height = len(grid)
        width = len(grid[0])

        def maskToDirs(mask):
            dirs = []
            if mask & (1 << 0):
                dirs.append('U')
            if mask & (1 << 1):
                dirs.append('R')
            if mask & (1 << 2):
                dirs.append('D')
            if mask & (1 << 3):
                dirs.append('L')
            return dirs

        q = deque() # holds r, c of start cells
        startSet = set()
        
        for c in range(width):
            mask = grid[0][c]
            dirs = maskToDirs(mask)
            if 'U' in dirs:
                q.append((0, c))
                startSet.add((0, c))
                
        for c in range(width):
            mask = grid[-1][c]
            dirs = maskToDirs(mask)
            if 'D' in dirs and (height - 1, c) not in startSet:
                startSet.add((height - 1, c))
                q.append((height - 1, c))

        for r in range(height):
            mask = grid[r][0]
            dirs = maskToDirs(mask)
            if 'L' in dirs and (r, 0) not in startSet:
                startSet.add((r, 0))
                q.append((r, 0))

        for r in range(height):
            mask = grid[r][-1]
            dirs = maskToDirs(mask)
            if 'R' in dirs and (r, width - 1) not in startSet:
                startSet.add((r, width - 1))
                q.append((r, width - 1))

        # print(q)

        dirToDiff = {
            'U' : [-1, 0],
            'D' : [1, 0],
            'R' : [0, 1],
            'L' : [0, -1]
        }

        dirToOpp = {
            'U' : 'D',
            'D' : 'U',
            'R' : 'L',
            'L' : 'R'
        }

        steps = 1
        while q:
            length = len(q)
            for _ in range(length):
                poppedR, poppedC = q.popleft()
                if poppedR == target[0] and poppedC == target[1]:
                    return steps
                mask = grid[poppedR][poppedC]
                dirs = maskToDirs(mask)
                for dir in dirs:
                    dr, dc = dirToDiff[dir]
                    nr = poppedR + dr
                    nc = poppedC + dc
                    # print(f'{nr=} {nc=}')
                    if nr < 0 or nr == height or nc < 0 or nc == width:
                        continue
                    if (nr, nc) in startSet:
                        continue
                    adjMask = grid[nr][nc]
                    adjDirs = maskToDirs(adjMask)
                    oppReq = dirToOpp[dir]
                    if oppReq not in adjDirs:
                        continue
                    # print(f'made it....')
                    
                    startSet.add((nr, nc))
                    q.append((nr, nc))
            steps += 1

        return -1
                    
                    
            
            