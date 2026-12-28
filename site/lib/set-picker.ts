// The ordered-multiset picker: operations, structure types and template shape. Shared picker types and formatting
// live in ./template-picker.
import type {
  MemoryBreakdown,
  PickerOpGroup,
  TemplateLang,
} from "./template-picker";

export type SetOpId =
  | "add"
  | "addCount"
  | "remove"
  | "removeCount"
  | "removeAll"
  | "popMin"
  | "popMax"
  | "pop"
  | "clear"
  | "removeInValRange"
  | "removeSmallestK"
  | "removeLargestK"
  | "sumAbsDiffToMedian"
  | "sumAbsDiffToX"
  | "medianLow"
  | "medianHigh"
  | "size"
  | "min"
  | "max"
  | "mex"
  | "sumAll"
  | "countDistinct"
  | "mode"
  | "minAdjacentDiff"
  | "maxXorAgainstX"
  | "minXorAgainstX"
  | "kthXor"
  | "countXorLtK"
  | "countXorLteK"
  | "countXorGtK"
  | "countXorGteK"
  | "largestXorLtK"
  | "largestXorLteK"
  | "smallestXorGtK"
  | "smallestXorGteK"
  | "mexXor"
  | "sumXor"
  | "maxXorWithVLtM"
  | "maxXorWithVLteM"
  | "maxXorWithVGtM"
  | "maxXorWithVGteM"
  | "minXorWithVLtM"
  | "minXorWithVLteM"
  | "minXorWithVGtM"
  | "minXorWithVGteM"
  | "maxXorWithVInValRange"
  | "minXorWithVInValRange"
  | "xorAll"
  | "maxGap"
  | "kth"
  | "sumSmallestK"
  | "sumLargestK"
  | "sumKthSmallestRange"
  | "sumKthLargestRange"
  | "count"
  | "firstIndex"
  | "lastIndex"
  | "countLtX"
  | "countLteX"
  | "countGtX"
  | "countGteX"
  | "largestLteX"
  | "smallestGteX"
  | "largestLtX"
  | "smallestGtX"
  | "countInValRange"
  | "countDistinctInValRange"
  | "sumLtX"
  | "sumLteX"
  | "sumGtX"
  | "sumGteX"
  | "sumInValRange"
  | "xorOfAll"
  | "xorOfLtX"
  | "xorOfLteX"
  | "xorOfGtX"
  | "xorOfGteX"
  | "xorOfInValRange"
  | "xorOfSmallestK"
  | "xorOfLargestK"
  | "xorOfKthSmallestRange"
  | "xorOfKthLargestRange"
  | "orOfAll"
  | "orOfLtX"
  | "orOfLteX"
  | "orOfGtX"
  | "orOfGteX"
  | "orOfInValRange"
  | "orOfSmallestK"
  | "orOfLargestK"
  | "orOfKthSmallestRange"
  | "orOfKthLargestRange"
  | "andOfAll"
  | "andOfLtX"
  | "andOfLteX"
  | "andOfGtX"
  | "andOfGteX"
  | "andOfInValRange"
  | "andOfSmallestK"
  | "andOfLargestK"
  | "andOfKthSmallestRange"
  | "andOfKthLargestRange"
  | "lcmAllMod"
  | "gcdOfAll"
  | "gcdOfLtX"
  | "gcdOfLteX"
  | "gcdOfGtX"
  | "gcdOfGteX"
  | "gcdOfInValRange"
  | "gcdOfSmallestK"
  | "gcdOfLargestK"
  | "gcdOfKthSmallestRange"
  | "gcdOfKthLargestRange"
  | "lcmOfAll"
  | "lcmOfLtX"
  | "lcmOfLteX"
  | "lcmOfGtX"
  | "lcmOfGteX"
  | "lcmOfInValRange"
  | "lcmOfSmallestK"
  | "lcmOfLargestK"
  | "lcmOfKthSmallestRange"
  | "lcmOfKthLargestRange"
  | "shiftAll"
  | "maxFreq"
  | "minFreq"
  | "valuesWithMaxFreq"
  | "valuesWithMinFreq";

