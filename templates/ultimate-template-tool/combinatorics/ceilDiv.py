# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/ceilDiv.py

# ceil(a / b), exact: integers of any size and any signs (b != 0), with no floats anywhere. Python's // already rounds
# down exactly, so rounding -a down and negating rounds a up. (math.ceil(a / b) goes through a float and is wrong once
# the numbers pass about 2^53.)
# ceilDiv(7, 2) -> 4, ceilDiv(-7, 2) -> -3, ceilDiv(7, -2) -> -3, ceilDiv(6, 3) -> 2
# O(1) (for numbers that fit a machine word; bigger ones cost their length)
def ceilDiv(a, b):
    return -(-a // b)
