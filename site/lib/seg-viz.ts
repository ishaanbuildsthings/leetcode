// Data helpers for the Generic seg tree visualizer tab (components/SegTreeVisualizer.tsx).
// Python runs public/segviz-harness.py (after public/tracer-harness.py) in Pyodide; C++ is compiled in the browser with
// SEG_VIZ and public/tracer-cpp/segviz.hpp, and its fd 3 lines are read here. Both end up as one VizResult.

import { SORTED_WHEEL } from "@/lib/tracer";

// a node: [id, tl, tr, its Node as text, its pending tag as text (null: none), left id, right id] (0: none / never touched)
export type VizNode = [number, string, string, string, string | null, number, number];
export type VizPic = { nodes: VizNode[]; elems: [string, string, string][] };
// t: tree, k: s (a node visit) or o (an operation finished), n / l / r: the node and its range, w: what happened,
// s: the picture after it, c: LeetCode test case
// the brute-force check after an operation (o events): n nodes compared with a plain copy of the array that every
// operation was replayed on; bad: [node id, want, got] for the first few that differ; q: a rangeQuery's [want, got]
export type VizCheck = { n: number; bad: [number, string, string][]; q: [string, string] | null; err: string | null };
export type VizEvent = { t: number; k: "s" | "o"; n: number; l: string; r: string; w: string; s: number; c: number; chk?: VizCheck };
// a raw value your code passed (the tree only keeps Nodes), from event `at` on: k b (build: v lists l..r's values),
// s (pointAssign: v is the value), u (rangeUpdate: l..r's raw values are now unknown)
export type VizRaw = { t: number; at: number; l: string; r: string; k: "b" | "s" | "u"; v: string[] | string | null };
export type VizResult = {
  trees: { id: number; name: string }[];
  raws: VizRaw[];
  snaps: VizPic[];
  events: VizEvent[];
  stdout: string;
  error: string | null;
  lc: string | null;
  cases: { call: string; result: string | null }[];
  stopped: string | null;
  ms: number;
};

/** The C++ program's fd 3 lines (see segviz.hpp) -> a VizResult (stdout / error / ms filled in by the caller). */
export function parseVizTrace(text: string): Pick<VizResult, "trees" | "snaps" | "events" | "raws" | "cases" | "stopped"> & { thrown: string | null } {
  const trees: VizResult["trees"] = [];
  const snaps: VizPic[] = [];
  const events: VizEvent[] = [];
  const cases: VizResult["cases"] = [];
  const raws: VizRaw[] = [];
  const lastSnap = new Map<number, number>();
  let stopped: string | null = null, thrown: string | null = null;
  for (const line of text.split("\n")) {
    if (!line) continue;
    const f = line.split("\t");
    if (f[0] === "K" && f.length >= 3) {
      const last = events[events.length - 1];
      try {
        if (last && last.k === "o" && last.t === +f[1]) last.chk = JSON.parse(f.slice(2).join("\t")) as VizCheck;
      } catch {
        // (cut off)
      }
    } else if (f[0] === "V" && f.length >= 10) {
      const t = +f[1];
      if (!trees.some((x) => x.id === t)) trees.push({ id: t, name: f[2] });
      let s = lastSnap.get(t) ?? -1;
      if (f[9] !== "=") {
        try {
          snaps.push(JSON.parse(f.slice(9).join("\t")) as VizPic);
          s = snaps.length - 1;
          lastSnap.set(t, s);
        } catch {
          continue; // (a line cut off by the time limit)
        }
      }
      if (s < 0) continue;
      events.push({ t, k: f[3] === "o" ? "o" : "s", n: +f[4], l: f[5], r: f[6], c: +f[7], w: f[8], s });
    } else if (f[0] === "R" && f.length >= 6) {
      const k = f[4] === "b" ? "b" : f[4] === "s" ? "s" : "u";
      raws.push({ t: +f[1], at: events.length, l: f[2], r: f[3], k, v: k === "b" ? f[5].split("\x1f") : k === "s" ? f[5] : null });
    } else if (f[0] === "X") stopped = f.slice(1).join("\t");
    else if (f[0] === "F") thrown = f.slice(1).join("\t");
    else if (f[0] === "C" && f.length >= 4) cases[+f[1]] = { call: f[2], result: f.slice(3).join("\t") };
  }
  return { trees, snaps, events, raws, cases: cases.filter(Boolean), stopped, thrown };
}

