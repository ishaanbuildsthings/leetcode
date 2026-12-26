// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/ChickenMcNugget.cpp
// Which amounts can be made by adding up copies of some positive numbers (0 copies is fine, so 0 can always be made)?
#include <bits/stdc++.h>
using namespace std;
using ll = long long;
using ull = unsigned long long;

// @if largestInexpressible countInexpressible coinsCanExpress coinsExpress coinsLargestInexpressible coinsCountInexpressible
const ll INF = LLONG_MAX;  // "infinite" answers equal this; don't add to it
// @endif

// @if largestInexpressible
// largest amount that can't be made from copies of a and b
// largestInexpressible(5, 7) -> 23
// largestInexpressible(1, 7) -> -1     every amount can be made
// largestInexpressible(6, 10) -> INF   a and b share a factor, so infinitely many amounts can't be made
// needs a * b < 2^63
// O(log(min(a, b)))
ll largestInexpressible(ll a, ll b) {
    if (a < 1 || b < 1) throw invalid_argument("largestInexpressible: needs a >= 1 and b >= 1");
    if (gcd(a, b) != 1) {
        return INF;
    }
    return a * b - a - b;
}
// @endif

// @if countInexpressible
// how many amounts can't be made from copies of a and b
// countInexpressible(5, 7) -> 12
// countInexpressible(1, 7) -> 0
// countInexpressible(6, 10) -> INF   a and b share a factor
// needs a * b < 2^63
// O(log(min(a, b)))
ll countInexpressible(ll a, ll b) {
    if (a < 1 || b < 1) throw invalid_argument("countInexpressible: needs a >= 1 and b >= 1");
    if (gcd(a, b) != 1) {
        return INF;
    }
    return (a - 1) * (b - 1) / 2;
}
// @endif

// @if largestInexpressibleMultipleOfGcd
// largest multiple of gcd(a, b) that can't be made from copies of a and b, or -1 if all of them can
// never infinite: only multiples of the gcd can ever be made, and past this one all of them can
// largestInexpressibleMultipleOfGcd(6, 10) -> 14   16, 18, 20, ... can all be made
// largestInexpressibleMultipleOfGcd(3, 6) -> -1    every multiple of 3 can be made
// needs lcm(a, b) < 2^63
// O(log(min(a, b)))
ll largestInexpressibleMultipleOfGcd(ll a, ll b) {
    if (a < 1 || b < 1) throw invalid_argument("largestInexpressibleMultipleOfGcd: needs a >= 1 and b >= 1");
    return max(-1LL, a / gcd(a, b) * b - a - b);
}
// @endif

// @if stepsToReachClockPositionStartingAt0 stepsToReachClockPosition express expressAnyIntegers stepsUntilBackAt1ByMultiplying
// fewest steps of size stepSize, starting at position 0 of a clock with positions 0 to clockSize - 1, to land on
// desiredPosition, or -1 if it's never reached
// stepsToReachClockPositionStartingAt0(5, 1, 7) -> 3     0 -> 2 -> 4 -> 1
// stepsToReachClockPositionStartingAt0(5, 0, 7) -> 0     already there
// stepsToReachClockPositionStartingAt0(12, 3, 10) -> -1   only even positions are reached
// O(log(clockSize))
ll stepsToReachClockPositionStartingAt0(ll clockSize, ll desiredPosition, ll stepSize) {
    if (desiredPosition < 0 || desiredPosition >= clockSize) {
        throw invalid_argument("stepsToReachClockPositionStartingAt0: needs 0 <= desiredPosition < clockSize");
    }
    stepSize %= clockSize;
    if (stepSize < 0) {
        stepSize += clockSize;
    }
    // extended Euclid: afterwards g = gcd(stepSize, clockSize), and stepsToReachG steps land on position g
    ll g = clockSize, nextG = stepSize;
    ll stepsToReachG = 0, nextSteps = 1;
    while (nextG) {
        ll quotient = g / nextG;
        g -= quotient * nextG;
        swap(g, nextG);
        stepsToReachG -= quotient * nextSteps;
        swap(stepsToReachG, nextSteps);
    }
    if (desiredPosition % g) {
        return -1;
    }
    ll loop = clockSize / g;  // steps until back at 0
    stepsToReachG %= loop;
    if (stepsToReachG < 0) {
        stepsToReachG += loop;
    }
    return (__int128)(desiredPosition / g) * stepsToReachG % loop;
}
// @endif

