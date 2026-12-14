import type { TemplateLang } from "@/lib/template-picker";

// The "can this be hacked" and "are hashes shared" sections of every hashing template's Usage block (range, tree and
// 2D pickers). An empty string in a Usage block's comments is a blank line between sections.

// a template that hashes: it has an op like rangeHash / pathHash / hashAll
export function hasHashOp(operations: string[]): boolean {
  return operations.some((op) => /hash/i.test(op));
}

// the templates that take a hashBase / hashMod (rolling hashes and Fenwick hashes); every other one has none to set
export function takesHashBaseAndMod(folder: string): boolean {
  return folder.startsWith("rolling-hash") || folder.startsWith("BIT-hash");
}

export function hackingLines(folder: string): string[] {
  return takesHashBaseAndMod(folder)
    ? [
        "CANNOT BE HACKED if you set neither hashBase nor hashMod: the base is random every run, mod 2^61 - 1",
        "CANNOT BE HACKED if you set only hashMod (the base stays random), but a mod near 10^9 can collide by chance once you store ~10^5 hashes",
        "CAN BE HACKED if you set hashBase, with or without hashMod: the default mod is fixed (2^61 - 1), only the default base is random",
      ]
    : ["CANNOT BE HACKED: the base is random every run, mod 2^61 - 1 (there's no base or mod to set)"];
}

export function sharingLines(folder: string, lang: TemplateLang): string[] {
  if (takesHashBaseAndMod(folder)) {
    return [
      lang === "py"
        ? "SHARED BETWEEN STRUCTURES IN ONE RUN: leave hashBase and hashMod out and every hashing structure in the file uses the same random base and mod, so equal arrays hash equal across structures"
        : "SHARED BETWEEN STRUCTURES IN ONE RUN: leave hashBase and hashMod out and every rolling-hash / FenwickHash structure in the file uses the same random base and mod, so equal arrays hash equal across structures",
      "A structure given its own base or mod hashes differently from the rest: compare it only with structures given the same ones",
    ];
  }
  return lang === "py"
    ? ["SHARED BETWEEN STRUCTURES IN ONE RUN: every hashing structure in the file uses the same random base, so equal arrays hash equal across structures"]
    : ["NOT SHARED BETWEEN DIFFERENT STRUCTURE TYPES: each type (and element type) draws its own random base, so hashes only compare between structures of the same type"];
}

// both sections, each followed by a blank line (for the templates without a base or mod to set)
export function hashSafetyLines(folder: string, lang: TemplateLang): string[] {
  return [...hackingLines(folder), "", ...sharingLines(folder, lang), ""];
}

// the "do all elements appear an even number of times" templates: random 64-bit tags per value, one seed per structure
export function evenFrequencyLines(): string[] {
  return [
    "CANNOT BE HACKED: every value gets a random 64-bit tag; a wrong \"yes\" happens only by chance, about 1 in 2^64 per query",
    "",
    "NOT SHARED BETWEEN STRUCTURES: each structure draws its own random seed, so tags from two structures don't compare",
    "",
  ];
}
