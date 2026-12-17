// Template by https://github.com/ishaanbuildsthings
// https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/ChickenMcNugget.cpp
// Which amounts can be made by adding up copies of some positive numbers (0 copies is fine, so 0 can always be made)?
#include <bits/stdc++.h>
using namespace std;
using ll = long long;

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

// @if stepsToReachClockPositionStartingAt0 stepsToReachClockPosition express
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
