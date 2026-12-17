# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/ChickenMcNugget.py
# Which amounts can be made by adding up copies of some positive numbers (0 copies is fine, so 0 can always be made)?
from math import gcd

# @if largestInexpressible
# largest amount that can't be made from copies of a and b
# largestInexpressible(5, 7) -> 23
# largestInexpressible(1, 7) -> -1     every amount can be made
# largestInexpressible(6, 10) -> inf   a and b share a factor, so infinitely many amounts can't be made
# O(log(min(a, b)))
def largestInexpressible(a, b):
    if a < 1 or b < 1:
        raise ValueError(f"largestInexpressible: needs a >= 1 and b >= 1, got {a} and {b}")
    if gcd(a, b) != 1:
        return float('inf')
    return a * b - a - b
# @endif

# @if countInexpressible
# how many amounts can't be made from copies of a and b
# countInexpressible(5, 7) -> 12
# countInexpressible(1, 7) -> 0
# countInexpressible(6, 10) -> inf   a and b share a factor
# O(log(min(a, b)))
def countInexpressible(a, b):
    if a < 1 or b < 1:
        raise ValueError(f"countInexpressible: needs a >= 1 and b >= 1, got {a} and {b}")
    if gcd(a, b) != 1:
        return float('inf')
    return (a - 1) * (b - 1) // 2
# @endif