// @if stepsToReachClockPosition
// same, but starting at startingPosition instead of 0
// stepsToReachClockPosition(5, 2, 1, 7) -> 2      2 -> 4 -> 1
// stepsToReachClockPosition(5, 1, 1, 7) -> 0      already there
// stepsToReachClockPosition(12, 1, 4, 10) -> -1   only odd positions are reached from 1
// O(log(clockSize))
ll stepsToReachClockPosition(ll clockSize, ll startingPosition, ll desiredPosition, ll stepSize) {
    if (startingPosition < 0 || startingPosition >= clockSize || desiredPosition < 0 || desiredPosition >= clockSize) {
        throw invalid_argument("stepsToReachClockPosition: needs both positions in 0 to clockSize - 1");
    }
    // only the distance ahead matters, so turn the clock until the start is at 0
    ll distance = desiredPosition - startingPosition;
    if (distance < 0) {
        distance += clockSize;
    }
    return stepsToReachClockPositionStartingAt0(clockSize, distance, stepSize);
}
// @endif

// @if stepsUntilBackAt0
// fewest steps of size stepSize (at least 1) to get back to position 0 on a clock with positions 0 to clockSize - 1
// stepsUntilBackAt0(5, 7) -> 5      every position is visited first
// stepsUntilBackAt0(12, 10) -> 6    only the 6 even positions are visited
// O(log(clockSize))
ll stepsUntilBackAt0(ll clockSize, ll stepSize) {
    if (clockSize < 1) throw invalid_argument("stepsUntilBackAt0: needs clockSize >= 1");
    stepSize %= clockSize;
    if (stepSize < 0) {
        stepSize += clockSize;
    }
    return clockSize / gcd(stepSize, clockSize);
}
// @endif

// @if stepsToReachClockPositionByMultiplyingStartingAt1 stepsUntilBackAt1ByMultiplying positionAfterMultiplyingPowerTimes stepsToReachClockPositionByMultiplying
ll powModForClock(ll base, ll exponent, ll mod) {
    ll result = 1 % mod;
    base %= mod;
    if (base < 0) {
        base += mod;
    }
    for (; exponent > 0; exponent >>= 1, base = (__int128)base * base % mod) {
        if (exponent & 1) result = (__int128)result * base % mod;
    }
    return result;
}
// @endif

// @if stepsToReachClockPositionByMultiplyingStartingAt1 stepsUntilBackAt1ByMultiplying stepsToReachClockPositionByMultiplying
// hashes for the small-step table: seeded at random, so inputs can't be built to make them collide
struct SplitMixHashForClock {
    size_t operator()(ull x) const {
        static const ull seed = chrono::steady_clock::now().time_since_epoch().count();
        x += seed + 0x9e3779b97f4a7c15ULL;
        x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
        x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
        return x ^ (x >> 31);
    }
};

// the hand starts at startingPosition of a clock with positions 0 to clockSize - 1, and each step multiplies its
// position by multiplier (wrapping around the clock); fewest steps to land on desiredPosition, or -1 if never reached
// stepsToReachClockPositionByMultiplying(7, 2, 5, 3) -> 3      2 -> 6 -> 4 -> 5
// stepsToReachClockPositionByMultiplying(12, 8, 4, 2) -> 1     8 -> 4
// stepsToReachClockPositionByMultiplying(12, 3, 1, 5) -> -1    3 -> 3 -> ... (3 shares a factor with 12, so 1 is never reached)
// O(sqrt(clockSize)) time and space
ll stepsToReachClockPositionByMultiplying(ll clockSize, ll startingPosition, ll desiredPosition, ll multiplier) {
    if (startingPosition < 0 || startingPosition >= clockSize || desiredPosition < 0 || desiredPosition >= clockSize) {
        throw invalid_argument("stepsToReachClockPositionByMultiplying: needs both positions in 0 to clockSize - 1");
    }
    ll mod = clockSize, target = desiredPosition;
    multiplier %= mod;
    if (multiplier < 0) {
        multiplier += mod;
    }
    if (startingPosition == target) {
        return 0;
    }
    // while multiplier shares a factor with the clock, take single steps and shrink the clock by that factor
    ll coefficient = startingPosition, steps = 0;
    for (ll g = gcd(multiplier, mod); g != 1; g = gcd(multiplier, mod)) {
        if (target % g) {
            return -1;
        }
        target /= g;
        mod /= g;
        steps++;
        coefficient = (__int128)coefficient * (multiplier / g) % mod;
        multiplier %= mod;
        if (coefficient == target) {
            return steps;
        }
    }
    // now find the fewest x >= 1 with coefficient * multiplier^x landing on target: jumps of size jump, then small steps
    ll jump = (ll)sqrtl((long double)mod) + 1;
    unordered_map<ull, ll, SplitMixHashForClock> smallSteps;
    smallSteps.reserve(2 * jump);
    ll value = target;
    for (ll j = 0; j < jump; j++) {
        smallSteps[value] = j;  // later (bigger) j wins, which gives the smaller answer
        value = (__int128)value * multiplier % mod;
    }
    ll jumpMultiplier = powModForClock(multiplier, jump, mod);
    value = coefficient;
    for (ll i = 1; i <= jump; i++) {
        value = (__int128)value * jumpMultiplier % mod;
        auto it = smallSteps.find(value);
        if (it != smallSteps.end()) {
            return steps + i * jump - it->second;
        }
    }
    return -1;
}
// @endif

