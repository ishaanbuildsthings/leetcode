import type { TemplateLang } from "@/lib/template-picker";

// The "can this be hacked" lines at the top of every hashing template's Usage block (range, tree and 2D pickers).

// a template that hashes: it has an op like rangeHash / pathHash / hashAll
export function hasHashOp(operations: string[]): boolean {
  return operations.some((op) => /hash/i.test(op));
}

// the templates that take a hashBase / hashMod (rolling hashes and Fenwick hashes); every other one has none to set
export function takesHashBaseAndMod(folder: string): boolean {
  return folder.startsWith("rolling-hash") || folder.startsWith("BIT-hash");
}

export function hashSafetyLines(folder: string, lang: TemplateLang): string[] {
  if (takesHashBaseAndMod(folder)) {
    return [
      "CANNOT BE HACKED if you set neither hashBase nor hashMod: the base is random every run, mod 2^61 - 1",
      "CANNOT BE HACKED if you set only hashMod (the base stays random), but a mod near 10^9 can collide by chance once you store ~10^5 hashes",
      "CAN BE HACKED if you set hashBase, with or without hashMod: the default mod is fixed (2^61 - 1), only the default base is random",
    ];
  }
  return [
    "CANNOT BE HACKED: the base is random every run, mod 2^61 - 1 (there's no base or mod to set)",
    lang === "py"
      ? "Every hashing structure in the file shares that base, so hashes compare between structures"
      : "Hashes compare only between structures of this same type (and element type): each type draws its own base",
  ];
}
