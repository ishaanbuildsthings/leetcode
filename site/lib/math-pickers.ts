import type { PickerOpGroup } from "@/components/OpPicker";
import type { FillIn } from "@/components/TemplatePicker";

// The Math tab's two op pickers (templates/ultimate-template-tool/combinatorics/ModCalc.* and Fibonacci.*): one row per op,
// with a worked example. Costs are in the op's own argument names.
export const MATH_GITHUB = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/combinatorics/";

const PRIME = "mod must be prime";

export const MODCALC_GROUPS: PickerOpGroup[] = [
  {
    title: "Factorials and choosing",
    setup: { call: "calc = ModCalc()  or  calc = ModCalc(mod=998244353)", returns: "mod 10^9 + 7 unless you pass one; builds nothing: the factorial tables grow lazily inside the calls", cost: "1" },
    ops: [
      { id: "getFactorialWithMod", call: "getFactorialWithMod(x)", returns: "x! % mod", example: "getFactorialWithMod(5) -> 120", note: "0 once x >= mod; works for any mod", cost: "1 amortized", grows: "bigger x" },
      { id: "getInverseFactorialWithMod", call: "getInverseFactorialWithMod(x)", returns: "1 / x! % mod", example: "getInverseFactorialWithMod(5) -> 808333339 (that times 120 is 1 mod 1e9 + 7)", note: `needs x < mod; ${PRIME}`, cost: "1 amortized", grows: "bigger x" },
      { id: "nChooseKWithMod", call: "nChooseKWithMod(n, k)", returns: "ways to pick k of n, order ignored", example: "nChooseKWithMod(5, 2) -> 10", note: `0 if k < 0 or k > n; ${PRIME}`, cost: "1 amortized", grows: "bigger n (k doesn't matter)" },
      { id: "nPermuteKWithMod", call: "nPermuteKWithMod(n, k)", returns: "ways to pick k of n in order", example: "nPermuteKWithMod(5, 2) -> 20", note: `0 if k < 0 or k > n; ${PRIME}`, cost: "1 amortized", grows: "bigger n (k doesn't matter)" },
      { id: "interleaveTwoSequencesWithMod", call: "interleaveTwoSequencesWithMod(length1, length2)", returns: "ways to merge them, each keeping its order", example: "interleaveTwoSequencesWithMod(2, 1) -> 3 (aab, aba, baa)", note: PRIME, cost: "1 amortized", grows: "bigger length1 + length2" },
    ],
  },
  {
    title: "Putting items into buckets (no Stirling)",
    setup: { call: "calc = ModCalc()  or  calc = ModCalc(mod=998244353)", returns: "mod 10^9 + 7 unless you pass one; builds nothing: the factorial tables grow lazily inside the calls", cost: "1" },
    ops: [
      {
        id: "waysToPutIdenticalItemsIntoDistinctBucketsWithMod",
        call: "waysToPutIdenticalItemsIntoDistinctBucketsWithMod(items, buckets, allowEmptyBuckets: bool — required)",
        returns: "count",
        example: "(3, 2, True) -> 4: 3+0, 2+1, 1+2, 0+3;  (3, 2, False) -> 2: 2+1, 1+2",
        note: `stars and bars; ${PRIME}`,
        cost: "1 amortized",
        grows: "bigger items + buckets",
      },
      {
        id: "waysToPutDistinctItemsIntoDistinctBucketsWithMod",
        call: "waysToPutDistinctItemsIntoDistinctBucketsWithMod(items, buckets, allowEmptyBuckets: bool — required)",
        returns: "count",
        example: "(3, 2, True) -> 8 (2^3);  (3, 2, False) -> 6",
        note: "O(log items) with empty buckets allowed (any mod); O(buckets * log items) without (mod must be prime)",
        cost: "buckets*log(items)",
        grows: "bigger buckets (already inside this cost)",
      },
    ],
  },
  {
    title: "Mod arithmetic",
    setup: { call: "calc = ModCalc()  or  calc = ModCalc(mod=998244353)", returns: "mod 10^9 + 7 unless you pass one; builds nothing", cost: "1" },
    ops: [
      { id: "modPow", call: "modPow(base, exponent)", returns: "base^exponent % mod", example: "modPow(2, 10) -> 1024", note: "works for any mod", cost: "log(exponent)" },
      { id: "modInv", call: "modInv(x)", returns: "1 / x % mod", example: "modInv(2) -> 500000004 (that times 2 is 1 mod 1e9 + 7)", note: `x must not be a multiple of mod; ${PRIME}`, cost: "log(mod)" },
    ],
  },
];