// @if stepsToReachClockPositionByMultiplyingStartingAt1 stepsUntilBackAt1ByMultiplying
// same, but starting at position 1
// stepsToReachClockPositionByMultiplyingStartingAt1(7, 6, 3) -> 3      1 -> 3 -> 2 -> 6
// stepsToReachClockPositionByMultiplyingStartingAt1(7, 1, 3) -> 0      already there
// stepsToReachClockPositionByMultiplyingStartingAt1(8, 3, 2) -> -1     1 -> 2 -> 4 -> 0 -> 0 -> ...
// O(sqrt(clockSize)) time and space
ll stepsToReachClockPositionByMultiplyingStartingAt1(ll clockSize, ll desiredPosition, ll multiplier) {
    if (desiredPosition < 0 || desiredPosition >= clockSize) {
        throw invalid_argument("stepsToReachClockPositionByMultiplyingStartingAt1: needs 0 <= desiredPosition < clockSize");
    }
    return stepsToReachClockPositionByMultiplying(clockSize, 1 % clockSize, desiredPosition, multiplier);
}
// @endif

// @if stepsUntilBackAt1ByMultiplying
// fewest steps (at least 1) of multiplying by multiplier to get the hand back to position 1, or -1 if it never comes
// back (when multiplier shares a factor with clockSize)
// stepsUntilBackAt1ByMultiplying(7, 3) -> 6     1 -> 3 -> 2 -> 6 -> 4 -> 5 -> 1
// stepsUntilBackAt1ByMultiplying(7, 2) -> 3     1 -> 2 -> 4 -> 1
// stepsUntilBackAt1ByMultiplying(8, 2) -> -1
// O(sqrt(clockSize)) time and space
ll stepsUntilBackAt1ByMultiplying(ll clockSize, ll multiplier) {
    if (clockSize < 1) throw invalid_argument("stepsUntilBackAt1ByMultiplying: needs clockSize >= 1");
    if (clockSize == 1) {
        return 1;
    }
    multiplier %= clockSize;
    if (multiplier < 0) {
        multiplier += clockSize;
    }
    if (gcd(multiplier, clockSize) != 1) {
        return -1;
    }
    // one step short of 1 is the position that multiplier takes to 1: the steps of size multiplier that land on 1
    ll oneStepShort = stepsToReachClockPositionStartingAt0(clockSize, 1, multiplier);
    return 1 + stepsToReachClockPositionByMultiplyingStartingAt1(clockSize, oneStepShort, multiplier);
}
// @endif