# @if largestInexpressibleMultipleOfGcd
# largest multiple of gcd(a, b) that can't be made from copies of a and b, or -1 if all of them can
# never infinite: only multiples of the gcd can ever be made, and past this one all of them can
# largestInexpressibleMultipleOfGcd(6, 10) -> 14   16, 18, 20, ... can all be made
# largestInexpressibleMultipleOfGcd(3, 6) -> -1    every multiple of 3 can be made
# O(log(min(a, b)))
def largestInexpressibleMultipleOfGcd(a, b):
    if a < 1 or b < 1:
        raise ValueError(f"largestInexpressibleMultipleOfGcd: needs a >= 1 and b >= 1, got {a} and {b}")
    return max(-1, a // gcd(a, b) * b - a - b)
# @endif

# @if stepsToReachClockPositionStartingAt0 stepsToReachClockPosition express
# fewest steps of size stepSize, starting at position 0 of a clock with positions 0 to clockSize - 1, to land on
# desiredPosition, or None if it's never reached
# stepsToReachClockPositionStartingAt0(5, 1, 7) -> 3      0 -> 2 -> 4 -> 1
# stepsToReachClockPositionStartingAt0(5, 0, 7) -> 0      already there
# stepsToReachClockPositionStartingAt0(12, 3, 10) -> None   only even positions are reached
# O(log(clockSize))
def stepsToReachClockPositionStartingAt0(clockSize, desiredPosition, stepSize):
    if not 0 <= desiredPosition < clockSize:
        raise ValueError(f"stepsToReachClockPositionStartingAt0: needs 0 <= desiredPosition < clockSize, got {desiredPosition} and {clockSize}")
    stepSize %= clockSize
    g = gcd(stepSize, clockSize)
    if desiredPosition % g:
        return None
    loop = clockSize // g  # steps until back at 0
    stepsToReachG = pow(stepSize // g, -1, loop)
    return desiredPosition // g * stepsToReachG % loop
# @endif

# @if stepsToReachClockPosition
# same, but starting at startingPosition instead of 0
# stepsToReachClockPosition(5, 2, 1, 7) -> 2      2 -> 4 -> 1
# stepsToReachClockPosition(5, 1, 1, 7) -> 0      already there
# stepsToReachClockPosition(12, 1, 4, 10) -> None   only odd positions are reached from 1
# O(log(clockSize))
def stepsToReachClockPosition(clockSize, startingPosition, desiredPosition, stepSize):
    if not (0 <= startingPosition < clockSize and 0 <= desiredPosition < clockSize):
        raise ValueError(f"stepsToReachClockPosition: needs both positions in 0 to clockSize - 1, got {startingPosition}, {desiredPosition} and clockSize {clockSize}")
    # only the distance ahead matters, so turn the clock until the start is at 0
    return stepsToReachClockPositionStartingAt0(clockSize, (desiredPosition - startingPosition) % clockSize, stepSize)
# @endif

# @if express
# up to two ways to make amount, each as (copies of a, copies of b):
# [(fewest a), (fewest b)], or just one if they're the same way, or [] if amount can't be made
# express(5, 7, 74) -> [(5, 7), (12, 2)]   5*5 + 7*7, and 12*5 + 2*7
# express(5, 7, 39) -> [(5, 2)]            the only way
# express(5, 7, 23) -> []
# every other way lies between the two: keep trading b / gcd copies of a for a / gcd copies of b
# O(log(min(a, b)))
def express(a, b, amount):
    if a < 1 or b < 1:
        raise ValueError(f"express: needs a >= 1 and b >= 1, got {a} and {b}")
    if amount < 0:
        return []
    fewestB = stepsToReachClockPositionStartingAt0(a, amount % a, b)
    if fewestB is None or fewestB * b > amount:
        return []
    fewestA = stepsToReachClockPositionStartingAt0(b, amount % b, a)
    withFewestA = (fewestA, (amount - fewestA * a) // b)
    withFewestB = ((amount - fewestB * b) // a, fewestB)
    return [withFewestA] if withFewestA == withFewestB else [withFewestA, withFewestB]
# @endif

# @if coinsCanExpress coinsExpress coinsLargestInexpressible coinsCountInexpressible
# The same questions for any amount of numbers.
#
# coins = FrobeniusCoins([6, 10, 15])
#
# @endif
# @if coinsCanExpress
# coins.canExpress(37) -> True
# coins.canExpress(29) -> False
#
# @endif
# @if coinsExpress
# coins.express(37) -> [2, 1, 1]   2*6 + 1*10 + 1*15, in the order you passed the numbers
# coins.express(29) -> None
#
# @endif
# @if coinsLargestInexpressible
# coins.largestInexpressible() -> 29
#
# @endif
# @if coinsCountInexpressible
# coins.countInexpressible() -> 15
#
# @endif
# @if coinsCanExpress coinsExpress coinsLargestInexpressible coinsCountInexpressible
class FrobeniusCoins:
    # O(len(nums) * min(nums)) time, O(len(nums) + min(nums)) space
    def __init__(self, nums):
        if not nums or min(nums) < 1:
            raise ValueError("FrobeniusCoins: needs at least one number, all >= 1")
        self.nums = list(nums)
        self.smallest = smallest = min(nums)
        # smallestTotal[r] = smallest amount that can be made with remainder r mod the smallest number
        self.smallestTotal = smallestTotal = [float('inf')] * smallest
        smallestTotal[0] = 0
        # @if coinsExpress
        self.lastUsed = lastUsed = [-1] * smallest  # index of the last number added to get smallestTotal[r]
        # @endif
        for i, num in enumerate(nums):
            if num % smallest == 0:
                continue
            loops = gcd(num, smallest)
            for start in range(loops):
                # stepping by num loops around these remainders; two laps settle the loop from any start
                remainder = start
                for _ in range(2 * (smallest // loops)):
                    total = smallestTotal[remainder] + num
                    remainder = (remainder + num) % smallest
                    if total < smallestTotal[remainder]:
                        smallestTotal[remainder] = total
                        # @if coinsExpress
                        lastUsed[remainder] = i
                        # @endif
        # @if coinsLargestInexpressible
        self.largest = max(smallestTotal) - smallest
        # @endif
        # @if coinsCountInexpressible
        infinite = max(smallestTotal) == float('inf')
        self.count = float('inf') if infinite else sum(total // smallest for total in smallestTotal)
        # @endif

    # @if coinsCanExpress
    # O(1) -- True if amount can be made
    def canExpress(self, amount):
        return amount >= 0 and self.smallestTotal[amount % self.smallest] <= amount

    # @endif
    # @if coinsExpress
    # O(len(nums) + min(nums)) -- copies of each number, in the order passed in, or None if amount can't be made
    # of all the ways, gives one using as many copies of the smallest number as possible
    def express(self, amount):
        if amount < 0 or self.smallestTotal[amount % self.smallest] > amount:
            return None
        copies = [0] * len(self.nums)
        remainder = amount % self.smallest
        copies[self.nums.index(self.smallest)] = (amount - self.smallestTotal[remainder]) // self.smallest
        while remainder:
            i = self.lastUsed[remainder]
            copies[i] += 1
            remainder = (remainder - self.nums[i]) % self.smallest
        return copies

    # @endif
    # @if coinsLargestInexpressible
    # O(1) -- largest amount that can't be made; -1 if all can, inf if all the numbers share a factor
    def largestInexpressible(self):
        return self.largest

    # @endif
    # @if coinsCountInexpressible
    # O(1) -- how many amounts can't be made; inf if all the numbers share a factor
    def countInexpressible(self):
        return self.count

    # @endif
# @endif
