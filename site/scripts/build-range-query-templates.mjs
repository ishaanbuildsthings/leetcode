// Reads the tagged templates in ../templates/ultimate-template-tool/range-queries and generates:
//   - lib/generated/range-query-templates.ts  (typed manifest; tsc rejects unknown operations or data structure types)
//   - public/range-query-templates/<folder>/{template,sparse}.{py,cpp}  (static copies the picker fetches on click)
//
// A folder may also hold sparse.py / sparse.cpp: the same operations (getAll may be left out) over any index range
// [lo, hi]. Their header has the same format, with layout "sparse". For a template with updates every position
// starts at 0, memory sizes are counted per update (e.g. node: sum[1*log(U)]) and U is the size of the index range;
// a static template's sparse version is built from N given values ((index, value) pairs; every other index 0), with
// costs and memory in N.
// Run with: npm run gen:range-queries
//
// Header format (Python shown; C++ uses //):
//   # @operations: pointAssign rangeMin
//   # @data-structure-type: seg-tree
//   # @complexities:
//   #   pointAssign: log(N)
//   #   rangeMin: log(N)
//   #   build: N
//   # @memory:
//   #   layout: pow2-iterative
//   #   node: tree[4*N]
//   #   tags: none
//   #   other: none
//   #   note: optional free text
//   # @original-file-url: https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/segment-trees/normal/MinSeg.py

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { LANGS, readHeaderFile, readUsage } from "./catalog-lib.mjs";

const siteDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const srcDir = path.resolve(siteDir, "../templates/ultimate-template-tool/range-queries");
let publicDir = path.join(siteDir, "public/range-query-templates");
const manifestPath = path.join(siteDir, "lib/generated/range-query-templates.ts");

// @original-file-url is optional: templates written fresh in this folder have no original.
// @fractional-cascading (yes / no) is required on, and only allowed on, merge sort trees.
// @values: offline (optional) = the constructor needs every value that will ever be added (e.g. by append) up front.
// @letters: same (optional) = the very same file takes a list of characters for its character ops (see gen_letters.py);
// a template that needs a different file for that has letters.py / letters.cpp instead.
const TAGS = ["operations", "data-structure-type", "fractional-cascading", "values", "letters", "complexities", "memory", "original-file-url"];
const OPTIONAL_TAGS = ["original-file-url", "fractional-cascading", "values", "letters"];

const FREE_OPS = new Set(["getAll", "size", "pop", "popLeft", "hashAll", "hashAllReversed", "sumAll", "minAll", "maxAll", "gcdAll", "xorAll", "andAll", "orAll", "longestPalCenteredAtI", "longestPalCenteredAtIPlusOne", "longestCommonPrefix", "isLexicographicallyGreater"]);
const FAST_FILES = ["fast.cpp", "sparse-fast.cpp", "letters-fast.cpp"];  // made by gen_fast.py: the picker's fast mode
const errors = [];
const entries = [];

// Parses and validates one language file's header: the shared checks, plus the range-query tags.
function readTemplateFile(where, filePath) {
  const { errs, tags, data } = readHeaderFile(where, filePath, { tags: TAGS, optionalTags: OPTIONAL_TAGS });
  const fc = tags["fractional-cascading"];
  if (tags["data-structure-type"] === "merge-sort-tree" && !["yes", "no"].includes(fc))
    errs.push(`${where}: a merge sort tree needs "@fractional-cascading: yes" or "no"`);
  if (tags["data-structure-type"] !== "merge-sort-tree" && fc !== undefined)
    errs.push(`${where}: @fractional-cascading is only for merge sort trees`);
  if (tags.values !== undefined && tags.values !== "offline") errs.push(`${where}: @values can only be "offline"`);
  if (tags.letters !== undefined && tags.letters !== "same") errs.push(`${where}: @letters can only be "same"`);
  return {
    errs,
    data: {
      ...data,
      ...(fc !== undefined ? { fractionalCascading: fc === "yes" } : {}),
      ...(tags.values === "offline" ? { valuesOffline: true } : {}),
      ...(tags.letters === "same" ? { lettersSame: true } : {}),
      ...(tags["original-file-url"] ? { originalFileUrl: tags["original-file-url"] } : {}),
    },
  };
}