// @if positionAfterMultiplyingPowerTimes
// where the hand ends up, starting at position 1 and multiplying by multiplier base^exponent times (0^0 = 1)
// for any clock, any multiplier (not just ones that share no factor with clockSize); needs clockSize < 2^62
// positionAfterMultiplyingPowerTimes(1000000007, 2, 3, 4) -> 2^81 % 1000000007
// positionAfterMultiplyingPowerTimes(12, 2, 10, 18) -> 4    2^(10^18) % 12
// positionAfterMultiplyingPowerTimes(7, 3, 5, 1) -> 5       plain multiplying 5 times: 3^5 % 7
// O(sqrt(clockSize) + log(exponent))
ll positionAfterMultiplyingPowerTimes(ll clockSize, ll multiplier, ll base, ll exponent) {
    if (clockSize < 1 || base < 0 || exponent < 0) {
        throw invalid_argument("positionAfterMultiplyingPowerTimes: needs clockSize >= 1, base >= 0, exponent >= 0");
    }
    // the number of steps exactly, if it's below 64
    __int128 steps = 1;
    for (ll i = 0; i < exponent; i++) {
        steps *= base;
        if (steps >= 64 || steps == 0) break;
    }
    if (steps < 64) {
        return powModForClock(multiplier, (ll)steps, clockSize);
    }
    // past the first 63 steps the hand is on its loop, and the loop length divides cycleLength, so drop full loops
    ll cycleLength = clockSize, rest = clockSize;
    for (ll p = 2; (__int128)p * p <= rest; p++) {
        if (rest % p == 0) {
            while (rest % p == 0) {
                rest /= p;
            }
            cycleLength -= cycleLength / p;
        }
    }
    if (rest > 1) {
        cycleLength -= cycleLength / rest;
    }
    return powModForClock(multiplier, powModForClock(base, exponent, cycleLength) + cycleLength, clockSize);
}
// @endif

// @if express
// up to two ways to make amount, each as {copies of a, copies of b}:
// {{fewest a}, {fewest b}}, or just one if they're the same way, or {} if amount can't be made
// express(5, 7, 74) -> {{5, 7}, {12, 2}}   5*5 + 7*7, and 12*5 + 2*7
// express(5, 7, 39) -> {{5, 2}}            the only way
// express(5, 7, 23) -> {}
// every other way lies between the two: keep trading b / gcd copies of a for a / gcd copies of b
// O(log(min(a, b)))
vector<pair<ll, ll>> express(ll a, ll b, ll amount) {
    if (a < 1 || b < 1) throw invalid_argument("express: needs a >= 1 and b >= 1");
    if (amount < 0) {
        return {};
    }
    ll fewestB = stepsToReachClockPositionStartingAt0(a, amount % a, b);
    if (fewestB == -1 || (__int128)fewestB * b > amount) {
        return {};
    }
    ll fewestA = stepsToReachClockPositionStartingAt0(b, amount % b, a);
    pair<ll, ll> withFewestA = {fewestA, (amount - fewestA * a) / b};
    pair<ll, ll> withFewestB = {(amount - fewestB * b) / a, fewestB};
    if (withFewestA == withFewestB) {
        return {withFewestA};
    }
    return {withFewestA, withFewestB};
}
// @endif

// @if expressAnyIntegers
// like express, but copies can be negative (a negative count means taking some away): every way to make amount,
// as {{x, y}, {stepX, stepY}} with x the fewest non-negative copies of a, or {} if amount can't be made
// a * x + b * y == amount, and every other way is {x + k * stepX, y + k * stepY} for any integer k
// (the trade: stepX = b / gcd copies of a are worth exactly a / gcd copies of b)
// expressAnyIntegers(5, 7, 1) -> {{3, -2}, {7, -5}}     5*3 - 7*2 = 1
// expressAnyIntegers(6, 10, 4) -> {{4, -2}, {5, -3}}    6*4 - 10*2 = 4
// expressAnyIntegers(6, 10, 5) -> {}                    5 isn't a multiple of gcd 2
// O(log(min(a, b)))
vector<pair<ll, ll>> expressAnyIntegers(ll a, ll b, ll amount) {
    if (a < 1 || b < 1) throw invalid_argument("expressAnyIntegers: needs a >= 1 and b >= 1");
    ll x = stepsToReachClockPositionStartingAt0(b, (amount % b + b) % b, a);
    if (x == -1) {
        return {};
    }
    ll g = gcd(a, b);
    return {{x, (ll)(((__int128)amount - (__int128)x * a) / b)}, {b / g, -(a / g)}};
}
// @endif