export const SET_OP_GROUPS: PickerOpGroup[] = [
  {
    id: "updates",
    title: "Add / remove",
    tiers: [
      {
        kind: "common",
        ops: [
          { id: "add", signature: "add(x)", description: "Add one copy of x" },
          {
            id: "remove",
            signature: "remove(x)",
            description: "Remove one copy of x (if present)",
          },
          {
            id: "popMin",
            signature: "popMin()",
            description: "Remove and return the smallest value",
          },
          {
            id: "popMax",
            signature: "popMax()",
            description: "Remove and return the largest value",
          },
          {
            id: "pop",
            signature: "pop(i)",
            description:
              "Remove and return the value at sorted position i, 0-indexed: pop(0) removes the min",
          },
          {
            id: "clear",
            signature: "clear()",
            description:
              "Empty it, to reuse instead of building a new one (no other op pays for this)",
          },
        ],
      },
      {
        kind: "uncommon",
        ops: [
          {
            id: "addCount",
            signature: "addCount(val, cnt)",
            description: "Add cnt copies of val",
          },
          {
            id: "removeCount",
            signature: "removeCount(val, cnt)",
            description: "Remove up to cnt copies of val",
          },
          {
            id: "removeAll",
            signature: "removeAll(val)",
            description: "Remove every copy of val",
          },
          {
            id: "removeInValRange",
            signature: "removeInValRange(lo, hi)",
            description: "Remove every value in [lo, hi]",
          },
          {
            id: "removeSmallestK",
            signature: "removeSmallestK(k)",
            description: "Remove the k smallest values (copies count)",
          },
          {
            id: "removeLargestK",
            signature: "removeLargestK(k)",
            description: "Remove the k largest values (copies count)",
          },
          {
            id: "xorAll",
            signature: "xorAll(y)",
            description: "Replace every value v by v ^ y",
          },
          {
            id: "shiftAll",
            signature: "shiftAll(d)",
            description: "Add d to every value (d may be negative)",
          },
        ],
      },
    ],
  },
  {
    id: "whole",
    title: "Whole set",
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "size",
            signature: "size()",
            description: "How many values (copies count)",
          },
          { id: "min", signature: "min()", description: "Smallest value" },
          { id: "max", signature: "max()", description: "Largest value" },
          {
            id: "sumAll",
            signature: "sumAll()",
            description: "Sum of all values",
          },
          {
            id: "mode",
            signature: "mode()",
            description: "(most frequent value, its count)",
          },
          {
            id: "countDistinct",
            signature: "countDistinct()",
            description: "How many distinct values",
          },
          {
            id: "mex",
            signature: "mex()",
            description: "Smallest non-negative integer not in the set",
          },
        ],
      },
    ],
  },
  {
    id: "frequency",
    title: "Frequency",
    tiers: [
      {
        kind: "topic",
        ops: [
          { id: "maxFreq", signature: "maxFreq()", description: "How many copies the most frequent value has" },
          { id: "minFreq", signature: "minFreq()", description: "How many copies the least frequent value has" },
          { id: "valuesWithMaxFreq", signature: "valuesWithMaxFreq()", description: "Every value tied for the most copies" },
          { id: "valuesWithMinFreq", signature: "valuesWithMinFreq()", description: "Every value tied for the fewest copies" },
        ],
      },
    ],
  },
  {
    id: "rank",
    title: "By rank",
    tiers: [
      {
        kind: "common",
        ops: [
          {
            id: "kth",
            signature: "kth(i)",
            description:
              "Value at sorted position i, 0-indexed: kth(0) is the min, kth(size − 1) the max",
          },
        ],
      },
      {
        kind: "uncommon",
        ops: [
          {
            id: "firstIndex",
            signature: "firstIndex(x)",
            description:
              "Position of the first copy of x in sorted order (0-indexed), or -1 if x isn't in the set",
          },
          {
            id: "lastIndex",
            signature: "lastIndex(x)",
            description:
              "Position of the last copy of x in sorted order (0-indexed), or -1 if x isn't in the set",
          },
        ],
      },
    ],
  },
  {
    id: "value",
    title: "By value",
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "count",
            signature: "count(x)",
            description: "How many copies of x",
          },
          {
            id: "countLtX",
            signature: "countLtX(x)",
            description: "How many values < x",
          },
          {
            id: "countLteX",
            signature: "countLteX(x)",
            description: "How many values ≤ x",
          },
          {
            id: "largestLtX",
            signature: "largestLtX(x)",
            description: "Largest value < x",
          },
          {
            id: "largestLteX",
            signature: "largestLteX(x)",
            description: "Largest value ≤ x (floor)",
          },
          {
            id: "smallestGtX",
            signature: "smallestGtX(x)",
            description: "Smallest value > x",
          },
          {
            id: "smallestGteX",
            signature: "smallestGteX(x)",
            description: "Smallest value ≥ x (ceiling)",
          },
          {
            id: "countGtX",
            signature: "countGtX(x)",
            description: "How many values > x",
          },
          {
            id: "countGteX",
            signature: "countGteX(x)",
            description: "How many values ≥ x",
          },
          {
            id: "countInValRange",
            signature: "countInValRange(lo, hi)",
            description: "How many values in [lo, hi]",
          },
          {
            id: "countDistinctInValRange",
            signature: "countDistinctInValRange(lo, hi)",
            description: "How many distinct values in [lo, hi]",
          },
        ],
      },
    ],
  },
  {
    id: "sums",
    title: "Sums",
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "sumSmallestK",
            signature: "sumSmallestK(k)",
            description:
              "Sum of the k smallest values; k is a count: k = 0 → none (0), k = 1 → just the smallest",
          },
          {
            id: "sumLargestK",
            signature: "sumLargestK(k)",
            description:
              "Sum of the k largest values; k is a count: k = 0 → none (0), k = 1 → just the largest",
          },
          {
            id: "sumLtX",
            signature: "sumLtX(x)",
            description: "Sum of the values < x",
          },
          {
            id: "sumLteX",
            signature: "sumLteX(x)",
            description: "Sum of the values ≤ x",
          },
          {
            id: "sumGtX",
            signature: "sumGtX(x)",
            description: "Sum of the values > x",
          },
          {
            id: "sumGteX",
            signature: "sumGteX(x)",
            description: "Sum of the values ≥ x",
          },
          {
            id: "sumInValRange",
            signature: "sumInValRange(lo, hi)",
            description: "Sum of the values in [lo, hi]",
          },
          {
            id: "sumKthSmallestRange",
            signature: "sumKthSmallestRange(kFrom, kTo)",
            description:
              "Sum of the kFrom-th..kTo-th smallest values; 1-indexed ranks, inclusive: (1, 1) = the smallest, (2, 4) = 2nd..4th smallest",
          },
          {
            id: "sumKthLargestRange",
            signature: "sumKthLargestRange(kFrom, kTo)",
            description:
              "Sum of the kFrom-th..kTo-th largest values; 1-indexed ranks, inclusive: (1, 1) = the largest, (5, 8) = 5th..8th largest",
          },
        ],
      },
    ],
  },
  {
    id: "median",
    title: "Median",
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "medianLow",
            signature: "medianLow()",
            description: "Lower median (the ⌈n/2⌉-th smallest)",
          },
          {
            id: "medianHigh",
            signature: "medianHigh()",
            description: "Upper median (the (⌊n/2⌋+1)-th smallest)",
          },
          {
            id: "sumAbsDiffToMedian",
            signature: "sumAbsDiffToMedian()",
            description:
              "Σ|v − median|: min total moves to make all values equal",
          },
          {
            id: "sumAbsDiffToX",
            signature: "sumAbsDiffToX(x)",
            description: "Σ|v − x|: total moves to bring every value to x",
          },
        ],
      },
    ],
  },
  {
    id: "gaps",
    title: "Gaps",
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "minAdjacentDiff",
            signature: "minAdjacentDiff()",
            description:
              "Smallest difference between two values (0 if some value repeats)",
          },
          {
            id: "maxGap",
            signature: "maxGap()",
            description:
              "Largest difference between neighbouring distinct values",
          },
        ],
      },
    ],
  },
  {
    id: "xorOf",
    title: "XOR of values",
    collapsible: true,
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "xorOfAll",
            signature: "xorOfAll()",
            description: "XOR of all values (copies count: an even count cancels)",
          },
          {
            id: "xorOfLtX",
            signature: "xorOfLtX(x)",
            description: "XOR of the values < x",
          },
          {
            id: "xorOfLteX",
            signature: "xorOfLteX(x)",
            description: "XOR of the values ≤ x",
          },
          {
            id: "xorOfGtX",
            signature: "xorOfGtX(x)",
            description: "XOR of the values > x",
          },
          {
            id: "xorOfGteX",
            signature: "xorOfGteX(x)",
            description: "XOR of the values ≥ x",
          },
          {
            id: "xorOfInValRange",
            signature: "xorOfInValRange(lo, hi)",
            description: "XOR of the values in [lo, hi]",
          },
          {
            id: "xorOfSmallestK",
            signature: "xorOfSmallestK(k)",
            description:
              "XOR of the k smallest values; k is a count: k = 0 → none (0), k = 1 → just the smallest",
          },
          {
            id: "xorOfLargestK",
            signature: "xorOfLargestK(k)",
            description:
              "XOR of the k largest values; k is a count: k = 0 → none (0), k = 1 → just the largest",
          },
          {
            id: "xorOfKthSmallestRange",
            signature: "xorOfKthSmallestRange(kFrom, kTo)",
            description:
              "XOR of the kFrom-th..kTo-th smallest values; 1-indexed ranks, inclusive: (1, 1) = the smallest, (2, 4) = 2nd..4th smallest",
          },
          {
            id: "xorOfKthLargestRange",
            signature: "xorOfKthLargestRange(kFrom, kTo)",
            description:
              "XOR of the kFrom-th..kTo-th largest values; 1-indexed ranks, inclusive: (1, 1) = the largest, (5, 8) = 5th..8th largest",
          },
        ],
      },
    ],
  },
  {
    id: "orOf",
    title: "OR of values",
    collapsible: true,
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "orOfAll",
            signature: "orOfAll()",
            description: "OR of all values (0 if empty)",
          },
          {
            id: "orOfLtX",
            signature: "orOfLtX(x)",
            description: "OR of the values < x",
          },
          {
            id: "orOfLteX",
            signature: "orOfLteX(x)",
            description: "OR of the values ≤ x",
          },
          {
            id: "orOfGtX",
            signature: "orOfGtX(x)",
            description: "OR of the values > x",
          },
          {
            id: "orOfGteX",
            signature: "orOfGteX(x)",
            description: "OR of the values ≥ x",
          },
          {
            id: "orOfInValRange",
            signature: "orOfInValRange(lo, hi)",
            description: "OR of the values in [lo, hi]",
          },
          {
            id: "orOfSmallestK",
            signature: "orOfSmallestK(k)",
            description:
              "OR of the k smallest values; k is a count: k = 0 → none (0), k = 1 → just the smallest",
          },
          {
            id: "orOfLargestK",
            signature: "orOfLargestK(k)",
            description:
              "OR of the k largest values; k is a count: k = 0 → none (0), k = 1 → just the largest",
          },
          {
            id: "orOfKthSmallestRange",
            signature: "orOfKthSmallestRange(kFrom, kTo)",
            description:
              "OR of the kFrom-th..kTo-th smallest values; 1-indexed ranks, inclusive: (1, 1) = the smallest, (2, 4) = 2nd..4th smallest",
          },
          {
            id: "orOfKthLargestRange",
            signature: "orOfKthLargestRange(kFrom, kTo)",
            description:
              "OR of the kFrom-th..kTo-th largest values; 1-indexed ranks, inclusive: (1, 1) = the largest, (5, 8) = 5th..8th largest",
          },
        ],
      },
    ],
  },
  {
    id: "andOf",
    title: "AND of values",
    collapsible: true,
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "andOfAll",
            signature: "andOfAll()",
            description: "AND of all values (−1, every bit set, if empty)",
          },
          {
            id: "andOfLtX",
            signature: "andOfLtX(x)",
            description: "AND of the values < x",
          },
          {
            id: "andOfLteX",
            signature: "andOfLteX(x)",
            description: "AND of the values ≤ x",
          },
          {
            id: "andOfGtX",
            signature: "andOfGtX(x)",
            description: "AND of the values > x",
          },
          {
            id: "andOfGteX",
            signature: "andOfGteX(x)",
            description: "AND of the values ≥ x",
          },
          {
            id: "andOfInValRange",
            signature: "andOfInValRange(lo, hi)",
            description: "AND of the values in [lo, hi]",
          },
          {
            id: "andOfSmallestK",
            signature: "andOfSmallestK(k)",
            description:
              "AND of the k smallest values; k is a count: k = 0 → none (−1), k = 1 → just the smallest",
          },
          {
            id: "andOfLargestK",
            signature: "andOfLargestK(k)",
            description:
              "AND of the k largest values; k is a count: k = 0 → none (−1), k = 1 → just the largest",
          },
          {
            id: "andOfKthSmallestRange",
            signature: "andOfKthSmallestRange(kFrom, kTo)",
            description:
              "AND of the kFrom-th..kTo-th smallest values; 1-indexed ranks, inclusive: (1, 1) = the smallest, (2, 4) = 2nd..4th smallest",
          },
          {
            id: "andOfKthLargestRange",
            signature: "andOfKthLargestRange(kFrom, kTo)",
            description:
              "AND of the kFrom-th..kTo-th largest values; 1-indexed ranks, inclusive: (1, 1) = the largest, (5, 8) = 5th..8th largest",
          },
        ],
      },
    ],
  },
  {
    id: "gcdOf",
    title: "gcd of values",
    collapsible: true,
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "gcdOfAll",
            signature: "gcdOfAll()",
            description: "gcd of all values (0 if empty)",
          },
          {
            id: "gcdOfLtX",
            signature: "gcdOfLtX(x)",
            description: "gcd of the values < x (0 if none)",
          },
          {
            id: "gcdOfLteX",
            signature: "gcdOfLteX(x)",
            description: "gcd of the values ≤ x (0 if none)",
          },
          {
            id: "gcdOfGtX",
            signature: "gcdOfGtX(x)",
            description: "gcd of the values > x (0 if none)",
          },
          {
            id: "gcdOfGteX",
            signature: "gcdOfGteX(x)",
            description: "gcd of the values ≥ x (0 if none)",
          },
          {
            id: "gcdOfInValRange",
            signature: "gcdOfInValRange(lo, hi)",
            description: "gcd of the values in [lo, hi] (0 if none)",
          },
          {
            id: "gcdOfSmallestK",
            signature: "gcdOfSmallestK(k)",
            description: "gcd of the k smallest values; k is a count: k = 0 → none (0), k = 1 → just the smallest",
          },
          {
            id: "gcdOfLargestK",
            signature: "gcdOfLargestK(k)",
            description: "gcd of the k largest values; k is a count: k = 0 → none (0), k = 1 → just the largest",
          },
          {
            id: "gcdOfKthSmallestRange",
            signature: "gcdOfKthSmallestRange(kFrom, kTo)",
            description: "gcd of the kFrom-th..kTo-th smallest values; 1-indexed ranks, inclusive: (1, 1) = the smallest",
          },
          {
            id: "gcdOfKthLargestRange",
            signature: "gcdOfKthLargestRange(kFrom, kTo)",
            description: "gcd of the kFrom-th..kTo-th largest values; 1-indexed ranks, inclusive: (1, 1) = the largest",
          },
        ],
      },
    ],
  },
  {
    id: "lcmOf",
    title: "LCM of values (capped)",
    collapsible: true,
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "lcmAllMod",
            signature: "lcmAllMod()",
            description: "the exact LCM of all values, however huge, % MOD (needs a prime mod; 1 if empty, 0 if a 0 is present)",
          },
          {
            id: "lcmOfAll",
            signature: "lcmOfAll()",
            description: "LCM of all values (1 if empty, −1 once it passes cap)",
          },
          {
            id: "lcmOfLtX",
            signature: "lcmOfLtX(x)",
            description: "LCM of the values < x (1 if none, −1 once it passes cap)",
          },
          {
            id: "lcmOfLteX",
            signature: "lcmOfLteX(x)",
            description: "LCM of the values ≤ x (1 if none, −1 once it passes cap)",
          },
          {
            id: "lcmOfGtX",
            signature: "lcmOfGtX(x)",
            description: "LCM of the values > x (1 if none, −1 once it passes cap)",
          },
          {
            id: "lcmOfGteX",
            signature: "lcmOfGteX(x)",
            description: "LCM of the values ≥ x (1 if none, −1 once it passes cap)",
          },
          {
            id: "lcmOfInValRange",
            signature: "lcmOfInValRange(lo, hi)",
            description: "LCM of the values in [lo, hi] (1 if none, −1 once it passes cap)",
          },
          {
            id: "lcmOfSmallestK",
            signature: "lcmOfSmallestK(k)",
            description: "LCM of the k smallest values; k is a count: k = 0 → none (1), k = 1 → just the smallest",
          },
          {
            id: "lcmOfLargestK",
            signature: "lcmOfLargestK(k)",
            description: "LCM of the k largest values; k is a count: k = 0 → none (1), k = 1 → just the largest",
          },
          {
            id: "lcmOfKthSmallestRange",
            signature: "lcmOfKthSmallestRange(kFrom, kTo)",
            description: "LCM of the kFrom-th..kTo-th smallest values; 1-indexed ranks, inclusive: (1, 1) = the smallest",
          },
          {
            id: "lcmOfKthLargestRange",
            signature: "lcmOfKthLargestRange(kFrom, kTo)",
            description: "LCM of the kFrom-th..kTo-th largest values; 1-indexed ranks, inclusive: (1, 1) = the largest",
          },
        ],
      },
    ],
  },
  {
    id: "xor",
    title: "XOR with x",
    collapsible: true,
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "maxXorAgainstX",
            signature: "maxXorAgainstX(x)",
            description:
              "Largest v ^ x over the values v (raises an error if the set is empty)",
          },
          {
            id: "minXorAgainstX",
            signature: "minXorAgainstX(x)",
            description:
              "Smallest v ^ x over the values v (raises an error if the set is empty)",
          },
          {
            id: "kthXor",
            signature: "kthXor(x, i)",
            description:
              "i-th smallest v ^ x, 0-indexed: kthXor(x, 0) is the smallest",
          },
          {
            id: "countXorLtK",
            signature: "countXorLtK(x, k)",
            description:
              "How many v have v ^ x < k (k is a value, not a rank)",
          },
          {
            id: "countXorLteK",
            signature: "countXorLteK(x, k)",
            description:
              "How many v have v ^ x ≤ k (k is a value, not a rank)",
          },
          {
            id: "countXorGtK",
            signature: "countXorGtK(x, k)",
            description:
              "How many v have v ^ x > k (k is a value, not a rank)",
          },
          {
            id: "countXorGteK",
            signature: "countXorGteK(x, k)",
            description:
              "How many v have v ^ x ≥ k (k is a value, not a rank)",
          },
          {
            id: "largestXorLtK",
            signature: "largestXorLtK(x, k)",
            description:
              "Largest v ^ x that is < k (k is a value, not a rank)",
          },
          {
            id: "largestXorLteK",
            signature: "largestXorLteK(x, k)",
            description:
              "Largest v ^ x that is ≤ k (k is a value, not a rank)",
          },
          {
            id: "smallestXorGtK",
            signature: "smallestXorGtK(x, k)",
            description:
              "Smallest v ^ x that is > k (k is a value, not a rank)",
          },
          {
            id: "smallestXorGteK",
            signature: "smallestXorGteK(x, k)",
            description:
              "Smallest v ^ x that is ≥ k (k is a value, not a rank)",
          },
          {
            id: "mexXor",
            signature: "mexXor(x)",
            description: "Smallest non-negative integer that is no v ^ x",
          },
          {
            id: "sumXor",
            signature: "sumXor(x)",
            description: "Sum of v ^ x over every value v",
          },
        ],
      },
    ],
  },
  {
    id: "xorLimit",
    title: "XOR with x, limit on v",
    collapsible: true,
    tiers: [
      {
        kind: "topic",
        ops: [
          {
            id: "maxXorWithVLtM",
            signature: "maxXorWithVLtM(x, m)",
            description: "Largest v ^ x over the values v < m",
          },
          {
            id: "maxXorWithVLteM",
            signature: "maxXorWithVLteM(x, m)",
            description: "Largest v ^ x over the values v ≤ m",
          },
          {
            id: "maxXorWithVGtM",
            signature: "maxXorWithVGtM(x, m)",
            description: "Largest v ^ x over the values v > m",
          },
          {
            id: "maxXorWithVGteM",
            signature: "maxXorWithVGteM(x, m)",
            description: "Largest v ^ x over the values v ≥ m",
          },
          {
            id: "minXorWithVLtM",
            signature: "minXorWithVLtM(x, m)",
            description: "Smallest v ^ x over the values v < m",
          },
          {
            id: "minXorWithVLteM",
            signature: "minXorWithVLteM(x, m)",
            description: "Smallest v ^ x over the values v ≤ m",
          },
          {
            id: "minXorWithVGtM",
            signature: "minXorWithVGtM(x, m)",
            description: "Smallest v ^ x over the values v > m",
          },
          {
            id: "minXorWithVGteM",
            signature: "minXorWithVGteM(x, m)",
            description: "Smallest v ^ x over the values v ≥ m",
          },
          {
            id: "maxXorWithVInValRange",
            signature: "maxXorWithVInValRange(x, lo, hi)",
            description: "Largest v ^ x over the values v in [lo, hi]",
          },
          {
            id: "minXorWithVInValRange",
            signature: "minXorWithVInValRange(x, lo, hi)",
            description: "Smallest v ^ x over the values v in [lo, hi]",
          },
        ],
      },
    ],
  },
];