// Each template is a folder holding template.py and/or template.cpp. The folder is named by its operations
// (alphabetical, "-" joined, leaving out getAll and size: nearly every structure with updates has getAll, and every one
// whose length changes has size), with a __<data-structure-type> suffix when two templates share operations; any folder
// may instead be named "<data-structure-type>-<anything>" (long op lists, or variants of one structure sharing an op list).
// Both language files carry the same header; they may differ only in the original-file-url and the @memory note
// (each language's note describes its own implementation).
for (const folder of fs.readdirSync(srcDir).sort()) {
  const folderPath = path.join(srcDir, folder);
  if (!fs.statSync(folderPath).isDirectory()) {
    errors.push(`${folder}: expected a folder per template`);
    continue;
  }
  // reads one variant ("template" or "sparse") in every language it exists in; both languages must agree
  const readVariant = (stem) => {
    const langs = [];
    const notes = {};
    const usage = {};
    let data = null;
    for (const [ext, lang] of Object.entries(LANGS)) {
      const filePath = path.join(folderPath, `${stem}${ext}`);
      if (!fs.existsSync(filePath)) continue;
      const { errs, data: d } = readTemplateFile(`${folder}/${stem}${ext}`, filePath);
      errors.push(...errs);
      langs.push(lang);
      // the @memory note may differ: each language's file describes its own implementation
      if (d.memory.note) notes[lang] = d.memory.note;
      const u = readUsage(fs.readFileSync(filePath, "utf8"), lang, d.operations);
      if (u) usage[lang] = u;
      else errors.push(`${folder}/${stem}${ext}: no class implements every operation (needed for the usage panel)`);
      if (!data) {
        data = d;
      } else {
        const strip = (x) => JSON.stringify({ ...x, originalFileUrl: undefined, memory: { ...x.memory, note: undefined } });
        if (strip(data) !== strip(d)) errors.push(`${folder}: ${stem}${ext} header disagrees with the other language's`);
      }
    }
    if (data && Object.keys(notes).length) data.memory.notes = notes;
    return { langs, data, usage };
  };
  const { langs, data } = readVariant("template");
  const sparse = readVariant("sparse");
  const letters = readVariant("letters");
  const STEMS = ["template", "sparse", "letters"];
  for (const f of fs.readdirSync(folderPath).filter((f) => f !== "__pycache__"))  // Python's cache from running tests
    if (!FAST_FILES.includes(f) && !STEMS.some((stem) => Object.keys(LANGS).some((ext) => f === `${stem}${ext}`))) errors.push(`${folder}: unexpected file ${f}`);
  if (!data) {
    errors.push(`${folder}: no template.py or template.cpp`);
    continue;
  }
  // (ops every structure of a kind gets for free stay out of the name, like getAll and size: pop / popLeft on everything
  // with cut, hashAll on everything with rangeHash, the longest-palindrome walks on everything with isPalindrome)
  const base = data.operations.filter((op) => !FREE_OPS.has(op)).join("-");
  const allowed = [base, `${base}__${data.dataStructureType}`];
  // a folder may name the structure instead of the op list: "<type>-..." (needed when the list is too long for a
  // filename, or when two variants of one structure share an op list, like the online / offline persistent trees)
  const named = folder.startsWith(`${data.dataStructureType}-`);
  if (!allowed.includes(folder) && !named)
    errors.push(`${folder}: folder should be ${allowed[0]} (or ${allowed[1]} if it collides, or ${data.dataStructureType}-<name>)`);
  if (data.memory.layout === "sparse") errors.push(`${folder}: template files can't use the sparse layout; put it in sparse.py / sparse.cpp`);
  const entry = { folder, langs, ...data };
  if (sparse.data) {
    const s = sparse.data;
    // a sparse tree may leave out getAll (its index range can be huge) and ops it has no version of (beats searches)
    const dense = data.operations.join(" ");
    if (s.operations.some((op) => !data.operations.includes(op)))
      errors.push(`${folder}: sparse @operations must be some of the template's`);
    if (s.memory.layout !== "sparse") errors.push(`${folder}: sparse files must use layout "sparse"`);
    entry.sparse = {
      langs: sparse.langs,
      ...(s.operations.join(" ") !== dense ? { operations: s.operations } : {}),
      complexities: s.complexities,
      build: s.build,
      memory: s.memory,
    };
  }
  if (letters.data) {
    const v = letters.data;
    // the letters version: the template's character ops only, and the same structure
    if (v.operations.some((op) => !data.operations.includes(op))) errors.push(`${folder}: letters @operations must be some of the template's`);
    if (data.lettersSame) errors.push(`${folder}: a template marked "@letters: same" needs no letters files`);
    entry.letters = { langs: letters.langs, operations: v.operations, complexities: v.complexities, build: v.build, memory: v.memory };
  }
  entries.push(entry);
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}

