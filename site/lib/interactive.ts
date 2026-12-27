import type { FillIn } from "@/components/TemplatePicker";

// Interactive problems (templates/ultimate-template-tool/interactive/), on the Misc tab.
const GITHUB = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/interactive/";

export const INTERACTIVE: FillIn[] = [
  {
    label: "Interactive problems (ask / answer)",
    title: "Flushed ask / answer helpers for talking to the judge, with a short example",
    folder: "_interactive",
    file: "interactive",
    ops: [
      ["Helpers", ""],
      ["ask(...): print a question, flush, return the judge's reply", "1"],
      ["answer(...): print the final answer, flush", "1"],
    ],
    githubUrl: GITHUB,
    usage: { py: "python3 fileName.py\npypy3 fileName.py" },
    usageLabel: "Start the interactive",
  },
];
