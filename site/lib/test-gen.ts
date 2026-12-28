// Test generator: the user lists "ingredients" (a number, a list, a string, a tree, ...), and this builds a block of
// Python or C++ that makes one random test from them, plus a preview of one sample test.
// Sizes and bounds are small expressions that may use earlier numbers: "n", "n - 1", "2 * n", "10".

export type Kind = "number" | "list" | "string" | "perm" | "tree" | "graph" | "grid";

export type Ingredient = {
  id: number;
  kind: Kind;
  name: string;
  lo: string; // number / list values / edge weights (weights: blank = unweighted)
  hi: string;
  len: string; // list / string length, nodes for perm / tree / graph, rows for grid
  m: string; // graph edges, grid columns
  chars: string; // string alphabet / grid characters, "a-z" ranges allowed
  distinct: boolean; // list
  sorted: boolean; // list
  connected: boolean; // graph
  zero: boolean; // perm / tree / graph: 0-indexed instead of 1-indexed
  weighted: boolean; // tree / graph: (u, v, w) with w from lo to hi
  dag: boolean; // graph: directed and acyclic, each edge is (from, to)
};

export const KINDS: { kind: Kind; label: string }[] = [
  { kind: "number", label: "number" },
  { kind: "list", label: "list" },
  { kind: "string", label: "string" },
  { kind: "perm", label: "permutation" },
  { kind: "tree", label: "tree edges" },
  { kind: "graph", label: "graph edges" },
  { kind: "grid", label: "grid" },
];

const DEFAULTS: Record<Kind, Partial<Ingredient>> = {
  number: { name: "n", lo: "1", hi: "8" },
  list: { name: "A", len: "n", lo: "1", hi: "10" },
  string: { name: "s", len: "n", chars: "ab" },
  perm: { name: "p", len: "n" },
  tree: { name: "edges", len: "n", lo: "1", hi: "10" },
  graph: { name: "edges", len: "n", m: "n - 1", lo: "1", hi: "10", connected: true },
  grid: { name: "grid", len: "3", m: "4", chars: ".#" },
};

let nextId = 1;
export function makeIngredient(kind: Kind, taken: string[] = []): Ingredient {
  const base: Ingredient = {
    id: nextId++,
    kind,
    name: "",
    lo: "",
    hi: "",
    len: "",
    m: "",
    chars: "",
    distinct: false,
    weighted: false,
    dag: false,
    sorted: false,
    connected: false,
    zero: false,
    ...DEFAULTS[kind],
  };
  // a fresh name if the default is taken: A, A2, A3...
  let name = base.name, k = 2;
  while (taken.includes(name)) name = `${base.name}${k++}`;
  return { ...base, name };
}

export const DEFAULT_INGREDIENTS = (): Ingredient[] => [makeIngredient("number"), makeIngredient("list", ["n"])];

// "a-z0-9_" -> every character it names
export function expandChars(spec: string): string {
  let out = "";
  for (let i = 0; i < spec.length; i++) {
    if (spec[i + 1] === "-" && i + 2 < spec.length) {
      const a = spec.charCodeAt(i), b = spec.charCodeAt(i + 2);
      for (let c = Math.min(a, b); c <= Math.max(a, b); c++) out += String.fromCharCode(c);
      i += 2;
    } else out += spec[i];
  }
  return [...new Set(out)].join("");
}

const IDENT = /^[A-Za-z_]\w*$/;
const RESERVED = new Set(["gen_test", "genTest", "solve", "brute", "checker", "answer", "answerFromSolve", "rand", "Rand", "node1", "node2", "x", "row", "tuple", "int", "long", "char", "string", "vector", "auto", "for", "if", "in", "is", "and", "or", "not", "def", "class", "return", "lambda", "rng", "rnd", "pair", "set", "map", "list", "range", "sorted", "sample", "choice", "randint", "shuffle"]);