// @if coinsCanExpress coinsExpress coinsLargestInexpressible coinsCountInexpressible
// The same questions for any amount of numbers.
//
// FrobeniusCoins coins({6, 10, 15});
//
// @endif
// @if coinsCanExpress
// coins.canExpress(37) -> true
// coins.canExpress(29) -> false
//
// @endif
// @if coinsExpress
// coins.express(37) -> {2, 1, 1}   2*6 + 1*10 + 1*15, in the order you passed the numbers
// coins.express(29) -> {}
//
// @endif
// @if coinsLargestInexpressible
// coins.largestInexpressible() -> 29
//
// @endif
// @if coinsCountInexpressible
// coins.countInexpressible() -> 15
//
// @endif
// @if coinsCanExpress coinsExpress coinsLargestInexpressible coinsCountInexpressible
struct FrobeniusCoins {
    vector<ll> nums;
    ll smallest;
    vector<ll> smallestTotal;  // [r] = smallest amount that can be made with remainder r mod the smallest number
    // @if coinsExpress
    vector<int> lastUsed;  // [r] = index of the last number added to get smallestTotal[r]
    // @endif
    // @if coinsLargestInexpressible
    ll largest;
    // @endif
    // @if coinsCountInexpressible
    ll count = 0;
    // @endif

    // O(nums.size() * min(nums)) time, O(nums.size() + min(nums)) space; needs min(nums) * max(nums) < 2^62
    explicit FrobeniusCoins(const vector<ll>& nums) : nums(nums) {
        if (nums.empty() || *min_element(nums.begin(), nums.end()) < 1) {
            throw invalid_argument("FrobeniusCoins: needs at least one number, all >= 1");
        }
        smallest = *min_element(nums.begin(), nums.end());
        smallestTotal.assign(smallest, INF);
        smallestTotal[0] = 0;
        // @if coinsExpress
        lastUsed.assign(smallest, -1);
        // @endif
        for (int i = 0; i < (int)nums.size(); i++) {
            ll step = nums[i] % smallest;
            if (step == 0) continue;
            ll loops = gcd(step, smallest);
            for (ll start = 0; start < loops; start++) {
                // stepping by nums[i] loops around these remainders; two laps settle the loop from any start
                ll remainder = start;
                for (ll moves = 2 * (smallest / loops); moves > 0; moves--) {
                    ll total = smallestTotal[remainder] == INF ? INF : smallestTotal[remainder] + nums[i];
                    remainder += step;
                    if (remainder >= smallest) remainder -= smallest;
                    if (total < smallestTotal[remainder]) {
                        smallestTotal[remainder] = total;
                        // @if coinsExpress
                        lastUsed[remainder] = i;
                        // @endif
                    }
                }
            }
        }
        // @if coinsLargestInexpressible
        largest = *max_element(smallestTotal.begin(), smallestTotal.end());
        if (largest != INF) largest -= smallest;
        // @endif
        // @if coinsCountInexpressible
        for (ll total : smallestTotal) {
            if (total == INF) {
                count = INF;
                break;
            }
            count += total / smallest;
        }
        // @endif
    }

    // @if coinsCanExpress
    // O(1) -- true if amount can be made
    bool canExpress(ll amount) const {
        return amount >= 0 && smallestTotal[amount % smallest] != INF && smallestTotal[amount % smallest] <= amount;
    }

    // @endif
    // @if coinsExpress
    // O(nums.size() + min(nums)) -- copies of each number, in the order passed in, or {} if amount can't be made
    // of all the ways, gives one using as many copies of the smallest number as possible
    vector<ll> express(ll amount) const {
        if (amount < 0 || smallestTotal[amount % smallest] == INF || smallestTotal[amount % smallest] > amount) {
            return {};
        }
        vector<ll> copies(nums.size());
        ll remainder = amount % smallest;
        copies[min_element(nums.begin(), nums.end()) - nums.begin()] = (amount - smallestTotal[remainder]) / smallest;
        while (remainder) {
            int i = lastUsed[remainder];
            copies[i]++;
            remainder -= nums[i] % smallest;
            if (remainder < 0) remainder += smallest;
        }
        return copies;
    }

    // @endif
    // @if coinsLargestInexpressible
    // O(1) -- largest amount that can't be made; -1 if all can, INF if all the numbers share a factor
    ll largestInexpressible() const {
        return largest;
    }

    // @endif
    // @if coinsCountInexpressible
    // O(1) -- how many amounts can't be made; INF if all the numbers share a factor
    ll countInexpressible() const {
        return count;
    }

    // @endif
};
// @endif