export const NUMERIC_SET_OPS: ReadonlySet<SetOpId> = new Set<SetOpId>([
  "sumAll",
  "sumSmallestK",
  "sumLargestK",
  "sumKthSmallestRange",
  "sumKthLargestRange",
  "sumLtX",
  "sumLteX",
  "sumGtX",
  "sumGteX",
  "sumInValRange",
  "sumAbsDiffToX",
  "sumAbsDiffToMedian",
  "mex",
  "minAdjacentDiff",
  "maxGap",
  "maxXorAgainstX",
  "minXorAgainstX",
  "kthXor",
  "countXorLtK",
  "countXorLteK",
  "countXorGtK",
  "countXorGteK",
  "largestXorLtK",
  "largestXorLteK",
  "smallestXorGtK",
  "smallestXorGteK",
  "mexXor",
  "sumXor",
  "maxXorWithVLtM",
  "maxXorWithVLteM",
  "maxXorWithVGtM",
  "maxXorWithVGteM",
  "minXorWithVLtM",
  "minXorWithVLteM",
  "minXorWithVGtM",
  "minXorWithVGteM",
  "maxXorWithVInValRange",
  "minXorWithVInValRange",
  "xorAll",
  "shiftAll",
  "xorOfAll",
  "xorOfLtX",
  "xorOfLteX",
  "xorOfGtX",
  "xorOfGteX",
  "xorOfInValRange",
  "xorOfSmallestK",
  "xorOfLargestK",
  "xorOfKthSmallestRange",
  "xorOfKthLargestRange",
  "orOfAll",
  "orOfLtX",
  "orOfLteX",
  "orOfGtX",
  "orOfGteX",
  "orOfInValRange",
  "orOfSmallestK",
  "orOfLargestK",
  "orOfKthSmallestRange",
  "orOfKthLargestRange",
  "andOfAll",
  "andOfLtX",
  "andOfLteX",
  "andOfGtX",
  "andOfGteX",
  "andOfInValRange",
  "andOfSmallestK",
  "andOfLargestK",
  "andOfKthSmallestRange",
  "andOfKthLargestRange",
  "lcmAllMod",
  "gcdOfAll",
  "gcdOfLtX",
  "gcdOfLteX",
  "gcdOfGtX",
  "gcdOfGteX",
  "gcdOfInValRange",
  "gcdOfSmallestK",
  "gcdOfLargestK",
  "gcdOfKthSmallestRange",
  "gcdOfKthLargestRange",
  "lcmOfAll",
  "lcmOfLtX",
  "lcmOfLteX",
  "lcmOfGtX",
  "lcmOfGteX",
  "lcmOfInValRange",
  "lcmOfSmallestK",
  "lcmOfLargestK",
  "lcmOfKthSmallestRange",
  "lcmOfKthLargestRange",
]);

