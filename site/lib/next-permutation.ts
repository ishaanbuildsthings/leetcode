import type { FillIn } from "@/components/TemplatePicker";

// The next permutation templates (templates/ultimate-template-tool/next-permutation/): one function each, on the Misc tab.
const GITHUB = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/next-permutation/";

export const NEXT_PERMUTATION: FillIn[] = [
  {
    label: "Next permutation O(n)",
    title: "",
    folder: "_next-permutation",
    file: "NextPermutation",
    ops: [["nextPermutation(arr)", "N"]],
    variant: {
      label: "In place: O(1) amortized if values are distinct enough",
      title: "Moves your list (C++: vector) to the next permutation in place, with looping behavior around to the lexicographical smallest permutation if we step past the lexicographical max: consecutive calls cost O(1) amortized only when the values are distinct; with repeats it's about O(n / (k + 1)) amortized, k = how many values differ from the most common one (999 zeros and one 1: O(n) every call). Off: returns a new vector / string (Python: list / string) with the next larger permutation, with looping behavior around to the lexicographical smallest permutation if we step past the lexicographical max (O(n) per call)",
      storageKey: "templatePicker.inPlace.NextPermutation",
      on: {
        file: "NextPermutation.inplace",
        ops: [["nextPermutation(arr)", "1 amortized"]],
      },
    },
    githubUrl: GITHUB,
  },
  {
    label: "Previous permutation O(n)",
    title: "",
    folder: "_next-permutation",
    file: "PrevPermutation",
    ops: [["prevPermutation(arr)", "N"]],
    variant: {
      label: "In place: O(1) amortized if values are distinct enough",
      title: "Moves your list (C++: vector) to the previous permutation in place, with looping behavior around to the lexicographical largest permutation if we step past the lexicographical min: consecutive calls cost O(1) amortized only when the values are distinct; with repeats it's about O(n / (k + 1)) amortized, k = how many values differ from the most common one (999 zeros and one 1: O(n) every call). Off: returns a new vector / string (Python: list / string) with the previous permutation, with looping behavior around to the lexicographical largest permutation if we step past the lexicographical min (O(n) per call)",
      storageKey: "templatePicker.inPlace.PrevPermutation",
      on: {
        file: "PrevPermutation.inplace",
        ops: [["prevPermutation(arr)", "1 amortized"]],
      },
    },
    githubUrl: GITHUB,
  },
  {
    label: "Next permutation, steps ahead O(n log n)",
    title: "Needs steps >= 0. O(n log n) while steps fits in 64 bits; a far larger steps in Python also pays for big integers",
    folder: "_next-permutation",
    file: "NextPermutationSteps",
    ops: [["nextPermutation(arr, steps)", "N*log(N)"]],
    githubUrl: GITHUB,
  },
  {
    label: "Previous permutation, steps back O(n log n)",
    title: "Needs steps >= 0. O(n log n) while steps fits in 64 bits; a far larger steps in Python also pays for big integers",
    folder: "_next-permutation",
    file: "PrevPermutationSteps",
    ops: [["prevPermutation(arr, steps)", "N*log(N)"]],
    githubUrl: GITHUB,
  },
];

// Where a sequence sits in lexicographical order among its rearrangements (1-indexed): on the Misc tab
export const PERMUTATION_RANK: FillIn[] = [
  {
    label: "Permutation rank O(n log n)",
    title: "1-indexed position of arrOrString among its distinct rearrangements, sorted lexicographically (equal values are interchangeable: \"aab\" has 3). mod must be a prime > n; Python takes None for the exact rank, which also pays for big integers",
    folder: "_next-permutation",
    file: "PermutationRank",
    ops: [["permutationRank(arrOrString, mod)", "N*log(N)"]],
    variant: {
      label: "Count duplicates as different items",
      title: "Ranks among all N! rearrangements, equal values counted as different items (\"aab\" has 6); copies equal to arrOrString share its rank, 1 + how many are strictly smaller. mod can be anything >= 1 here, not just a prime. Off: ranks among the distinct rearrangements only",
      storageKey: "templatePicker.countDuplicates.PermutationRank",
      on: {
        file: "PermutationRank.countDuplicates",
      },
    },
    githubUrl: GITHUB,
  },
  {
    label: "Permutation at rank O(n log n)",
    title: "The k-th (1-indexed) of the distinct rearrangements of items, sorted lexicographically: the inverse of permutation rank (equal values are interchangeable: \"aab\" has 3). Needs k >= 1; a k past the count loops around. O(n log n) while k fits in 64 bits; a far larger k in Python also pays for big integers",
    folder: "_next-permutation",
    file: "PermutationAtRank",
    ops: [["permutationAtRank(items, k)", "N*log(N)"]],
    variant: {
      label: "Count duplicates as different items",
      title: "The k-th of all N! rearrangements, equal values counted as different items (\"aab\" has 6, each distinct one appearing as 2 copies in a row): the inverse of permutation rank with duplicates counted. A k past N! loops around. Off: the k-th distinct rearrangement",
      storageKey: "templatePicker.countDuplicates.PermutationAtRank",
      on: {
        file: "PermutationAtRank.countDuplicates",
      },
    },
    githubUrl: GITHUB,
  },
];