// Built into a sibling folder and swapped in at the very end, so an interrupted run leaves the served copies untouched
// (and never a half-empty folder that reads as thousands of deletions in git).
const finalPublicDir = publicDir;
publicDir = `${finalPublicDir}.building`;
fs.rmSync(publicDir, { recursive: true, force: true });
fs.mkdirSync(publicDir, { recursive: true });
for (const { folder, langs, sparse, letters } of entries) {
  fs.mkdirSync(path.join(publicDir, folder), { recursive: true });
  const files = [
    ...langs.map((l) => `template.${l}`),
    ...(sparse?.langs ?? []).map((l) => `sparse.${l}`),
    ...(letters?.langs ?? []).map((l) => `letters.${l}`),
    ...FAST_FILES.filter((name) => fs.existsSync(path.join(srcDir, folder, name))),
  ];
  for (const name of files) fs.copyFileSync(path.join(srcDir, folder, name), path.join(publicDir, folder, name));
}
// the generic seg trees you fill in yourself (the picker's buttons above the op grid): copied as they are
const genericDir = path.resolve(siteDir, "../templates/ultimate-template-tool/generic-seg-trees");
fs.mkdirSync(path.join(publicDir, "_generic"));
for (const name of fs.readdirSync(genericDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(genericDir, name), path.join(publicDir, "_generic", name));
// (the generic rectangle / square sparse tables are in the same menu: lib/generic-seg-trees.ts)
const generic2dDir = path.resolve(siteDir, "../templates/ultimate-template-tool/generic-2d");
for (const name of fs.readdirSync(generic2dDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(generic2dDir, name), path.join(publicDir, "_generic", name));
// the bubble sort functions (the Misc tab): copied as they are
const bubbleDir = path.resolve(siteDir, "../templates/ultimate-template-tool/bubble-sort");
fs.mkdirSync(path.join(publicDir, "_bubble-sort"));
for (const name of fs.readdirSync(bubbleDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(bubbleDir, name), path.join(publicDir, "_bubble-sort", name));
// the next permutation functions (the Misc tab): copied as they are
const nextPermDir = path.resolve(siteDir, "../templates/ultimate-template-tool/next-permutation");
fs.mkdirSync(path.join(publicDir, "_next-permutation"));
for (const name of fs.readdirSync(nextPermDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(nextPermDir, name), path.join(publicDir, "_next-permutation", name));
// the reroot DP functions (the Misc tab): only the current ones, not the older files sharing the folder
const rerootDir = path.resolve(siteDir, "../templates/ultimate-template-tool/reroot");
fs.mkdirSync(path.join(publicDir, "_reroot"));
for (const name of fs.readdirSync(rerootDir).filter((name) => /^(FarthestNode|SumOfDistances)\./.test(name))) fs.copyFileSync(path.join(rerootDir, name), path.join(publicDir, "_reroot", name));
// the string templates (the Strings tab): one function per file, copied as they are
const stringsDir = path.resolve(siteDir, "../templates/ultimate-template-tool/strings");
fs.mkdirSync(path.join(publicDir, "_strings"));
for (const name of fs.readdirSync(stringsDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(stringsDir, name), path.join(publicDir, "_strings", name));

// the matrix templates (the Matrices tab): only these files, not the older ones or tests sharing the folder
const matricesDir = path.resolve(siteDir, "../templates/ultimate-template-tool/matrices");
fs.mkdirSync(path.join(publicDir, "_matrices"));
for (const name of fs.readdirSync(matricesDir).filter((name) => /^(matMul|vecMatMul|matPow)\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(matricesDir, name), path.join(publicDir, "_matrices", name));
const geometryDir = path.resolve(siteDir, "../templates/ultimate-template-tool/geometry");
fs.mkdirSync(path.join(publicDir, "_geometry"));
for (const name of ["polygonArea.py", "polygonArea.cpp"]) fs.copyFileSync(path.join(geometryDir, name), path.join(publicDir, "_geometry", name));
const chessDir = path.resolve(siteDir, "../templates/ultimate-template-tool/chess");
fs.mkdirSync(path.join(publicDir, "_chess"));
for (const name of ["KnightDistance.py", "KnightDistance.cpp"]) fs.copyFileSync(path.join(chessDir, name), path.join(publicDir, "_chess", name));
const bisectsDir = path.resolve(siteDir, "../templates/ultimate-template-tool/bisects");
fs.mkdirSync(path.join(publicDir, "_bisects"));
for (const name of ["bisects.py", "bisects.cpp", "sortedListBisects.py"]) fs.copyFileSync(path.join(bisectsDir, name), path.join(publicDir, "_bisects", name));
const stacksDir = path.resolve(siteDir, "../templates/ultimate-template-tool/stacks");
fs.mkdirSync(path.join(publicDir, "_stacks"));
for (const name of ["monotonicStack.py", "monotonicStack.cpp"]) fs.copyFileSync(path.join(stacksDir, name), path.join(publicDir, "_stacks", name));
const mosDir = path.resolve(siteDir, "../templates/ultimate-template-tool/mos");
fs.mkdirSync(path.join(publicDir, "_mos"));
for (const name of ["mosAndHilbert.py", "mosAndHilbert.cpp", "mosWithUpdates.py", "mosWithUpdates.cpp"]) fs.copyFileSync(path.join(mosDir, name), path.join(publicDir, "_mos", name));
const interactiveDir = path.resolve(siteDir, "../templates/ultimate-template-tool/interactive");
fs.mkdirSync(path.join(publicDir, "_interactive"));
for (const name of ["interactive.py", "interactive.cpp"]) fs.copyFileSync(path.join(interactiveDir, name), path.join(publicDir, "_interactive", name));
const hashTablesDir = path.resolve(siteDir, "../templates/ultimate-template-tool/hash-tables");
fs.mkdirSync(path.join(publicDir, "_hash-tables"));
for (const name of ["hashSet.cpp", "hashMap.cpp"]) fs.copyFileSync(path.join(hashTablesDir, name), path.join(publicDir, "_hash-tables", name));
const primesDir = path.resolve(siteDir, "../templates/ultimate-template-tool/primes");
fs.mkdirSync(path.join(publicDir, "_primes"));
for (const name of ["Primes.py", "Primes.cpp"]) fs.copyFileSync(path.join(primesDir, name), path.join(publicDir, "_primes", name));
const lisDir = path.resolve(siteDir, "../templates/ultimate-template-tool/lis");
fs.mkdirSync(path.join(publicDir, "_lis"));
for (const name of ["lis.py", "lis.cpp"]) fs.copyFileSync(path.join(lisDir, name), path.join(publicDir, "_lis", name));

// the combinatorics templates (the Combinatorics tab)
const combinatoricsDir = path.resolve(siteDir, "../templates/ultimate-template-tool/combinatorics");
fs.mkdirSync(path.join(publicDir, "_combinatorics"));
for (const name of fs.readdirSync(combinatoricsDir).filter((name) => /^(ModCalc|Fibonacci|Stirling|ChickenMcNugget|ceilDiv)\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(combinatoricsDir, name), path.join(publicDir, "_combinatorics", name));

const goldenDir = path.resolve(siteDir, "../templates/ultimate-template-tool/golden-references");
fs.mkdirSync(path.join(publicDir, "_golden-references"));
for (const name of fs.readdirSync(goldenDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(goldenDir, name), path.join(publicDir, "_golden-references", name));

// the tree templates (the Trees tab)
const treesDir = path.resolve(siteDir, "../templates/ultimate-template-tool/trees");
fs.mkdirSync(path.join(publicDir, "_trees"));
for (const name of fs.readdirSync(treesDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(treesDir, name), path.join(publicDir, "_trees", name));

// the graph templates (the Graphs tab)
const graphsDir = path.resolve(siteDir, "../templates/ultimate-template-tool/graphs");
fs.mkdirSync(path.join(publicDir, "_graphs"));
for (const name of fs.readdirSync(graphsDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(graphsDir, name), path.join(publicDir, "_graphs", name));

// the bitset templates (the Bitset tab)
const bitsetDir = path.resolve(siteDir, "../templates/ultimate-template-tool/bitset");
fs.mkdirSync(path.join(publicDir, "_bitset"));
for (const name of fs.readdirSync(bitsetDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(bitsetDir, name), path.join(publicDir, "_bitset", name));

// the bit operation templates (the Bit ops & Bitset tab): XOR basis, SOS DP, XOR convolution, pair / subarray bit sums
const bitOpsDir = path.resolve(siteDir, "../templates/ultimate-template-tool/bit-operations");
fs.mkdirSync(path.join(publicDir, "_bit-operations"));
for (const name of fs.readdirSync(bitOpsDir).filter((name) => /\.(py|cpp)$/.test(name))) fs.copyFileSync(path.join(bitOpsDir, name), path.join(publicDir, "_bit-operations", name));

// Thousands of templates share a few op lists, cost lists and memory layouts: the manifest is those tables plus one
// short row per template, expanded in the browser by decodeRangeTemplates (lib/range-query-picker.ts). The usage panel
// isn't in it either: the drawer reads it from the code it fetches (this script only checks that it can).
const table = () => {
  const items = [];
  const index = new Map();
  return {
    items,
    id(key, item = key) {
      if (!index.has(key)) index.set(key, items.push(item) - 1);
      return index.get(key);
    },
  };
};
const opNames = [...new Set(entries.flatMap((e) => [...e.operations, ...(e.sparse?.operations ?? []), ...(e.letters?.operations ?? [])]))].sort();
const opIndex = new Map(opNames.map((op, i) => [op, i]));
const costs = table();
const opLists = table();
const costLists = table();
const memories = table();
const pack = (operations, complexities, build, memory) => {
  const list = opLists.id(operations.join(" "), operations.map((op) => opIndex.get(op)));
  const cl = operations.map((op) => costs.id(complexities[op]));
  return [list, costLists.id(cl.join(" "), cl), costs.id(build), memories.id(JSON.stringify(memory), memory)];
};
const rows = entries.map((e) => {
  const flags = (e.fractionalCascading === true ? "f" : e.fractionalCascading === false ? "F" : "") + (e.valuesOffline ? "o" : "") + (e.lettersSame ? "s" : "");
  const row = [e.folder, e.langs.join(" "), e.dataStructureType, flags, e.originalFileUrl ?? "", ...pack(e.operations, e.complexities, e.build, e.memory)];
  const variant = (v) => (v ? [v.langs.join(" "), ...pack(v.operations ?? e.operations, v.complexities, v.build, v.memory), v.operations ? 1 : 0] : 0);
  row.push(variant(e.sparse), variant(e.letters));
  return row;
});

const manifest = `// Generated by scripts/build-range-query-templates.mjs from templates/ultimate-template-tool/range-queries. Do not edit.
import type { OpId, RangeTemplateRow } from "../range-query-picker";
import type { MemoryBreakdown } from "../template-picker";

export const RANGE_FAST_FOLDERS: readonly string[] = ${JSON.stringify(entries.filter((e) => fs.existsSync(path.join(srcDir, e.folder, "fast.cpp"))).map((e) => e.folder))};
export const RANGE_OP_NAMES: readonly OpId[] = ${JSON.stringify(opNames)};
export const RANGE_COSTS: readonly string[] = ${JSON.stringify(costs.items)};
export const RANGE_OP_LISTS: readonly (readonly number[])[] = ${JSON.stringify(opLists.items)};
export const RANGE_COST_LISTS: readonly (readonly number[])[] = ${JSON.stringify(costLists.items)};
// (parsed from a string: as a literal, its thousands of distinct object shapes make a union too complex for tsc)
export const RANGE_MEMORIES: readonly MemoryBreakdown[] = JSON.parse(${JSON.stringify(JSON.stringify(memories.items))});
// [folder, langs, type, flags (f / F fractional cascading yes / no, o values offline, s letters same), original url,
//  op list, cost list, build, memory, sparse (0 or [langs, op list, cost list, build, memory, own ops]), letters (same)]
export const RANGE_TEMPLATE_ROWS: readonly RangeTemplateRow[] = [
${rows.map((r) => "  " + JSON.stringify(r)).join(",\n")},
];
`;
fs.mkdirSync(path.dirname(manifestPath), { recursive: true });
fs.writeFileSync(manifestPath, manifest);
fs.rmSync(finalPublicDir, { recursive: true, force: true });
fs.renameSync(publicDir, finalPublicDir);
publicDir = finalPublicDir;

const sparseCount = entries.filter((e) => e.sparse).length;
console.log(`${entries.length} templates (${sparseCount} with a sparse version) -> ${path.relative(siteDir, manifestPath)} + ${path.relative(siteDir, publicDir)}/`);