// ---------------------------------------------------------------- layout

// a box is as wide as its longest line needs (one size for the whole picture), within these
const MIN_BOX_W = 64;
const MAX_BOX_W = 180;
export const GAP_X = 10;
export const PAD_X = 5;
export const PAD_Y = 3;
export const LINE_H = 12;
export const LABEL_H = 13; // the range, above the box
const ROW_GAP = 22;
export const SMALL_LINE_H = 10;
const CHAR_W = 5.45; // 9px monospace
const SMALL_CHAR_W = 4.85; // 8px monospace (the raw array values)

// one line in a box ("nodeI=3", a piece of the Node, "tag: ...", the raw values in small text): it wraps, never cut off
export type BoxLine = { label: string; text: string; tone?: "muted" | "tag" | "bad"; small?: boolean; hover?: string };
const lineChars = (l: BoxLine) => (l.label ? l.label.length + 1 : 0) + l.text.length;
// lines after wrapping at spaces (a word longer than a line breaks anywhere), as the browser does it
const wrappedLines = (l: BoxLine, w: number) => {
  const per = Math.max(1, Math.floor((w - 2 * PAD_X - 2) / (l.small ? SMALL_CHAR_W : CHAR_W)));
  let lines = 1, used = 0;
  for (const word of ((l.label ? l.label + " " : "") + l.text).split(" ")) {
    const need = (used ? 1 : 0) + word.length;
    if (used + need <= per) used += need;
    else if (word.length <= per) {
      lines++;
      used = word.length;
    } else {
      lines += Math.ceil((used ? used + 1 + word.length : word.length) / per) - 1;
      used = (used + 1 + word.length) % per || per;
    }
  }
  return lines;
};
const lineHeight = (l: BoxLine, w: number) => wrappedLines(l, w) * (l.small ? SMALL_LINE_H : LINE_H);

// x / w / y / h: the box (its range label sits just above y); s0..s1: the slots (leaves / never-touched children) under it
export type Placed = {
  id: number; node: VizNode | null; tl: string; tr: string; lines: BoxLine[];
  x: number; y: number; w: number; h: number; s0: number; s1: number; parent: number | null;
};

/**
 * Every node drawn at its depth; leaves take one slot each, and so does a child never made (left empty, not drawn).
 * Parents sit over the middle of their children. The same for 4n trees (slot = element) and dynamic ones.
 * linesOf: what each box says; every box in a row is as tall as the row's tallest, so nothing is cut off.
 */
