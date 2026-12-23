# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/ChickenMcNugget.py
# Which amounts can be made by adding up copies of some positive numbers (0 copies is fine, so 0 can always be made)?
from math import gcd, isqrt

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

# @if stepsToReachClockPositionStartingAt0 stepsToReachClockPosition express expressAnyIntegers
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

# @if stepsUntilBackAt0
# fewest steps of size stepSize (at least 1) to get back to position 0 on a clock with positions 0 to clockSize - 1
# stepsUntilBackAt0(5, 7) -> 5      every position is visited first
# stepsUntilBackAt0(12, 10) -> 6    only the 6 even positions are visited
# O(log(clockSize))
def stepsUntilBackAt0(clockSize, stepSize):
    if clockSize < 1:
        raise ValueError(f"stepsUntilBackAt0: needs clockSize >= 1, got {clockSize}")
    return clockSize // gcd(stepSize % clockSize, clockSize)
# @endif

# @if stepsToReachClockPositionByMultiplyingStartingAt1 stepsUntilBackAt1ByMultiplying stepsToReachClockPositionByMultiplying
# the hand starts at startingPosition of a clock with positions 0 to clockSize - 1, and each step multiplies its
# position by multiplier (wrapping around the clock); fewest steps to land on desiredPosition, or None if never reached
# stepsToReachClockPositionByMultiplying(7, 2, 5, 3) -> 3       2 -> 6 -> 4 -> 5
# stepsToReachClockPositionByMultiplying(12, 8, 4, 2) -> 1      8 -> 4
# stepsToReachClockPositionByMultiplying(12, 3, 1, 5) -> None    3 -> 3 -> ... (3 shares a factor with 12, so 1 is never reached)
# O(sqrt(clockSize)) time and space
def stepsToReachClockPositionByMultiplying(clockSize, startingPosition, desiredPosition, multiplier):
    if not (0 <= startingPosition < clockSize and 0 <= desiredPosition < clockSize):
        raise ValueError(f"stepsToReachClockPositionByMultiplying: needs both positions in 0 to clockSize - 1, got {startingPosition}, {desiredPosition} and clockSize {clockSize}")
    mod, target = clockSize, desiredPosition
    multiplier %= mod
    if startingPosition == target:
        return 0
    # while multiplier shares a factor with the clock, take single steps and shrink the clock by that factor
    coefficient, steps = startingPosition, 0
    g = gcd(multiplier, mod)
    while g != 1:
        if target % g:
            return None
        target //= g
        mod //= g
        steps += 1
        coefficient = coefficient * (multiplier // g) % mod
        multiplier %= mod
        if coefficient == target:
            return steps
        g = gcd(multiplier, mod)
    # now find the fewest x >= 1 with coefficient * multiplier^x landing on target: jumps of size jump, then small steps
    jump = isqrt(mod) + 1
    smallSteps = {}
    value = target
    for j in range(jump):
        smallSteps[value] = j  # later (bigger) j wins, which gives the smaller answer
        value = value * multiplier % mod
    jumpMultiplier = pow(multiplier, jump, mod)
    value = coefficient
    for i in range(1, jump + 1):
        value = value * jumpMultiplier % mod
        if value in smallSteps:
            return steps + i * jump - smallSteps[value]
    return None
# @endif

# @if stepsToReachClockPositionByMultiplyingStartingAt1 stepsUntilBackAt1ByMultiplying
# same, but starting at position 1
# stepsToReachClockPositionByMultiplyingStartingAt1(7, 6, 3) -> 3       1 -> 3 -> 2 -> 6
# stepsToReachClockPositionByMultiplyingStartingAt1(7, 1, 3) -> 0       already there
# stepsToReachClockPositionByMultiplyingStartingAt1(8, 3, 2) -> None    1 -> 2 -> 4 -> 0 -> 0 -> ...
# O(sqrt(clockSize)) time and space
def stepsToReachClockPositionByMultiplyingStartingAt1(clockSize, desiredPosition, multiplier):
    if not 0 <= desiredPosition < clockSize:
        raise ValueError(f"stepsToReachClockPositionByMultiplyingStartingAt1: needs 0 <= desiredPosition < clockSize, got {desiredPosition} and {clockSize}")
    return stepsToReachClockPositionByMultiplying(clockSize, 1 % clockSize, desiredPosition, multiplier)
# @endif

# @if stepsUntilBackAt1ByMultiplying
# fewest steps (at least 1) of multiplying by multiplier to get the hand back to position 1, or None if it never comes
# back (when multiplier shares a factor with clockSize)
# stepsUntilBackAt1ByMultiplying(7, 3) -> 6     1 -> 3 -> 2 -> 6 -> 4 -> 5 -> 1
# stepsUntilBackAt1ByMultiplying(7, 2) -> 3     1 -> 2 -> 4 -> 1
# stepsUntilBackAt1ByMultiplying(8, 2) -> None
# O(sqrt(clockSize)) time and space
def stepsUntilBackAt1ByMultiplying(clockSize, multiplier):
    if clockSize < 1:
        raise ValueError(f"stepsUntilBackAt1ByMultiplying: needs clockSize >= 1, got {clockSize}")
    if clockSize == 1:
        return 1
    multiplier %= clockSize
    if gcd(multiplier, clockSize) != 1:
        return None
    # one step short of 1 is the position that multiplier takes to 1
    oneStepShort = pow(multiplier, -1, clockSize)
    return 1 + stepsToReachClockPositionByMultiplyingStartingAt1(clockSize, oneStepShort, multiplier)
# @endif

# @if positionAfterMultiplyingPowerTimes
# where the hand ends up, starting at position 1 and multiplying by multiplier base^exponent times (0^0 = 1)
# for any clock, any multiplier (not just ones that share no factor with clockSize)
# positionAfterMultiplyingPowerTimes(1000000007, 2, 3, 4) -> 2^81 % 1000000007
# positionAfterMultiplyingPowerTimes(12, 2, 10, 18) -> 4    2^(10^18) % 12
# positionAfterMultiplyingPowerTimes(7, 3, 5, 1) -> 5       plain multiplying 5 times: 3^5 % 7
# O(sqrt(clockSize) + log(exponent))
def positionAfterMultiplyingPowerTimes(clockSize, multiplier, base, exponent):
    if clockSize < 1 or base < 0 or exponent < 0:
        raise ValueError(f"positionAfterMultiplyingPowerTimes: needs clockSize >= 1, base >= 0, exponent >= 0")
    # the number of steps exactly, if it's below 64
    steps = 1
    for _ in range(exponent):
        steps *= base
        if steps >= 64 or steps == 0:
            break
    if steps < 64:
        return pow(multiplier, steps, clockSize)

    # past the first 63 steps the hand is on its loop, and the loop length divides cycleLength, so drop full loops
    def cycleLengthOf(mod):
        result, rest, p = mod, mod, 2
        while p * p <= rest:
            if rest % p == 0:
                while rest % p == 0:
                    rest //= p
                result -= result // p
            p += 1
        if rest > 1:
            result -= result // rest
        return result

    cycleLength = cycleLengthOf(clockSize)
    return pow(multiplier, pow(base, exponent, cycleLength) + cycleLength, clockSize)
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

# @if expressAnyIntegers
# like express, but copies can be negative (a negative count means taking some away): every way to make amount,
# as [(x, y), (stepX, stepY)] with x the fewest non-negative copies of a, or [] if amount can't be made
# a * x + b * y == amount, and every other way is (x + k * stepX, y + k * stepY) for any integer k
# (the trade: stepX = b / gcd copies of a are worth exactly a / gcd copies of b)
# expressAnyIntegers(5, 7, 1) -> [(3, -2), (7, -5)]     5*3 - 7*2 = 1
# expressAnyIntegers(6, 10, 4) -> [(4, -2), (5, -3)]    6*4 - 10*2 = 4
# expressAnyIntegers(6, 10, 5) -> []                    5 isn't a multiple of gcd 2
# O(log(min(a, b)))
def expressAnyIntegers(a, b, amount):
    if a < 1 or b < 1:
        raise ValueError(f"expressAnyIntegers: needs a >= 1 and b >= 1, got {a} and {b}")
    x = stepsToReachClockPositionStartingAt0(b, amount % b, a)
    if x is None:
        return []
    g = gcd(a, b)
    return [(x, (amount - x * a) // b), (b // g, -(a // g))]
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
