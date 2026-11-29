import type { FillIn } from "@/components/TemplatePicker";

// Mo's algorithm templates (templates/ultimate-template-tool/mos/), on the Misc tab: Hilbert order, and Mo's with point updates.
const GITHUB = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/mos/";

export const MOS: FillIn[] = [
  {
    label: "Mo's algorithm (Hilbert order)",
    title: "Offline range queries by sliding a window: sort the queries by hilbertOrder, then fill in addL / addR / remL / remR",
    folder: "_mos",
    file: "mosAndHilbert",
    ops: [
      ["hilbertOrder(l, r): sort key for the query [l, r]", "log(N)"],
      ["all the window moves together (F = the cost of one add / remove)", "N*sqrt(Q)*F"],
    ],
    githubUrl: GITHUB,
  },
  {
    label: "Mo's algorithm with point updates",
    title: "Offline range queries with point updates mixed in: paste the block inside your function, fill in the input, state, hooks and answerQuery",
    folder: "_mos",
    file: "mosWithUpdates",
    ops: [
      ["all the window and update moves together, with updates (F = the cost of one hook)", "N^(5/3)*F"],
      ["all the window moves together, no updates", "N*sqrt(Q)*F"],
      ["sorting the queries", "Q*log(Q)"],
    ],
    note: "N = array length, Q = range queries, U = updates; N^(5/3) is for N, Q and U about equal, and the block size adapts to how many of each there are. Updates change one index (assign, add, chmax, ...); range updates don't work with Mo's. C++ skips sanitizer checks on the hot region when the build has sanitizers (LeetCode), about 3x faster there",
    githubUrl: GITHUB,
  },
];