export function layoutTree(
  pic: VizPic,
  linesOf: (node: VizNode | null, tl: string, tr: string) => BoxLine[],
): { placed: Placed[]; width: number; height: number } {
  const byId = new Map<number, VizNode>();
  for (const nd of pic.nodes) byId.set(nd[0], nd);
  const placed: (Placed & { depth: number })[] = [];
  let slot = 0;
  const add = (node: VizNode | null, tl: string, tr: string, depth: number, parent: number | null) => {
    placed.push({ id: node ? node[0] : 0, node, tl, tr, lines: linesOf(node, tl, tr), x: 0, y: 0, w: 0, h: 0, s0: 0, s1: 0, parent, depth });
    return placed.length - 1;
  };
  const walk = (nd: VizNode, depth: number, parent: number | null) => {
    const me = add(nd, nd[1], nd[2], depth, parent);
    const kids = [nd[5], nd[6]].map((c) => (c ? byId.get(c) ?? null : null));
    if (!kids[0] && !kids[1]) {
      placed[me].s0 = placed[me].s1 = slot++;
      return;
    }
    // a child never made (dynamic trees) isn't drawn: it only keeps an empty slot, so the made one stays on its side
    const span: number[] = [];
    kids.forEach((k) => {
      if (k) {
        walk(k, depth + 1, me);
        const kid = placed.findLast((p) => p.parent === me)!;
        span.push(kid.s0, kid.s1);
      } else span.push(slot, slot++);
    });
    placed[me].s0 = span[0];
    placed[me].s1 = span[span.length - 1];
  };
  const root = pic.nodes[0];
  if (root) walk(root, 0, null);
  // the width: the longest line, the raw values included (so they fit on one line, up to MAX_BOX_W; past it they wrap);
  // rows: as tall as their tallest box
  let longest = 0;
  for (const p of placed) for (const l of p.lines) longest = Math.max(longest, lineChars(l) * (l.small ? SMALL_CHAR_W : CHAR_W));
  const boxW = Math.min(MAX_BOX_W, Math.max(MIN_BOX_W, Math.ceil(longest) + 2 * PAD_X + 4));
  const unit = boxW + GAP_X;
  const rowH: number[] = [];
  for (const p of placed) {
    const h = 2 * PAD_Y + p.lines.reduce((n, l) => n + lineHeight(l, boxW) + (l.small ? 3 : 0), 0) + 2;
    rowH[p.depth] = Math.max(rowH[p.depth] ?? 0, h);
  }
  const rowY: number[] = [];
  let y = 0;
  rowH.forEach((h, d) => {
    rowY[d] = y + LABEL_H;
    y += LABEL_H + h + ROW_GAP;
  });
  for (const p of placed) {
    p.x = ((p.s0 + p.s1) / 2) * unit;
    p.w = boxW;
    p.y = rowY[p.depth];
    p.h = rowH[p.depth];
  }
  return { placed, width: Math.max(slot, 1) * unit - GAP_X, height: Math.max(y - ROW_GAP, 0) };
}

/**
 * The raw value of each array piece in tl..tr, as of event `at` (null: unknown, a range update changed it; the tree
 * only keeps Nodes). Pieces never set in a dynamic tree are blank.
 */
export function rawsIn(raws: VizRaw[], t: number, at: number, pic: VizPic, tl: string, tr: string, dynamic: boolean): (string | null)[] {
  const mine = raws.filter((x) => x.t === t && x.at <= at);
  try {
    const lo = BigInt(tl), hi = BigInt(tr);
    return pic.elems
      .filter(([l, r]) => BigInt(l) >= lo && BigInt(r) <= hi)
      .map(([l, r]) => {
        const pl = BigInt(l), pr = BigInt(r);
        for (let k = mine.length - 1; k >= 0; k--) {
          const x = mine[k], xl = BigInt(x.l), xr = BigInt(x.r);
          if (xr < pl || xl > pr) continue; // doesn't touch this piece
          if (x.k === "u") return null;
          if (pl !== pr) return null; // (a piece of several elements, only some of them set)
          if (x.k === "s") return x.v as string;
          return (x.v as string[])[Number(pl - xl)] ?? null;
        }
        return dynamic ? (pl === pr ? "blank" : `blank ×${pr - pl + BigInt(1)}`) : null;
      });
  } catch {
    return [];
  }
}

/** The array pieces under a node (a range compare, BigInt: ranges can pass 2^53). */
export function elemsIn(pic: VizPic, tl: string, tr: string): [string, string, string][] {
  try {
    const lo = BigInt(tl), hi = BigInt(tr);
    return pic.elems.filter(([l, r]) => BigInt(l) >= lo && BigInt(r) <= hi);
  } catch {
    return [];
  }
}

// ---------------------------------------------------------------- examples

export type VizTree = "Seg" | "LazySeg" | "DynamicSeg" | "LazyDynamicSeg";
export const VIZ_TREES: { id: VizTree; label: string; file: string }[] = [
  { id: "Seg", label: "Seg tree", file: "GenericSeg" },
  { id: "LazySeg", label: "Lazy seg tree", file: "GenericLazySeg" },
  { id: "DynamicSeg", label: "Dynamic seg tree", file: "GenericDynamicSeg" },
  { id: "LazyDynamicSeg", label: "Lazy dynamic seg tree", file: "GenericLazyDynamicSeg" },
];