export const FIBONACCI_GROUPS: PickerOpGroup[] = [
  {
    title: "",
    ops: [
      { id: "getXthFib", call: "getXthFib(x)", returns: "the xth Fibonacci number, 1-indexed", example: "getXthFib(1) -> 0, getXthFib(2) -> 1, getXthFib(10) -> 34", note: "needs x >= 1; C++ overflows past x = 94", cost: "log(x)" },
      { id: "getXthFibMod", call: "getXthFibMod(x, mod)", returns: "getXthFib(x) % mod", example: "getXthFibMod(10, 7) -> 6", note: "needs x >= 1; any mod", cost: "log(x)" },
      { id: "isFib", call: "isFib(x)", returns: "True if x is a Fibonacci number", example: "isFib(21) -> True, isFib(22) -> False", cost: "1" },
      { id: "getFibList", call: "getFibList(n)", returns: "every Fibonacci number <= n, in order", example: "getFibList(10) -> [0, 1, 1, 2, 3, 5, 8]", note: "[] if n < 0", cost: "log(n)" },
    ],
  },
];

// Stirling numbers (Stirling.*): the same two counts from a formula (nothing built, each call pays) or a growing table
// (each call is a lookup once the table covers it)
const BOTH = [
  {
    suffix: "Identical",
    method: "waysToPutDistinctItemsIntoIdenticalBucketsWithMod",
    example: "(3, 2, False) -> 3: {a}{bc}, {b}{ac}, {c}{ab};  (3, 2, True) -> 4: those, plus {abc}{}",
  },
  {
    suffix: "Distinct",
    method: "waysToPutDistinctItemsIntoDistinctBucketsWithMod",
    example: "(3, 2, False) -> 6;  (3, 2, True) -> 8 (2^3)",
  },
];
export const STIRLING_GROUPS: PickerOpGroup[] = [
  {
    title: "StirlingByFormula: every call pays, no table to build",
    setup: { call: "calc = StirlingByFormula()  or  calc = StirlingByFormula(mod=998244353)", returns: "mod 10^9 + 7 unless you pass one (must be prime)", cost: "1" },
    ops: BOTH.map((o) => ({
      id: `formula${o.suffix}`,
      call: `${o.method}(items, buckets, allowEmptyBuckets: bool — required)`,
      returns: "count",
      example: o.example,
      note: `buckets * log items on every call; needs buckets < mod; ${PRIME}`,
      cost: "buckets*log(items)",
      grows: "bigger buckets (already inside this cost)",
    })),
  },
  {
    title: "StirlingByTable: grows lazily with the calls you make, then every call is a lookup",
    setup: { call: "calc = StirlingByTable()  or  calc = StirlingByTable(mod=1000)", returns: "mod 10^9 + 7 unless you pass one (any mod); builds nothing: the table grows lazily inside the calls", cost: "1" },
    ops: BOTH.map((o) => ({
      id: `table${o.suffix}`,
      call: `${o.method}(items, buckets, allowEmptyBuckets: bool — required)`,
      returns: "count",
      example: o.example,
      note: "growing costs largest items * largest buckets in total over all calls, and that much memory; a call the table already covers is O(1); works for any mod",
      cost: "1 amortized",
      grows: "bigger items or bigger buckets",
    })),
  },
];