// Ordered lightest to heaviest constant factor; used to break ties between templates.
export const SET_TYPES = [
  "freq-buckets",
  "prime-exponents",
  "fastset",
  "fenwick",
  "value-tree",
  "trie",
  "blocks",
  "blocks-fenwick",
  "avl",
  "pbds",
  "treap",
  "splay",
] as const;
export type SetType = (typeof SET_TYPES)[number];

export const SET_TYPE_LABELS: Record<SetType, string> = {
  "freq-buckets": "Frequency buckets",
  "prime-exponents": "Prime exponent counts (factorized)",
  fastset: "FastSet on [lo, hi]",
  fenwick: "Fenwick tree on values",
  "value-tree": "Value seg tree on [lo, hi]",
  trie: "Binary trie on [0, 2^bits)",
  blocks: "Sorted list (√N blocks)",
  "blocks-fenwick": "Sorted list (√N blocks, Fenwick in each block)",
  avl: "AVL tree",
  pbds: "pb_ds order-statistics tree (C++)",
  treap: "Treap",
  splay: "Splay tree",
};

// What the constructor needs up front: every value that will ever be added, a range [lo, hi] all values lie in, or
// nothing.
export type SetValues = "offline" | "online-range" | "online-bits" | "online";

// A template as the generated manifest stores it (scripts/build-set-templates.mjs): its op list and memory layout are
// indexes into shared tables, its costs one character per op (an index into the cost table), in its op list's order.
export type SetTemplateRow = [
  folder: string,
  langs: string,
  type: SetType,
  values: SetValues,
  keys: "any" | "numbers",
  tracks: string,
  opList: number,
  costs: string,
  build: number,
  memory: number,
  distinct?: [
    langs: string,
    opList: number,
    costs: string,
    build: number,
    memory: number,
  ],
];