/** A debug version with its commented example switched on (what the brute tests do too). */
export function fillDebug(text: string, lang: "py" | "cpp", tree: VizTree): string {
  if (lang === "py") {
    const k = text.search(/^class /m);
    if (k < 0) return text;
    const head = text.slice(0, k).replace(/^( +)# (?!This is NOT)(.*)$/gm, "$1$2").replace(/^ {4}pass\n/gm, "");
    return head + text.slice(k);
  }
  const m = new RegExp(`^(// A vector whose|// Every op copies|struct ${tree} \\{)`, "m").exec(text);
  if (!m) return text;
  const head = text.slice(0, m.index).replace(/^( +)\/\/ (?!This is NOT)/gm, "$1");
  return head + text.slice(m.index);
}

const lazy = (t: VizTree) => t.startsWith("Lazy");
const dynamic = (t: VizTree) => t.includes("Dynamic");

/** What goes under the template: reads ops from the input (plain) or a class Solution (LeetCode). */
// the input format the plain examples read, as a comment above the code that reads it
function plainNote(tree: VizTree, c: string): string {
  const L = lazy(tree), D = dynamic(tree);
  return `${c} Input: t test cases. Each: a line "${D ? "lo hi q" : "n q"}"${D ? " (indices lo..hi, all 0 at first)" : ", then the n array values"}, then q lines, each
${c} "set i v" (a[i] = v)${L ? ', "add l r v" (add v to a[l..r])' : ""} or "query l r" (prints the Node of a[l..r])`;
}

// the made-up LeetCode-style problem the LeetCode examples solve, as a comment above class Solution
function lcNote(tree: VizTree, c: string): string {
  const L = lazy(tree), D = dynamic(tree);
  const start = D ? "an array over indices lo..hi, every element starting at 0" : "the array nums";
  const up = L ? "each update [l, r, x] adds x to every element of [l, r]" : "each update [i, x] sets element i to x";
  return `${c} Example problem (made up): start with ${start}; ${up}.
${c} Then return the sum of each query [l, r]. The tab calls rangeTotals once per test case and shows what it returns.`;
}

export function exampleUse(tree: VizTree, lang: "py" | "cpp", lc: boolean): string {
  const L = lazy(tree), D = dynamic(tree);
  if (lang === "py") {
    const make = D ? `${tree}(lo, hi, leaf, combine, blank${L ? ", apply, compose" : ""})` : `${tree}(${lc ? "nums" : "a"}, leaf, combine${L ? ", apply, compose" : ""})`;
    if (lc)
      return `

${lcNote(tree, "#")}
class Solution:
    def rangeTotals(self, ${D ? "lo: int, hi: int" : "nums: List[int]"}, updates: List[List[int]], queries: List[List[int]]) -> List[int]:
        seg = ${make}
        for u in updates:
            ${L ? "seg.rangeUpdate(u[0], u[1], u[2])  # add u[2] to every element of [u[0], u[1]]" : "seg.pointAssign(u[0], u[1])"}
        return [seg.rangeQuery(l, r)[0] for l, r in queries]
`;
    return `

${plainNote(tree, "#")}
t = int(input())
for _ in range(t):
${D ? "    lo, hi, q = map(int, input().split())" : "    n, q = map(int, input().split())\n    a = list(map(int, input().split()))"}
    seg = ${make}
    for _ in range(q):
        op, *args = input().split()
        args = list(map(int, args))
        if op == "set":
            seg.pointAssign(args[0], args[1])
${L ? `        elif op == "add":
            seg.rangeUpdate(args[0], args[1], args[2])
` : ""}        else:
            print(nodeStr(seg.rangeQuery(args[0], args[1])))
`;
  }
  const make = D ? `${tree} seg(lo, hi);` : `${tree} seg(${lc ? "vector<RawVal>(nums.begin(), nums.end())" : "a"});`;
  if (lc)
    return `

${lcNote(tree, "//")}
class Solution {
public:
    vector<long long> rangeTotals(${D ? "long long lo, long long hi" : "vector<int>& nums"}, vector<vector<int>>& updates, vector<vector<int>>& queries) {
        ${make}
        for (auto& u : updates) ${L ? "seg.rangeUpdate(u[0], u[1], Tag{u[2]});  // add u[2] to every element of [u[0], u[1]]" : "seg.pointAssign(u[0], u[1]);"}
        vector<long long> res;
        for (auto& q : queries) res.push_back(seg.rangeQuery(q[0], q[1]).tot);
        return res;
    }
};
`;
  return `

${plainNote(tree, "//")}
int main() {
    int t;
    cin >> t;
    while (t--) {
${D ? "        long long lo, hi;\n        int q;\n        cin >> lo >> hi >> q;" : "        int n, q;\n        cin >> n >> q;\n        vector<RawVal> a(n);\n        for (auto& x : a) cin >> x;"}
        ${make}
        while (q--) {
            string op;
            cin >> op;
            if (op == "set") {
                long long i, v;
                cin >> i >> v;
                seg.pointAssign(i, v);
${L ? `            } else if (op == "add") {
                long long l, r, v;
                cin >> l >> r >> v;
                seg.rangeUpdate(l, r, Tag{v});
` : ""}            } else {
                long long l, r;
                cin >> l >> r;
                cout << nodeStr(seg.rangeQuery(l, r)) << "\\n";
            }
        }
    }
}
`;
}

// (each range update splits into several nodes, some of them inner ones, so pending tags show up; a later query pushes one down)
export function exampleInput(tree: VizTree, lc: boolean): string {
  const L = lazy(tree), D = dynamic(tree);
  if (lc) {
    const head = D ? "lo = 0, hi = 15" : "nums = [5,2,7,1,3,4,6,8]";
    const ups = L ? (D ? "[[2,13,10],[5,11,-1]]" : "[[1,6,10],[3,7,-1]]") : D ? "[[3,8],[12,5]]" : "[[2,9]]";
    const qs = D ? "[[2,5],[6,13]]" : "[[1,2],[2,5]]";
    // a second, smaller test case
    const two = D ? `lo = 0, hi = 3, updates = ${L ? "[[0,3,5]]" : "[[1,5]]"}, queries = [[0,3]]` : `nums = [1,1,1,1], updates = ${L ? "[[0,3,5]]" : "[[0,5]]"}, queries = [[0,3]]`;
    return `${head}, updates = ${ups}, queries = ${qs}\n\n${two}\n`;
  }
  // two test cases
  const one = D
    ? ["set 3 8", "set 12 5", ...(L ? ["add 2 13 10"] : []), "query 2 5", "query 6 13"]
    : ["query 1 4", "set 2 9", ...(L ? ["add 1 6 10"] : []), "query 1 2"];
  const two = L ? ["add 0 3 5", "query 0 3"] : ["set 0 5", "query 0 3"];
  const head1 = D ? `0 15 ${one.length}` : `8 ${one.length}\n5 2 7 1 3 4 6 8`;
  const head2 = D ? `0 3 ${two.length}` : `4 ${two.length}\n1 1 1 1`;
  return ["2", head1, ...one, head2, ...two].join("\n") + "\n";
}

// ---------------------------------------------------------------- Python worker

export const VIZ_PY_WORKER_SOURCE = `
let py = null, ready = null, sorted = null;
self.onmessage = async (e) => {
  const m = e.data;
  try {
    if (!ready) ready = (async () => {
      let base = m.base;
      try { importScripts(m.local + "pyodide.js"); base = m.local; } catch { importScripts(m.base + "pyodide.js"); }
      py = await loadPyodide({ indexURL: base });
      py.runPython(await (await fetch(m.origin + "/tracer-harness.py")).text());
      py.runPython(await (await fetch(m.origin + "/segviz-harness.py")).text());
    })();
    await ready;
    if (/sortedcontainers|\\bSorted(List|Dict|Set)\\b/.test(m.code)) {
      sorted = sorted || (async () => {
        try { await py.loadPackage("sortedcontainers"); py.runPython("import sortedcontainers"); }
        catch { await py.loadPackage(m.base + "${SORTED_WHEEL}"); }
      })().catch((err) => { sorted = null; throw err; });
      await sorted;
    }
    self.postMessage({ id: m.id, type: "started" });
    const run = py.globals.get("_vizRun");
    const json = run(m.code, m.stdin);
    run.destroy();
    self.postMessage({ id: m.id, type: "result", json });
  } catch (err) {
    ready = ready && py ? ready : null;
    self.postMessage({ id: m.id, type: "fatal", message: String((err && err.message) || err) });
  }
};
`;