// Which amounts copies of some numbers can add up to (ChickenMcNugget.*): plain functions for two numbers, the
// FrobeniusCoins class (one table, then lookups) for any amount of them
const COINS_SETUP = {
  call: "coins = FrobeniusCoins([6, 10, 15])",
  returns: "builds the table once (1 or more nums, all nums >= 1)",
  cost: "len(nums)*min(nums)",
};
export const CHICKEN_MCNUGGET_GROUPS: PickerOpGroup[] = [
  {
    title: "Two numbers",
    ops: [
      { id: "largestInexpressible", call: "largestInexpressible(a, b)", returns: "largest amount you can't make (a, b >= 1)", example: "largestInexpressible(5, 7) -> 23", note: "infinity if a and b share a factor; -1 if every amount can be made (a or b is 1)", cost: "log(min(a, b))" },
      { id: "countInexpressible", call: "countInexpressible(a, b)", returns: "how many amounts you can't make (a, b >= 1)", example: "countInexpressible(5, 7) -> 12", note: "infinity if a and b share a factor", cost: "log(min(a, b))" },
      { id: "largestInexpressibleMultipleOfGcd", call: "largestInexpressibleMultipleOfGcd(a, b)", returns: "largest multiple of gcd(a, b) you can't make (a, b >= 1)", example: "largestInexpressibleMultipleOfGcd(6, 10) -> 14 (16, 18, 20, ... can all be made)", note: "never infinite; -1 if every multiple can be made", cost: "log(min(a, b))" },
      { id: "express", call: "express(a, b, amount)", returns: "up to two ways, as (copies of a, copies of b) (a, b >= 1, amount >= 0)", example: "express(5, 7, 74) -> [(5, 7), (12, 2)], express(5, 7, 39) -> [(5, 2)], express(5, 7, 23) -> []", note: "the way with the fewest a, then the way with the fewest b; just one if they're the same; empty if it can't be made", cost: "log(min(a, b))" },
      { id: "expressAnyIntegers", call: "expressAnyIntegers(a, b, amount)", returns: "every way with negative copies allowed, as [(x, y), (stepX, stepY)] (a, b >= 1)", example: "expressAnyIntegers(5, 7, 1) -> [(3, -2), (7, -5)], expressAnyIntegers(6, 10, 5) -> []", note: "x is the fewest non-negative copies of a; every other way adds k * (stepX, stepY), trading b / gcd copies of a for a / gcd copies of b; empty if gcd doesn't divide amount", cost: "log(min(a, b))" },
    ],
  },
  {
    title: "Addition clock",
    ops: [
      { id: "stepsToReachClockPositionStartingAt0", call: "stepsToReachClockPositionStartingAt0(clockSize, desiredPosition, stepSize)", returns: "fewest steps to land on it (clockSize >= 1, 0 <= desiredPosition < clockSize, any stepSize)", example: "stepsToReachClockPositionStartingAt0(5, 1, 7) -> 3 (0, 2, 4, 1)", note: "None (C++: -1) if it's never reached", cost: "log(clockSize)" },
      { id: "stepsToReachClockPosition", call: "stepsToReachClockPosition(clockSize, startingPosition, desiredPosition, stepSize)", returns: "fewest steps to land on it from startingPosition (clockSize >= 1, 0 <= startingPosition, desiredPosition < clockSize, any stepSize)", example: "stepsToReachClockPosition(5, 2, 1, 7) -> 2 (2, 4, 1)", note: "None (C++: -1) if it's never reached", cost: "log(clockSize)" },
      { id: "stepsUntilBackAt0", call: "stepsUntilBackAt0(clockSize, stepSize)", returns: "fewest steps (at least 1) to get back to 0 (clockSize >= 1, any stepSize)", example: "stepsUntilBackAt0(12, 10) -> 6 (only the 6 even positions are visited)", note: "always clockSize / gcd(clockSize, stepSize)", cost: "log(clockSize)" },
    ],
  },
  {
    title: "Multiplication clock",
    titleNote: "each step multiplies the position of the hand by multiplier",
    ops: [
      { id: "stepsToReachClockPositionByMultiplyingStartingAt1", call: "stepsToReachClockPositionByMultiplyingStartingAt1(clockSize, desiredPosition, multiplier)", returns: "fewest steps to land on it (clockSize >= 1, 0 <= desiredPosition < clockSize, any multiplier)", example: "stepsToReachClockPositionByMultiplyingStartingAt1(7, 6, 3) -> 3 (1, 3, 2, 6)", note: "None (C++: -1) if it's never reached; this is discrete log (baby-step giant-step), works even when multiplier shares a factor with clockSize", cost: "sqrt(clockSize) time and space" },
      { id: "stepsToReachClockPositionByMultiplying", call: "stepsToReachClockPositionByMultiplying(clockSize, startingPosition, desiredPosition, multiplier)", returns: "fewest steps to land on it from startingPosition (clockSize >= 1, 0 <= startingPosition, desiredPosition < clockSize, any multiplier)", example: "stepsToReachClockPositionByMultiplying(7, 2, 5, 3) -> 3 (2, 6, 4, 5)", note: "None (C++: -1) if it's never reached; a start that shares a factor with clockSize can never reach a position that doesn't", cost: "sqrt(clockSize) time and space" },
      { id: "stepsUntilBackAt1ByMultiplying", call: "stepsUntilBackAt1ByMultiplying(clockSize, multiplier)", returns: "fewest steps (at least 1) to get back to 1 (clockSize >= 1, any multiplier)", example: "stepsUntilBackAt1ByMultiplying(7, 2) -> 3 (1, 2, 4, 1)", note: "None (C++: -1) if multiplier shares a factor with clockSize (it never comes back)", cost: "sqrt(clockSize) time and space" },
      { id: "positionAfterMultiplyingPowerTimes", call: "positionAfterMultiplyingPowerTimes(clockSize, multiplier, base, exponent)", returns: "where the hand ends up after multiplying base^exponent times (clockSize >= 1, 0^0 = 1)", example: "positionAfterMultiplyingPowerTimes(12, 2, 10, 18) -> 4 (2^(10^18) % 12)", note: "any clock and any multiplier, not just coprime ones", cost: "sqrt(clockSize) + log(exponent)" },
    ],
  },
  {
    title: "Any amount of numbers",
    titleNote: "pass in a list nums",
    titleCost: "Preprocessing: O(len(nums) · min(nums))",
    setup: COINS_SETUP,
    ops: [
      { id: "coinsCanExpress", call: "canExpress(amount)", returns: "can you reach amount by adding up nums, reusing each as often as you like? (all nums >= 1, amount >= 0)", example: "nums = [6, 10, 15]: canExpress(37) -> True (6 + 6 + 10 + 15), canExpress(29) -> False", cost: "1" },
      { id: "coinsExpress", call: "express(amount)", returns: "copies of each number, in the order passed in (all nums >= 1, amount >= 0)", example: "express(37) -> [2, 1, 1] (2*6 + 1*10 + 1*15)", note: "None (C++: empty) if it can't be made; gives a way with as many copies of the smallest number as possible", cost: "len(nums)+min(nums)" },
      { id: "coinsLargestInexpressible", call: "largestInexpressible()", returns: "largest amount you can't make (all nums >= 1)", example: "largestInexpressible() -> 29", note: "infinity if all the numbers share a factor; -1 if every amount can be made", cost: "1" },
      { id: "coinsCountInexpressible", call: "countInexpressible()", returns: "how many amounts you can't make (all nums >= 1)", example: "countInexpressible() -> 15", note: "infinity if all the numbers share a factor", cost: "1" },
    ],
  },
];

// Small one-function templates on the Math tab.
export const CEIL_DIV: FillIn[] = [
  {
    label: "ceilDiv(a, b) O(1)",
    title: "ceil(a / b), exact for any signs and sizes, no floats (math.ceil(a / b) is wrong past about 2^53)",
    folder: "_combinatorics",
    file: "ceilDiv",
    ops: [["ceilDiv(a, b) -> ceil(a / b); ceilDiv(-7, 2) -> -3", "1"]],
    githubUrl: MATH_GITHUB,
  },
];