// evaluates a size / bound expression with the earlier numbers; throws a readable message
export function evalExpr(expr: string, env: Map<string, number>): number {
  const e = expr.trim();
  if (!e) throw new Error("is empty");
  if (!/^[\w\s+\-*/%()]+$/.test(e)) throw new Error(`"${e}": use numbers, earlier names and + - * / ( )`);
  const names = [...new Set(e.match(/[A-Za-z_]\w*/g) ?? [])];
  for (const n of names) if (!env.has(n)) throw new Error(`"${n}" isn't a number defined above`);
  const v = Function(...names, `"use strict"; return (${e.replace(/(\d)_(\d)/g, "$1$2")});`)(...names.map((n) => env.get(n)));
  if (typeof v !== "number" || !Number.isFinite(v)) throw new Error(`"${e}" isn't a number`);
  return Math.floor(v);
}

const rand = (lo: number, hi: number) => lo + Math.floor(Math.random() * (hi - lo + 1));
const shuffled = <T,>(a: T[]) => {
  for (let i = a.length - 1; i > 0; i--) {
    const j = rand(0, i);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const MAX_PREVIEW = 200_000;

export type Preview = { lines: { name: string; text: string }[]; errors: Map<number, string> };

// one random test, shown as Python-style values; errors are per ingredient
export function preview(items: Ingredient[]): Preview {
  const env = new Map<string, number>();
  const lines: Preview["lines"] = [];
  const errors = new Map<number, string>();
  const seen = new Set<string>();
  for (const it of items) {
    const fail = (msg: string) => errors.set(it.id, msg);
    if (!IDENT.test(it.name)) { fail("name: letters, digits and _, not starting with a digit"); continue; }
    if (RESERVED.has(it.name)) { fail(`"${it.name}" is a reserved word in Python or C++, or used by the generated code`); continue; }
    if (seen.has(it.name)) { fail(`"${it.name}" is already used above`); continue; }
    seen.add(it.name);
    try {
      const num = (label: string, e: string) => {
        try {
          return evalExpr(e, env);
        } catch (err) {
          throw new Error(`${label} ${(err as Error).message}`);
        }
      };
      const size = (label: string, e: string, min = 0) => {
        const v = num(label, e);
        if (v < min) throw new Error(`${label} came out as ${v} (must be at least ${min})`);
        if (v > MAX_PREVIEW) throw new Error(`${label} came out as ${v}: too big to preview (the code still works)`);
        return v;
      };
      const range = () => {
        const lo = num("low", it.lo), hi = num("high", it.hi);
        if (lo > hi) throw new Error(`low (${lo}) is above high (${hi})`);
        return [lo, hi] as const;
      };
      const weights = () => (it.weighted ? range() : null);
      const fmt = (es: number[][]) => `[${es.map((e) => `(${e.join(", ")})`).join(", ")}]`;
      const base = it.zero ? 0 : 1;

      if (it.kind === "number") {
        const [lo, hi] = range();
        const v = rand(lo, hi);
        env.set(it.name, v);
        lines.push({ name: it.name, text: String(v) });
      } else if (it.kind === "list") {
        const n = size("length", it.len);
        const [lo, hi] = range();
        if (it.distinct && hi - lo + 1 < n) throw new Error(`can't pick ${n} distinct values from ${lo}..${hi}`);
        let a: number[];
        if (it.distinct) {
          const s = new Set<number>();
          while (s.size < n) s.add(rand(lo, hi));
          a = [...s];
        } else a = Array.from({ length: n }, () => rand(lo, hi));
        if (it.sorted) a.sort((x, y) => x - y);
        lines.push({ name: it.name, text: `[${a.join(", ")}]` });
      } else if (it.kind === "string") {
        const n = size("length", it.len);
        const cs = expandChars(it.chars);
        if (!cs) throw new Error("characters is empty");
        lines.push({ name: it.name, text: JSON.stringify(Array.from({ length: n }, () => cs[rand(0, cs.length - 1)]).join("")) });
      } else if (it.kind === "perm") {
        const n = size("size", it.len);
        lines.push({ name: it.name, text: `[${shuffled(Array.from({ length: n }, (_, i) => i + base)).join(", ")}]` });
      } else if (it.kind === "tree") {
        const n = size("nodes", it.len, 1);
        const w = weights();
        const lab = shuffled(Array.from({ length: n }, (_, i) => i + base));
        const es = Array.from({ length: n - 1 }, (_, k) => {
          const e = [lab[rand(0, k)], lab[k + 1]];
          return w ? [...e, rand(w[0], w[1])] : e;
        });
        lines.push({ name: it.name, text: fmt(es) });
      } else if (it.kind === "graph") {
        const n = size("nodes", it.len, 1);
        const m = size("edges", it.m);
        const most = (n * (n - 1)) / 2;
        if (m > most) throw new Error(`${n} nodes have at most ${most} edges (no loops or repeats), asked for ${m}`);
        if (it.connected && m < n - 1) throw new Error(`connected needs at least ${n - 1} edges for ${n} nodes, asked for ${m}`);
        const w = weights();
        // nodes in a random order; every edge goes from earlier to later in it, so as a directed graph it has no cycle
        const lab = shuffled(Array.from({ length: n }, (_, i) => i + base));
        const es = new Map<string, [number, number]>(); // positions in lab, first < second
        const add = (i: number, j: number) => es.set(`${Math.min(i, j)},${Math.max(i, j)}`, [Math.min(i, j), Math.max(i, j)]);
        if (it.connected) for (let k = 1; k < n; k++) add(rand(0, k - 1), k);
        while (es.size < m) {
          const i = rand(0, n - 1), j = rand(0, n - 1);
          if (i !== j) add(i, j);
        }
        lines.push({ name: it.name, text: fmt(shuffled([...es.values()]).map(([i, j]) => (w ? [lab[i], lab[j], rand(w[0], w[1])] : [lab[i], lab[j]]))) });
      } else if (it.kind === "grid") {
        const r = size("rows", it.len), c = size("columns", it.m);
        const cs = expandChars(it.chars);
        if (!cs) throw new Error("characters is empty");
        const g = Array.from({ length: r }, () => Array.from({ length: c }, () => cs[rand(0, cs.length - 1)]).join(""));
        lines.push({ name: it.name, text: `[${g.map((row) => JSON.stringify(row)).join(", ")}]` });
      }
    } catch (err) {
      fail((err as Error).message);
    }
  }
  return { lines, errors };
}

// ---- code ----

export const py = (e: string) => e.trim().replace(/\//g, "//").replace(/\/\/\/\//g, "//");
export const cpp = (e: string) => e.trim();
export const quote = (s: string) => JSON.stringify(s); // a valid string literal in both languages for plain characters
const isIntLit = (e: string) => /^-?\d+$/.test(e.trim()) && Math.abs(Number(e)) <= 2_000_000_000;

export const PY_SETUP = "from random import randint, choice, sample, shuffle";
// static: seeded once, not on every test
export const CPP_SETUP = `static mt19937_64 rng(random_device{}());
auto rnd = [](long long lo, long long hi) { return uniform_int_distribution<long long>(lo, hi)(rng); };`;

const indent = (code: string) => code.split("\n").map((l) => (l ? "    " + l : l)).join("\n");
const example = (names: string[]) => (names.length ? `solve(${names.join(", ")})` : "solve()");

// the whole copy block: a function that returns one random test, with how to call it on top
export function pythonProgram(items: Ingredient[]): string {
  const names = items.map((i) => i.name);
  const got = names.length === 1 ? names[0] : names.join(", ");
  return [
    PY_SETUP,
    "",
    "",
    "# one random test. Use it like:",
    `#     ${got} = gen_test()`,
    `#     print(${example(names)})`,
    "def gen_test():",
    indent(pythonBlock(items) || "pass"),
    names.length ? "    # add your own logic here if needed" : "",
    names.length ? `    return ${got}` : "",
  ].join("\n").trimEnd();
}

export function cppProgram(items: Ingredient[]): string {
  const names = items.map((i) => i.name);
  const use = names.length === 1 ? `auto ${names[0]} = genTest();` : `auto [${names.join(", ")}] = genTest();`;
  const ret = names.length === 1 ? `return ${names[0]};` : `return tuple{${names.join(", ")}};`;
  return [
    "// one random test. Use it like:",
    `//     ${use}`,
    `//     cout << ${example(names)} << "\\n";`,
    "// (works at the top of the file or inside a function)",
    "auto genTest = []() {",
    indent(CPP_SETUP),
    "",
    indent(cppBlock(items)),
    names.length ? "    // add your own logic here if needed" : "",
    names.length ? `    ${ret}` : "",
    "};",
  ].join("\n");
}

// node labels: range(n) or range(1, n + 1)
const pyNodes = (base: number, n: string) => (base ? `range(1, ${n} + 1)` : `range(${n})`);

export function pythonBlock(items: Ingredient[]): string {
  const out: string[] = [];
  for (const it of items) {
    const n = it.name, base = it.zero ? 0 : 1, w = it.weighted;
    const wt = w ? `, randint(${py(it.lo)}, ${py(it.hi)})` : "";
    if (it.kind === "number") out.push(`${n} = randint(${py(it.lo)}, ${py(it.hi)})`);
    else if (it.kind === "list") {
      let e = it.distinct
        ? `sample(range(${py(it.lo)}, ${py(it.hi)} + 1), ${py(it.len)})`
        : `[randint(${py(it.lo)}, ${py(it.hi)}) for _ in range(${py(it.len)})]`;
      if (it.sorted) e = `sorted(${e})`;
      out.push(`${n} = ${e}`);
    } else if (it.kind === "string") out.push(`${n} = "".join(choice(${quote(expandChars(it.chars))}) for _ in range(${py(it.len)}))`);
    else if (it.kind === "perm") out.push(`${n} = sample(${pyNodes(base, py(it.len))}, ${py(it.len)})`);
    else if (it.kind === "tree") {
      out.push(`_lab = sample(${pyNodes(base, py(it.len))}, ${py(it.len)})  # random labels, so node ${base} isn't always the root`);
      out.push(`${n} = [(_lab[randint(0, i - 1)], _lab[i]${wt}) for i in range(1, ${py(it.len)})]`);
    } else if (it.kind === "graph") {
      const N = py(it.len);
      out.push(
        it.dag
          ? `_lab = sample(${pyNodes(base, N)}, ${N})  # a random order; every edge goes forward in it, so there is no cycle`
          : `_lab = sample(${pyNodes(base, N)}, ${N})  # random labels`,
      );
      out.push(`_es = set()  # pairs of positions in _lab, first < second`);
      if (it.connected) out.push(`for i in range(1, ${N}): _es.add((randint(0, i - 1), i))  # a random tree first, so it is connected`);
      out.push(`while len(_es) < ${py(it.m)}:  # no loops, no repeated edges`);
      out.push(`    _es.add(tuple(sorted(sample(range(${N}), 2))))`);
      out.push(`${n} = [(_lab[i], _lab[j]${wt}) for i, j in _es]`);
      out.push(`shuffle(${n})`);
    } else if (it.kind === "grid")
      out.push(`${n} = ["".join(choice(${quote(expandChars(it.chars))}) for _ in range(${py(it.m)})) for _ in range(${py(it.len)})]`);
  }
  return out.join("\n");
}

export function cppBlock(items: Ingredient[]): string {
  const out: string[] = [];
  for (const it of items) {
    const n = it.name, base = it.zero ? 0 : 1, w = it.weighted;
    const big = !(isIntLit(it.lo) && isIntLit(it.hi)) && /\d{10,}/.test(it.lo + it.hi);
    const T = big ? "long long" : "int";
    const edgeT = w ? "array<int, 3>" : "pair<int, int>";
    const wt = w ? `, (int)rnd(${cpp(it.lo)}, ${cpp(it.hi)})` : "";
    if (it.kind === "number") out.push(`${T} ${n} = rnd(${cpp(it.lo)}, ${cpp(it.hi)});`);
    else if (it.kind === "list") {
      if (it.distinct) {
        out.push(`vector<${T}> ${n};`);
        out.push(`for (set<${T}> seen; (int)${n}.size() < ${cpp(it.len)};)`);
        out.push(`    if (${T} x = rnd(${cpp(it.lo)}, ${cpp(it.hi)}); seen.insert(x).second) ${n}.push_back(x);`);
      } else {
        out.push(`vector<${T}> ${n}(${cpp(it.len)});`);
        out.push(`for (auto& x : ${n}) x = rnd(${cpp(it.lo)}, ${cpp(it.hi)});`);
      }
      if (it.sorted) out.push(`sort(${n}.begin(), ${n}.end());`);
    } else if (it.kind === "string") {
      const cs = expandChars(it.chars);
      out.push(`string ${n}(${cpp(it.len)}, ' ');`);
      out.push(`for (char& c : ${n}) c = ${quote(cs)}[rnd(0, ${cs.length - 1})];`);
    } else if (it.kind === "perm") {
      out.push(`vector<int> ${n}(${cpp(it.len)});`);
      out.push(`iota(${n}.begin(), ${n}.end(), ${base});`);
      out.push(`shuffle(${n}.begin(), ${n}.end(), rng);`);
    } else if (it.kind === "tree") {
      out.push(`vector<${edgeT}> ${n};`);
      out.push(`{`);
      out.push(`    vector<int> lab(${cpp(it.len)});  // random labels, so node ${base} isn't always the root`);
      out.push(`    iota(lab.begin(), lab.end(), ${base});`);
      out.push(`    shuffle(lab.begin(), lab.end(), rng);`);
      out.push(`    for (int i = 1; i < (int)lab.size(); i++) ${n}.push_back({lab[rnd(0, i - 1)], lab[i]${wt}});`);
      out.push(`}`);
    } else if (it.kind === "graph") {
      const N = cpp(it.len);
      out.push(`vector<${edgeT}> ${n};`);
      out.push(`{`);
      out.push(it.dag ? `    vector<int> lab(${N});  // a random order; every edge goes forward in it, so there is no cycle` : `    vector<int> lab(${N});  // random labels`);
      out.push(`    iota(lab.begin(), lab.end(), ${base});`);
      out.push(`    shuffle(lab.begin(), lab.end(), rng);`);
      out.push(`    set<pair<int, int>> es;  // pairs of positions in lab, first < second`);
      if (it.connected) out.push(`    for (int i = 1; i < (int)lab.size(); i++) es.insert({(int)rnd(0, i - 1), i});  // a random tree first, so it is connected`);
      out.push(`    while ((int)es.size() < ${cpp(it.m)}) {  // no loops, no repeated edges`);
      out.push(`        int i = rnd(0, (int)lab.size() - 1), j = rnd(0, (int)lab.size() - 1);`);
      out.push(`        if (i != j) es.insert({min(i, j), max(i, j)});`);
      out.push(`    }`);
      out.push(`    for (auto [i, j] : es) ${n}.push_back({lab[i], lab[j]${wt}});`);
      out.push(`    shuffle(${n}.begin(), ${n}.end(), rng);`);
      out.push(`}`);
    } else if (it.kind === "grid") {
      const cs = expandChars(it.chars);
      out.push(`vector<string> ${n}(${cpp(it.len)}, string(${cpp(it.m)}, ' '));`);
      out.push(`for (auto& row : ${n}) for (char& c : row) c = ${quote(cs)}[rnd(0, ${cs.length - 1})];`);
    }
  }
  return out.join("\n");
}
