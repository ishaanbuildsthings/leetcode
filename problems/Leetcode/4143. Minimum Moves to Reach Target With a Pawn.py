# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/chess/KnightDistance.py

# O(1) min # of moves to go from one position to another on an infinite chess board
def knightDistanceFullyInfiniteChessboard(x1, y1, x2, y2):
    x, y = abs(x2 - x1), abs(y2 - y1)
    x, y = max(x, y), min(x, y)

    if (x, y) == (1, 0):
        return 3
    if (x, y) == (2, 2):
        return 4

    moves = max(-(-x // 2), -(-(x + y) // 3))

    if moves % 2 != (x + y) % 2:
        moves += 1

    return moves
    
# O(1)
# CORNER IS BOUNDED, so one quarter of the graph is infinite
# corner is (0, 0)
# X and Y MUST be >= 0
def knightDistanceFromCorner(x, y):
    if (x, y) == (1, 1):
        return 4
    return knightDistanceFullyInfiniteChessboard(0, 0, x, y)

class Solution:
    def minMoves(self, start: list[int], target: list[int]) -> int:
        sr, sc = start
        tr, tc = target
        # same col, can reach as pawn
        if tc == sc and tr >= sr:
            diff = tr - sr
            # can move by 2
            if sr == 2:
                return diff if diff <= 1 else diff - 1
            return diff
        # same col, behind us
        if tc == sc:
            if sr == 2:
                return 6
            toEnd = 8 - sr
            return toEnd + 1
        
        toEnd = 8 - sr if sr != 2 else 5
        er = 8
        ec = sc
        asQueen = 1 if er == tr or ec == tc or er - ec == tr - tc or er + ec == tr + tc else 2
        asKnight = knightDistanceFromCorner(abs(er - tr), abs(ec - tc))
        return toEnd + min(asQueen, asKnight)