const COST_CODE = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_";

// The manifest's rows as templates. Templates with the same op list share its array.
export function decodeSetTemplates(data: {
  opNames: readonly SetOpId[];
  costs: readonly string[];
  opLists: readonly (readonly number[])[];
  memories: readonly MemoryBreakdown[];
  rows: readonly SetTemplateRow[];
}): SetTemplate[] {
  const lists = data.opLists.map((l) => l.map((i) => data.opNames[i]));
  const costOf = new Map([...COST_CODE].map((c, i) => [c, data.costs[i]]));
  const unpack = (list: number, codes: string, build: number, memory: number) => {
    const operations = lists[list];
    const complexities: Partial<Record<SetOpId, string>> = {};
    operations.forEach((op, i) => (complexities[op] = costOf.get(codes[i])));
    return {
      operations,
      complexities,
      build: data.costs[build],
      memory: data.memories[memory],
    };
  };
  return data.rows.map(
    ([folder, langs, type, values, keys, tracks, list, codes, build, memory, distinct]) => ({
      folder,
      langs: langs.split(" ") as TemplateLang[],
      dataStructureType: type,
      values,
      keys,
      tracks: tracks ? tracks.split(" ") : [],
      ...unpack(list, codes, build, memory),
      ...(distinct && {
        distinct: {
          langs: distinct[0].split(" ") as TemplateLang[],
          ...unpack(distinct[1], distinct[2], distinct[3], distinct[4]),
        },
      }),
    }),
  );
}

export interface SetTemplate {
  // Folder under templates/ultimate-template-tool/sets holding template.py and/or template.cpp, named by its structure.
  folder: string;
  langs: TemplateLang[];
  operations: SetOpId[];
  dataStructureType: SetType;
  values: SetValues;
  // any: works with any comparable values (tuples, pairs, ...); numbers: needs numeric values
  keys: "any" | "numbers";
  // what this variant keeps current on every update (cached min / max, medians, mex); [] = nothing beyond the counts
  tracks: string[];
  // FastSet only: a no-duplicates version (distinct.*) with no count per value, so building is just the bit trie
  distinct?: {
    langs: TemplateLang[];
    operations: SetOpId[];
    complexities: Partial<Record<SetOpId, string>>;
    build: string;
    memory: MemoryBreakdown;
  };
  complexities: Partial<Record<SetOpId, string>>;
  build: string;
  memory: MemoryBreakdown;
}
