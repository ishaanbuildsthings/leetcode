// Test generator: the user lists the fields of one test (a number, a list of ..., a tree, ...), and this builds code
// that makes one random test from them, in Python or C++, plus a preview of one sample test. The code comes in two
// modes: "plain" takes its random numbers straight from the language, "shrink" takes every one from rand (the
// shrinker's, see lib/test-shrinker.ts).
//
// Fields nest: a list holds one item field (a number, a string, another list, a tuple, ...), a tuple holds parts.
// Sizes and bounds are small expressions over earlier numbers: "n", "n - 1", "2 * n", "10". A tuple's parts can
// use the parts before them (r from l to n). A list or string length can also be a random range: "1..10".

export type Order = "any" | "up" | "strictUp" | "down" | "strictDown";
export const ORDERS: [Order, string][] = [
  ["any", "any order"],
  ["up", "increasing"],
  ["strictUp", "strictly increasing"],
  ["down", "decreasing"],
  ["strictDown", "strictly decreasing"],
];
// a list of strings, tuples or lists: sorted the default way, which Python and C++ share (dictionary order:
// the first element or character decides, and on a tie the next one)
const OTHER_ORDERS: [Order, string][] = [
  ["any", "any order"],
  ["up", "sorted"],
  ["down", "sorted, reversed"],
];
export const ordersFor = (item?: Ingredient) => (item?.kind === "number" ? ORDERS : OTHER_ORDERS);
export const isStrict = (o: Order) => o === "strictUp" || o === "strictDown";
const isDown = (o: Order) => o === "down" || o === "strictDown";
export type Kind = "number" | "string" | "list" | "tuple" | "tree" | "graph";
// a field on its own (an input), a list's item, or a part of a tuple
export type Where = "top" | "item" | "part";
export type TextStyle = "any" | "palindrome" | "brackets";
export type Direction = "undirected" | "directed" | "dag";

// a rule for one spot of a list of numbers: the item at position at (from 0) is from lo to hi
export type Spot = { id: number; at: string; lo: string; hi: string };

export type Ingredient = {
  id: number;
  kind: Kind;
  name: string; // (a list's item has none)
  lo: string; // number; edge weights
  hi: string;
  len: string; // length, size, number of nodes
  m: string; // graph: number of edges
  chars: string; // string: its characters, "a-z" ranges allowed; for brackets, the pairs: "()[]"
  text: TextStyle; // string
  distinct: boolean; // list
  order: Order; // list: any order, or sorted one way (the strict ones have no repeats, so they come with distinct)
  total: string; // list of numbers: their sum is at most this; list of strings: their total length. Blank: no limit
  totalMin: string; // ... and at least this
  zero: boolean; // tree / graph: 0-indexed instead of 1-indexed
  weighted: boolean; // tree / graph: (u, v, w) with w from lo to hi
  connected: boolean; // graph
  loops: boolean; // graph: edges from a node to itself allowed
  repeats: boolean; // graph: the same edge can come up more than once
  direction: Direction; // graph
  parents: boolean; // tree: a parent array instead of a list of edges
  rootOut: boolean; // parent array: leave the root out (it starts at the next node) instead of giving it rootParent
  rootParent: string; // parent array: the root's own entry
  edgeAs: "list" | "tuple"; // tree / graph: each edge written as [a, b] or (a, b)
  helper: boolean; // top level: only used by later fields (a length, say), not an input of solve
  of: Ingredient[]; // list: [its item]; tuple: its parts
  spots: Spot[]; // top-level list of numbers: rules for single spots, applied in order
  edgeOff: string[]; // shrink mode: the edge cases (ids from edgeToggles) turned off for this field
};

export const KINDS: { kind: Kind; label: string; where: Where[] }[] = [
  { kind: "number", label: "number", where: ["top", "item", "part"] },
  { kind: "list", label: "list", where: ["top", "item", "part"] },
  { kind: "string", label: "string", where: ["top", "item", "part"] },
  { kind: "tuple", label: "tuple", where: ["item"] },
  { kind: "tree", label: "tree", where: ["top"] },
  { kind: "graph", label: "graph", where: ["top"] },
];

const BLANK: Omit<Ingredient, "id" | "kind"> = {
  name: "",
  lo: "",
  hi: "",
  len: "",
  m: "",
  chars: "",
  text: "any",
  distinct: false,
  order: "any",
  total: "",
  totalMin: "",
  zero: false,
  weighted: false,
  connected: false,
  loops: false,
  repeats: false,
  direction: "undirected",
  parents: false,
  rootOut: false,
  rootParent: "-1",
  edgeAs: "list",
  spots: [],
  edgeOff: [],
  helper: false,
  of: [],
};

const DEFAULTS: Record<Kind, Partial<Ingredient>> = {
  number: { name: "n", lo: "1", hi: "8" },
  list: { name: "A", len: "n" },
  string: { name: "s", len: "n", chars: "ab" },
  tuple: {},
  tree: { name: "edges", len: "n", lo: "1", hi: "10" },
  graph: { name: "edges", len: "n", m: "n - 1", lo: "1", hi: "10", connected: true },
};

let nextId = 1;
// a fresh name if this one is taken: A, A2, A3... (taken gets it)
const freshName = (base: string, taken: Set<string>) => {
  let name = base, k = 2;
  while (taken.has(name)) name = `${base}${k++}`;
  taken.add(name);
  return name;
};

export function makeIngredient(kind: Kind, taken: Set<string>, where: Where = "top", patch: Partial<Ingredient> = {}): Ingredient {
  const it: Ingredient = { ...BLANK, id: nextId++, kind, ...DEFAULTS[kind], ...patch };
  if (where !== "top" && kind === "number" && patch.hi === undefined) it.hi = "10";
  it.name = where === "item" ? "" : freshName(patch.name ?? (where === "part" ? "a" : it.name || "x"), taken);
  if (kind === "list" && !patch.of) it.of = [makeIngredient("number", taken, "item")];
  if (kind === "tuple" && !patch.of) it.of = [makeIngredient("number", taken, "part"), makeIngredient("number", taken, "part")];
  return it;
}

export const makeSpot = (): Spot => ({ id: nextId++, at: "0", lo: "1", hi: "1" });
// a top-level list of numbers in any order, with no distinct or sum limit, can have rules for single spots
export const spotsAllowed = (it: Ingredient) =>
  it.kind === "list" && it.of[0]?.kind === "number" && !it.distinct && it.order === "any" && !hasTotal(it);

// what a parent array holds, in words (the page and the code comment both use it)
export const parentsNote = (it: Ingredient) => {
  const [root, next, last] = it.zero ? ["0", "1", "n - 1"] : ["1", "2", "n"];
  return it.rootOut
    ? `the parents of nodes ${next}, ..., ${last} in order (node ${root} is the root, left out); each parent is a smaller node`
    : it.zero
      ? `item i is node i's parent; node 0 is the root and its item is the root's parent; every other parent is a smaller node`
      : `item i is node i + 1's parent; node 1 is the root and the first item is the root's parent; every other parent is a smaller node`;
};

// every name in use, nested ones too
export function allNames(items: Ingredient[]): Set<string> {
  const out = new Set<string>();
  const walk = (it: Ingredient) => {
    if (it.name) out.add(it.name);
    it.of.forEach(walk);
  };
  items.forEach(walk);
  return out;
}

// the buttons that add a field: plain kinds, and a few common shapes built from them
export const PRESETS: { label: string; make: (taken: Set<string>) => Ingredient }[] = [
  { label: "number", make: (t) => makeIngredient("number", t) },
  { label: "list", make: (t) => makeIngredient("list", t) },
  { label: "string", make: (t) => makeIngredient("string", t) },
  {
    label: "list of pairs",
    make: (t) => {
      const l = makeIngredient("number", t, "part", { name: "l", hi: "n" });
      const r = makeIngredient("number", t, "part", { name: "r", lo: l.name, hi: "n" });
      return makeIngredient("list", t, "top", { name: "queries", of: [makeIngredient("tuple", t, "item", { of: [l, r] })] });
    },
  },
  { label: "tree", make: (t) => makeIngredient("tree", t) },
  { label: "graph", make: (t) => makeIngredient("graph", t) },
];

export const DEFAULT_INGREDIENTS = (): Ingredient[] => {
  const taken = new Set<string>();
  return [makeIngredient("number", taken), makeIngredient("list", taken)];
};

// the same field with a new kind: it keeps its id and name
export function changeKind(it: Ingredient, kind: Kind, where: Where, taken: Set<string>): Ingredient {
  const fresh = makeIngredient(kind, taken, where);
  return { ...fresh, id: it.id, name: where === "item" ? "" : it.name || fresh.name };
}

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
// names the generated code uses itself, and words of either language
const RESERVED = new Set([
  "gen_test", "genTest", "solve", "brute", "checker", "answer", "supposedAnswer", "rand", "Rand", "node1", "node2", "item",
  "node", "at", "upTo", "ch", "result", "seen", "spots", "nodes", "lab", "es",
  "tuple", "int", "long", "char", "string", "vector", "array", "auto", "for", "if", "in", "is", "and", "or", "not", "def", "class",
  "return", "lambda", "None", "True", "False", "true", "false", "new", "delete", "rng", "rnd", "pair", "set", "map", "list",
  "range", "sorted", "sample", "choice", "randint", "shuffle", "len", "sum", "min", "max",
]);

// a random size: "1..10" -> ["1", "10"], or null for a plain expression
export const rangeOf = (e: string): [string, string] | null => {
  const m = e.trim().match(/^(.+?)\.\.(.+)$/);
  return m ? [m[1].trim(), m[2].trim()] : null;
};
// the kinds whose length may be a random range (their code uses the length once)
const RANGE_OK: Kind[] = ["list", "string"];

// each expression compiled once (the sample evaluates the same few for every item of a big list)
const compiled = new Map<string, { names: string[]; run: (...args: number[]) => unknown }>();

// evaluates a size / bound expression with the earlier numbers; throws a readable message
export function evalExpr(expr: string, env: Map<string, number>): number {
  const e = expr.trim();
  if (/^\d+$/.test(e) && e.length < 16) return Number(e); // a plain number
  if (!e) throw new Error("is empty");
  let c = compiled.get(e);
  if (!c) {
    if (!/^[\w\s+\-*/%()]+$/.test(e)) throw new Error(`"${e}": use numbers, earlier names and + - * / ( )`);
    const names = [...new Set(e.match(/[A-Za-z_]\w*/g) ?? [])];
    c = { names, run: Function(...names, `"use strict"; return (${e.replace(/(\d)_(\d)/g, "$1$2")});`) as (...args: number[]) => unknown };
    if (compiled.size > 500) compiled.clear();
    compiled.set(e, c);
  }
  for (const n of c.names) if (!env.has(n)) throw new Error(`"${n}" isn't a number defined above`);
  const v = c.run(...c.names.map((n) => env.get(n)!));
  if (typeof v !== "number" || !Number.isFinite(v)) throw new Error(`"${e}" isn't a number`);
  return Math.floor(v);
}

// ---- preview ----

const rand = (lo: number, hi: number) => lo + Math.floor(Math.random() * (hi - lo + 1));
const shuffled = <T,>(a: T[]) => {
  for (let i = a.length - 1; i > 0; i--) {
    const j = rand(0, i);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const MAX_PREVIEW = 200_000; // values in one sample, all fields together

class Tup {
  xs: Value[];
  constructor(xs: Value[]) {
    this.xs = xs;
  }
}
type Value = number | string | null | Value[] | Tup;
// Python's way of writing a value: [lists] and (tuples)
const fmt = (v: Value): string =>
  v === null ? "None" : typeof v === "number" ? String(v) : typeof v === "string" ? JSON.stringify(v) : v instanceof Tup ? `(${v.xs.map(fmt).join(", ")})` : `[${v.map(fmt).join(", ")}]`;
// fmt, but stops once it has more than limit characters (the page shows only the start of a long sample)
const SHOWN = 3000;
const fmtShort = (v: Value, limit = SHOWN): string => {
  let out = "";
  const full = {};
  const add = (t: string) => {
    out += t;
    if (out.length > limit) throw full;
  };
  const walk = (v: Value): void => {
    if (v === null || typeof v !== "object") return add(fmt(v));
    const [open, close, xs] = v instanceof Tup ? ["(", ")", v.xs] : ["[", "]", v];
    add(open);
    xs.forEach((x, i) => {
      if (i) add(", ");
      walk(x);
    });
    add(close);
  };
  try {
    walk(v);
  } catch (e) {
    if (e !== full) throw e;
  }
  return out.slice(0, limit + 1); // (one past the limit: the page sees it's long and adds "…")
};
const compare = (a: Value, b: Value): number => {
  if (a instanceof Tup) a = a.xs;
  if (b instanceof Tup) b = b.xs;
  if (typeof a === "number" && typeof b === "number") return a - b;
  if (typeof a === "string" && typeof b === "string") return a < b ? -1 : a > b ? 1 : 0;
  if (Array.isArray(a) && Array.isArray(b)) {
    for (let i = 0; i < Math.min(a.length, b.length); i++) {
      const c = compare(a[i], b[i]);
      if (c) return c;
    }
    return a.length - b.length;
  }
  return 0;
};

class Fail extends Error {
  id: number;
  constructor(id: number, msg: string) {
    super(msg);
    this.id = id;
  }
}

export type Preview = { lines: { name: string; text: string; helper: boolean }[]; errors: Map<number, string> };

// a list with a limit on its items' sum (numbers) or total length (plain strings)
export const totalKind = (it: Ingredient) =>
  it.kind === "list" && it.of[0] ? (it.of[0].kind === "number" ? "sum" : it.of[0].kind === "string" && it.of[0].text === "any" ? "length" : null) : null;
const anyTotal = (it: Ingredient) => !!(it.total.trim() || it.totalMin.trim());
const hasTotal = (it: Ingredient) => anyTotal(it) && totalKind(it) !== null;
// a string's length as [shortest, longest]: "1..10" or a plain "n"
const lengthRange = (it: Ingredient): [string, string] => rangeOf(it.len) ?? [it.len, it.len];

const hashable = (it: Ingredient): boolean =>
  it.kind === "number" || it.kind === "string" || (it.kind === "tuple" && it.of.every((p) => p.kind === "number" || p.kind === "string"));

// names must be valid, not reserved and used once in the whole test, and so on. Returns the top-level fields
// with a problem somewhere inside (they are left out of the sample)
function check(items: Ingredient[], errors: Map<number, string>) {
  const seen = new Set<string>();
  const bad = new Set<number>();
  const walk = (it: Ingredient, where: Where, top: number) => {
    const fail = (msg: string) => {
      if (!errors.has(it.id)) errors.set(it.id, msg);
      bad.add(top);
    };
    if (where !== "item") {
      if (!IDENT.test(it.name)) fail("name: letters, digits and _, not starting with a digit");
      else if (RESERVED.has(it.name)) fail(`"${it.name}" is a reserved word in Python or C++, or used by the generated code`);
      else if (seen.has(it.name)) fail(`"${it.name}" is already used`);
      seen.add(it.name);
    }
    if (!KINDS.find((k) => k.kind === it.kind)!.where.includes(where)) fail(`a ${it.kind} can't go here`);
    if (!RANGE_OK.includes(it.kind) && (rangeOf(it.len) || rangeOf(it.m)))
      fail("a random size (a..b) only works for list and string lengths; put a number above and use its name");
    if (it.kind === "list" && !it.of[0]) fail("pick what the list holds");
    if (it.kind === "list" && it.distinct && it.of[0] && !hashable(it.of[0])) fail("distinct works for lists of numbers, strings, and tuples of those");
    if (it.kind === "tuple" && it.of.length < 2) fail("a tuple needs at least 2 parts");
    if (it.kind === "list" && anyTotal(it) && !hasTotal(it)) fail("a sum limit works for lists of numbers and of plain strings");
    if (it.kind === "list" && isStrict(it.order) && it.of[0] && it.of[0].kind !== "number")
      fail("strictly increasing / decreasing is for lists of numbers: use sorted, with distinct for no repeats");
    if (it.kind === "list" && isStrict(it.order) && !it.distinct) fail("a strict order needs distinct");
    if (hasTotal(it) && it.distinct) fail(`${isStrict(it.order) ? "a strict order" : "distinct"} and a sum limit together aren't supported`);
    if (it.kind === "graph" && it.loops && it.direction === "dag") fail("a DAG can't have an edge from a node to itself (that's a cycle)");
    if (it.spots.length && !(where === "top" && spotsAllowed(it)))
      fail("rules for one spot work for a top-level list of numbers, without distinct, an order or a sum limit");
    if (it.kind === "string" && it.text === "brackets" && (!it.chars || it.chars.length % 2)) fail('which brackets: each open bracket followed by its close, like "()" or "()[]{}"');
    it.of.forEach((c) => walk(c, it.kind === "list" ? "item" : "part", top));
  };
  for (const it of items) walk(it, "top", it.id);
  return bad;
}

// one random test, shown as Python-style values; errors are per field (nested ones too)
export function preview(items: Ingredient[]): Preview {
  const errors = new Map<number, string>();
  const bad = check(items, errors);
  const env = new Map<string, number>();
  const lines: Preview["lines"] = [];
  let budget = MAX_PREVIEW;

  const value = (it: Ingredient, env: Map<string, number>): Value => {
    const fail = (msg: string): never => {
      throw new Fail(it.id, msg);
    };
    const num = (label: string, e: string) => {
      try {
        return evalExpr(e, env);
      } catch (err) {
        return fail(`${label} ${(err as Error).message}`);
      }
    };
    const size = (label: string, e: string, min = 0) => {
      const r = rangeOf(e);
      let v: number;
      if (r) {
        const lo = num(`${label} from`, r[0]), hi = num(`${label} to`, r[1]);
        if (lo > hi) fail(`${label}: ${lo}..${hi} is empty`);
        v = rand(lo, hi);
      } else v = num(label, e);
      if (v < min) fail(`${label} came out as ${v} (must be at least ${min})`);
      budget -= v;
      if (budget < 0) fail(`${label} came out as ${v}: too big to preview (the code still works)`);
      return v;
    };
    const range = (label = "") => {
      const lo = num(`${label}low`, it.lo), hi = num(`${label}high`, it.hi);
      if (lo > hi) fail(`${label}low (${lo}) is above ${label}high (${hi})`);
      return [lo, hi] as const;
    };
    const base = it.zero ? 0 : 1;
    const edges = (es: number[][], w: readonly [number, number] | null) =>
      es.map((e) => (w ? [...e, rand(w[0], w[1])] : e)).map((e) => (it.edgeAs === "tuple" ? new Tup(e) : e));

    switch (it.kind) {
      case "number": {
        const [lo, hi] = range();
        return rand(lo, hi);
      }
      case "string": {
        const n = size("length", it.len);
        if (it.text === "brackets") {
          const len = n - (n % 2);
          let s = "";
          const closers: string[] = [];
          for (let i = 0; i < len; i++) {
            if (closers.length && (closers.length === len - i || rand(0, 1))) s += closers.pop();
            else {
              const k = rand(0, it.chars.length / 2 - 1);
              s += it.chars[2 * k];
              closers.push(it.chars[2 * k + 1]);
            }
          }
          return s;
        }
        const cs = expandChars(it.chars);
        if (!cs) fail("characters is empty");
        const one = () => cs[rand(0, cs.length - 1)];
        if (it.text === "palindrome") {
          const half = Array.from({ length: (n + 1) >> 1 }, one);
          return [...half, ...half.slice(0, n >> 1).reverse()].join("");
        }
        return Array.from({ length: n }, one).join("");
      }
      case "list": {
        const n = size("length", it.len);
        const item = it.of[0];
        let a: Value[];
        if (it.distinct) {
          const keys = new Set<string>();
          a = [];
          for (let tries = 0; a.length < n && tries < 20 * n + 100; tries++) {
            const v = value(item, env);
            if (keys.has(fmt(v))) continue;
            keys.add(fmt(v));
            a.push(v);
          }
          if (a.length < n) fail(`couldn't make ${n} different items (got ${a.length}): give the items more room`);
        } else if (hasTotal(it)) {
          // each item leaves room for the ones still to come: they can't go below lo or above hi
          const [lo, hi] = totalKind(it) === "sum" ? [num("item low", item.lo), num("item high", item.hi)] : lengthRange(item).map((e) => num("item length", e));
          if (lo > hi) fail(`the items go from ${lo} to ${hi}`);
          const most = it.total.trim() ? Math.min(n * hi, num("at most", it.total)) : n * hi;
          const least = it.totalMin.trim() ? Math.max(n * lo, num("at least", it.totalMin)) : n * lo;
          if (least > most) fail(`${n} items from ${lo} to ${hi} can't add up to between ${it.totalMin || "any"} and ${it.total || "any"}`);
          const cs = expandChars(item.chars);
          if (totalKind(it) === "length" && !cs) fail("the strings' characters are empty");
          a = [];
          let sum = 0;
          for (let i = 0; i < n; i++) {
            const rest = n - 1 - i;
            const k = rand(Math.max(lo, least - sum - rest * hi), Math.min(hi, most - sum - rest * lo));
            sum += k;
            a.push(totalKind(it) === "sum" ? k : Array.from({ length: k }, () => cs[rand(0, cs.length - 1)]).join(""));
          }
          shuffled(a);
        } else a = Array.from({ length: n }, () => value(item, env));
        if (it.order !== "any") a.sort(compare);
        if (isDown(it.order)) a.reverse();
        for (const sp of it.spots) {
          const at = num("index", sp.at), lo = num("low", sp.lo), hi = num("high", sp.hi);
          if (lo > hi) fail(`index ${sp.at}: low (${lo}) is above high (${hi})`);
          if (at >= 0 && at < a.length) a[at] = rand(lo, hi); // (a list too short for it has no such spot)
        }
        return a;
      }
      case "tuple": {
        const inner = new Map(env); // a part can use the parts before it
        return new Tup(
          it.of.map((p) => {
            const v = value(p, inner);
            if (typeof v === "number") inner.set(p.name, v);
            return v;
          }),
        );
      }
      case "tree": {
        const n = size("nodes", it.len, 1);
        if (it.parents) {
          // node base is the root; every other node's parent is a smaller node
          const rest = Array.from({ length: n - 1 }, (_, k) => rand(base, base + k));
          return it.rootOut ? rest : [num("root's parent", it.rootParent), ...rest];
        }
        const w = it.weighted ? range("weight ") : null;
        const lab = shuffled(Array.from({ length: n }, (_, i) => i + base));
        return edges(Array.from({ length: n - 1 }, (_, k) => [lab[rand(0, k)], lab[k + 1]]), w);
      }
      case "graph": {
        const n = size("nodes", it.len, 1);
        const m = size("edges", it.m);
        const most = it.repeats ? (it.loops || n > 1 ? Infinity : 0) : (n * (n - 1)) / 2 + (it.loops ? n : 0);
        if (m > most) fail(`${n} nodes can have at most ${most} edges with these settings, asked for ${m}`);
        if (it.connected && m < n - 1) fail(`connected needs at least ${n - 1} edges for ${n} nodes, asked for ${m}`);
        const w = it.weighted ? range("weight ") : null;
        // nodes in a random order; every edge goes from earlier to later in it, so as a directed graph it has no cycle
        const lab = shuffled(Array.from({ length: n }, (_, i) => i + base));
        const es = new Map<string, [number, number]>(); // positions in lab, first <= second (with repeats, every edge gets its own key)
        const add = (i: number, j: number) => es.set(it.repeats ? String(es.size) : `${Math.min(i, j)},${Math.max(i, j)}`, [Math.min(i, j), Math.max(i, j)]);
        if (it.connected) for (let k = 1; k < n; k++) add(rand(0, k - 1), k);
        while (es.size < m) {
          const i = rand(0, n - 1), j = rand(0, n - 1);
          if (i !== j || it.loops) add(i, j);
        }
        const flip = it.direction === "directed";
        return edges(shuffled([...es.values()]).map(([i, j]) => (flip && rand(0, 1) ? [lab[j], lab[i]] : [lab[i], lab[j]])), w);
      }
    }
  };

  for (const it of items) {
    if (bad.has(it.id)) continue;
    try {
      const v = value(it, env);
      if (typeof v === "number") env.set(it.name, v);
      lines.push({ name: it.name, text: fmtShort(v), helper: it.helper });
    } catch (err) {
      errors.set(err instanceof Fail ? err.id : it.id, (err as Error).message);
    }
  }
  return { lines, errors };
}

// ---- edge cases (shrink mode) ----

// one toggle on a card: its id (kept in edgeOff while turned off) and its label
export type EdgeToggle = { id: string; label: string };
const isRange = (e: string) => rangeOf(e) !== null;

// the edge cases a field can lean to, given the list or tuple it's inside (if any). Only what its own rand
// calls can do: a number inside a list of numbers has none, its list has them
export function edgeToggles(it: Ingredient, parent?: Ingredient): EdgeToggle[] {
  const out: EdgeToggle[] = [];
  const length = (e: string) => isRange(e) && out.push({ id: "short", label: "shortest" }, { id: "long", label: "longest" });
  switch (it.kind) {
    case "number":
      if (parent?.kind === "list") return out;
      out.push({ id: "low", label: "the min" }, { id: "high", label: "the max" });
      if (parent?.kind === "tuple" && !usedAsSize(parent.of, parent.of.indexOf(it))) out.push({ id: "same", label: "same in every item" });
      return out;
    case "list": {
      length(it.len);
      if (it.of[0]?.kind !== "number") return out;
      out.push({ id: "allLow", label: "every value the min" }, { id: "allHigh", label: "every value the max" });
      if (!it.distinct) out.push({ id: "allSame", label: "all values equal" });
      if (it.order === "any" && !hasTotal(it)) out.push({ id: "sorted", label: "sorted" }, { id: "reversed", label: "reversed" });
      return out;
    }
    case "string":
      length(it.len);
      if (it.text === "any" && !(parent?.kind === "list" && hasTotal(parent))) out.push({ id: "oneLetter", label: "one letter only" });
      return out;
    case "tree":
      return [{ id: "line", label: "a line (one long path)" }, { id: "star", label: "a star (one center node)" }];
    case "graph":
      if (it.connected) out.push({ id: "line", label: "a line plus random edges" }, { id: "star", label: "a star plus random edges" });
      if (it.weighted) out.push({ id: "wLow", label: "every weight the min" }, { id: "wHigh", label: "every weight the max" }, { id: "wSame", label: "all weights equal" });
      return out;
    default:
      return out;
  }
}

// what each toggle turns off in one rand call: the names Rand uses, by which call it is
const EDGE_NAMES = {
  size: { low: ["smallest"], high: ["biggest"] },
  value: { low: ["lowest"], high: ["highest"], same: ["all equal"] },
  length: { short: ["smallest"], long: ["biggest"] },
  list: { allLow: ["all lowest"], allHigh: ["all highest"], allSame: ["all equal"], sorted: ["sorted"], reversed: ["reversed"] },
  string: { oneLetter: ["one letter"] },
  shape: { line: ["line"], star: ["star"] },
  parents: { line: ["highest"], star: ["lowest", "all equal"] }, // a parent array is values: all the highest parents make a line
  weights: { wLow: ["lowest"], wHigh: ["highest"], wSame: ["all equal"] },
  spot: { allLow: ["lowest"], allHigh: ["highest"], allSame: ["all equal"] }, // a rule for one spot follows its list
} satisfies Record<string, Record<string, string[]>>;
const edgesOff = (it: Ingredient, parent: Ingredient | undefined, call: keyof typeof EDGE_NAMES): string[] => {
  const offered = new Set(edgeToggles(it, parent).map((t) => t.id));
  const names: Record<string, string[]> = EDGE_NAMES[call];
  const off = (it.edgeOff ?? []).filter((id) => offered.has(id)).flatMap((id) => names[id] ?? []);
  if (call === "list" && it.order !== "any") off.push("sorted", "reversed"); // it gets sorted anyway
  return [...new Set(off)];
};

// ---- code ----

export type Mode = "plain" | "shrink";
// uses: the helpers the code calls (palindrome, unique, ...)
export type Code = { body: string; uses: Set<string> };

export const py = (e: string) => e.trim().replace(/\//g, "//").replace(/\/\/\/\//g, "//");
export const cpp = (e: string) => e.trim();
export const quote = (s: string) => JSON.stringify(s); // a valid string literal in both languages for plain characters
const indent = (code: string) => code.split("\n").map((l) => (l ? "    " + l : l)).join("\n");
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const mentions = (e: string, name: string) => new RegExp(`\\b${name}\\b`).test(e);
// the inputs of solve, in order
export const inputs = (items: Ingredient[]) => items.filter((it) => !it.helper);

const usesName = (it: Ingredient, name: string): boolean => [it.lo, it.hi, it.len, it.m].some((e) => mentions(e, name)) || it.of.some((c) => usesName(c, name));
const sizeUses = (it: Ingredient, name: string): boolean => [it.len, it.m].some((e) => mentions(e, name)) || it.of.some((c) => sizeUses(c, name));
// does a later part of this tuple use an earlier one (r from l to n)? Then the parts are made one by one
const partsDepend = (it: Ingredient) => it.of.some((p, i) => it.of.slice(i + 1).some((q) => usesName(q, p.name)));
// a part some later part uses as a size is drawn as a size, so the shrinker grows it like one
const usedAsSize = (parts: Ingredient[], i: number) => parts.slice(i + 1).some((q) => sizeUses(q, parts[i].name));

// ---- Python ----

export function pythonCode(items: Ingredient[], mode: Mode): Code {
  const S = mode === "shrink";
  const uses = new Set<string>();
  // rand, or rand without some edge cases for the call that follows
  const R = (off: string[] = []) => (off.length ? `rand.no_edge_cases(${off.map(quote).join(", ")})` : "rand");
  const number = (lo: string, hi: string, isSize: boolean, off: string[] = []) => (S ? `${R(off)}.${isSize ? "number" : "value"}(${lo}, ${hi})` : `randint(${lo}, ${hi})`);
  const size = (e: string, off: string[] = []) => {
    const r = rangeOf(e);
    return r ? number(py(r[0]), py(r[1]), true, off) : py(e);
  };
  const helper = (name: string) => (uses.add(name), S ? `rand.${name}` : `_${name}`);
  // the limits a list gives: sum_at_most=20, sum_at_least=5
  const limits = (it: Ingredient, what: string) =>
    [it.total.trim() && `${what}_at_most=${py(it.total)}`, it.totalMin.trim() && `${what}_at_least=${py(it.totalMin)}`].filter(Boolean).join(", ");

  // an expression for one value of it. A tuple whose parts depend on each other gets a function, put in out first
  const value = (it: Ingredient, out: string[], owner: string, isSize: boolean, parent?: Ingredient): string => {
    switch (it.kind) {
      case "number":
        return number(py(it.lo), py(it.hi), isSize, edgesOff(it, parent, isSize ? "size" : "value"));
      case "string": {
        const N = size(it.len, edgesOff(it, parent, "length"));
        if (it.text === "brackets") return `${helper("brackets")}(${N}, ${quote(it.chars)})`;
        const cs = quote(expandChars(it.chars));
        if (it.text === "palindrome") return `${helper("palindrome")}(${N}, ${cs})`;
        return S ? `${R(edgesOff(it, parent, "string"))}.string(${N}, ${cs})` : `"".join(choice(${cs}) for _ in range(${N}))`;
      }
      case "list": {
        const N = size(it.len, edgesOff(it, parent, "length")), item = it.of[0], L = R(edgesOff(it, parent, "list"));
        let e: string;
        if (hasTotal(it) && item.kind === "number") {
          const [a, b] = [py(item.lo), py(item.hi)];
          e = `${S ? `${L}.numbers` : helper("numbers")}(${N}, ${a}, ${b}, ${limits(it, "sum")})`;
        } else if (hasTotal(it)) {
          const [a, b] = lengthRange(item).map(py), cs = quote(expandChars(item.chars));
          if (!S) uses.add("numbers"); // (_strings uses _numbers)
          e = `${helper("strings")}(${N}, ${a}, ${b}, ${cs}, ${limits(it, "total_length")})`;
        } else if (item.kind === "number") {
          const [a, b] = [py(item.lo), py(item.hi)];
          if (it.distinct) e = S ? `${L}.distinct(${N}, ${a}, ${b})` : `sample(range(${a}, ${b} + 1), ${N})`;
          else e = S ? `${L}.numbers(${N}, ${a}, ${b})` : `[randint(${a}, ${b}) for _ in range(${N})]`;
        } else {
          const one = value(item, out, `${owner}_item`, false, it);
          const maker = one.match(/^(\w+)\(\)$/)?.[1];
          e = it.distinct ? `${helper("unique")}(${N}, ${maker ?? `lambda: ${one}`})` : `[${one} for _ in range(${N})]`;
        }
        return it.order === "any" ? e : `sorted(${e}${isDown(it.order) ? ", reverse=True" : ""})`;
      }
      case "tuple": {
        if (!partsDepend(it)) return `(${it.of.map((p, i) => value(p, out, `${owner}_${p.name}`, usedAsSize(it.of, i), it)).join(", ")})`;
        const body: string[] = [];
        it.of.forEach((p, i) => body.push(`${p.name} = ${value(p, body, `${owner}_${p.name}`, usedAsSize(it.of, i), it)}`));
        out.push(`def ${owner}():  # one item of ${owner.replace(/_item$/, "")}`, indent(body.join("\n")), `    return (${it.of.map((p) => p.name).join(", ")})`);
        return `${owner}()`;
      }
      default:
        throw new Error(`a ${it.kind} can only be a field on its own`);
    }
  };

  const out: string[] = [];
  for (const it of items) {
    const n = it.name, base = it.zero ? 0 : 1, lo = py(it.lo), hi = py(it.hi), N = py(it.len);
    const nodes = base ? `range(1, ${N} + 1)` : `range(${N})`;
    const edge = (a: string, b: string) => {
      const inside = it.weighted ? `${a}, ${b}, ${number(lo, hi, false, edgesOff(it, undefined, "weights"))}` : `${a}, ${b}`;
      return it.edgeAs === "tuple" ? `(${inside})` : `[${inside}]`;
    };
    if (it.kind === "tree" && it.parents) {
      const rest = `[${number(String(base), "node - 1", false, edgesOff(it, undefined, "parents"))} for node in range(${base + 1}, ${N}${base ? " + 1" : ""})]`;
      out.push(`${n} = ${it.rootOut ? rest : `[${py(it.rootParent)}] + ${rest}`}  # ${parentsNote(it)}`);
    } else if ((it.kind === "tree" || it.kind === "graph") && S) {
      const call =
        it.kind === "tree"
          ? `${R(edgesOff(it, undefined, "shape"))}.tree(${N}, first_node=${base})`
          : `${R(edgesOff(it, undefined, "shape"))}.graph(${N}, ${py(it.m)}, first_node=${base}, connected=${it.connected ? "True" : "False"}${it.direction === "directed" ? ", directed=True" : ""}${it.loops ? ", loops=True" : ""}${it.repeats ? ", repeats=True" : ""})`;
      // (Rand gives (a, b) tuples)
      out.push(`${n} = ${it.weighted || it.edgeAs === "list" ? `[${edge("node1", "node2")} for node1, node2 in ${call}]` : call}`);
    } else if (it.kind === "tree") {
      out.push(`_lab = sample(${nodes}, ${N})  # random labels, so node ${base} isn't always the root`);
      out.push(`${n} = [${edge("_lab[randint(0, i - 1)]", "_lab[i]")} for i in range(1, ${N})]`);
    } else if (it.kind === "graph") {
      out.push(`_lab = sample(${nodes}, ${N})  # ${it.direction === "dag" ? "a random order; every edge goes forward in it, so there is no cycle" : "random labels"}`);
      const put = it.repeats ? "append" : "add";
      out.push(`if ${tooManyEdges(N, py(it.m), it, true)}:`, `    raise ValueError("impossible: too many edges for the nodes")`);
      out.push(`_es = ${it.repeats ? "[]" : "set()"}  # pairs of positions in _lab, first ${it.loops ? "<=" : "<"} second`);
      if (it.connected) out.push(`for i in range(1, ${N}): _es.${put}((randint(0, i - 1), i))  # a random tree first, so it is connected`);
      out.push(`while len(_es) < ${py(it.m)}:  # ${it.loops ? "edges from a node to itself allowed" : "no edge from a node to itself"}, ${it.repeats ? "repeats allowed" : "no edge twice"}`);
      out.push(it.loops ? `    _es.${put}(tuple(sorted((randint(0, ${N} - 1), randint(0, ${N} - 1)))))` : `    _es.${put}(tuple(sorted(sample(range(${N}), 2))))`);
      if (it.direction === "directed") out.push(`_es = [(j, i) if randint(0, 1) else (i, j) for i, j in _es]  # some edges point back, so there can be cycles`);
      out.push(`${n} = [${edge("_lab[i]", "_lab[j]")} for i, j in _es]`);
      out.push(`shuffle(${n})`);
    } else out.push(`${n} = ${value(it, out, n, it.kind === "number")}`);
    for (const sp of it.spots) {
      const at = py(sp.at), lo = py(sp.lo), hi = py(sp.hi);
      const there = /^\d+$/.test(at) ? `len(${n}) > ${at}` : `0 <= ${at} < len(${n})`;
      out.push(`if ${there}: ${n}[${at}] = ${lo === hi ? lo : number(lo, hi, false, edgesOff(it, undefined, "spot"))}  # a rule for one spot`);
    }
  }
  return { body: out.join("\n"), uses };
}

export const PY_SETUP = "from random import randint, choice, sample, shuffle";

// plain mode's helpers (shrink mode has them in Rand)
const PY_HELPERS: Record<string, string> = {
  numbers: `def _numbers(count, lo, hi, sum_at_most=None, sum_at_least=None):  # count numbers from lo to hi, their sum within the limits
    most, least = count * hi, count * lo
    if sum_at_most is not None:
        most = min(most, sum_at_most)
    if sum_at_least is not None:
        least = max(least, sum_at_least)
    if least > most:
        wanted = " and ".join(f"{word} {limit}" for word, limit in (("at least", sum_at_least), ("at most", sum_at_most)) if limit is not None)
        raise ValueError(f"impossible: {count} values from {lo} to {hi} can't add up to {wanted}")
    out, total = [], 0
    for i in range(count):
        rest = count - 1 - i  # leaves room for the ones still to come: each is at least lo and at most hi
        out.append(randint(max(lo, least - total - rest * hi), min(hi, most - total - rest * lo)))
        total += out[-1]
    shuffle(out)  # (otherwise the first ones tend to be the biggest)
    return out`,
  strings: `def _strings(count, shortest, longest, chars, total_length_at_most=None, total_length_at_least=None):  # their total length within the limits
    return ["".join(choice(chars) for _ in range(length)) for length in _numbers(count, shortest, longest, total_length_at_most, total_length_at_least)]`,
  palindrome: `def _palindrome(length, chars):
    half = [choice(chars) for _ in range((length + 1) // 2)]
    return "".join(half + half[::-1][length % 2:])`,
  brackets: `def _brackets(length, pairs):  # balanced, like "(()[])"; an odd length is one shorter
    length -= length % 2
    out, closers = [], []
    for i in range(length):
        if closers and (len(closers) == length - i or randint(0, 1)):
            out.append(closers.pop())
        else:
            k = randint(0, len(pairs) // 2 - 1)
            out.append(pairs[2 * k])
            closers.append(pairs[2 * k + 1])
    return "".join(out)`,
  unique: `def _unique(count, make):  # count different values from make()
    out, seen = [], set()
    while len(out) < count:
        x = make()
        if repr(x) not in seen:
            seen.add(repr(x))
            out.append(x)
    return out`,
};

const example = (names: string[]) => (names.length ? `solve(${names.join(", ")})` : "solve()");

// the whole copy block: a function that returns one random test, with how to call it on top
export function pythonProgram(items: Ingredient[]): string {
  const names = inputs(items).map((i) => i.name);
  const got = names.length === 1 ? names[0] : names.join(", ");
  const { body, uses } = pythonCode(items, "plain");
  const helpers = Object.keys(PY_HELPERS).filter((h) => uses.has(h)).map((h) => PY_HELPERS[h]);
  return [
    PY_SETUP,
    "",
    "",
    "# one random test. Use it like:",
    `#     ${got} = gen_test()`,
    `#     print(${example(names)})`,
    "def gen_test():",
    ...(helpers.length ? [indent(helpers.join("\n\n")), ""] : []),
    indent(body || "pass"),
    names.length ? "    # add your own randomization logic here if needed, or skip invalid cases if needed" : "",
    names.length ? `    return ${got}` : "",
  ].join("\n").trimEnd();
}

// ---- C++ ----

const isBig = (...es: string[]) => (es.join(" ").match(/\d+/g) ?? []).some((d) => Number(d) > 2_147_483_647);

// edges as lists: vector<vector<int>> (LeetCode's way); as tuples: pairs, or tuples of 3 with a weight
const edgesType = (it: Ingredient) => (it.edgeAs === "list" ? "vector<vector<int>>" : it.weighted ? "vector<tuple<int, int, int>>" : "vector<pair<int, int>>");

export function cppType(it: Ingredient): string {
  switch (it.kind) {
    case "number":
      return isBig(it.lo, it.hi) ? "long long" : "int";
    case "string":
      return "string";
    case "list":
      return `vector<${cppType(it.of[0])}>`;
    case "tuple":
      return `${it.of.length === 2 ? "pair" : "tuple"}<${it.of.map(cppType).join(", ")}>`;
    case "tree":
      return it.parents ? "vector<int>" : edgesType(it);
    case "graph":
      return edgesType(it);
  }
}

// plain mode: when n nodes can't have m edges (so the loop that picks them would never end)
const tooManyEdges = (n: string, m: string, it: Ingredient, isPy: boolean) =>
  it.repeats
    ? `${m} > 0 ${isPy ? "and" : "&&"} ${n} < ${it.loops ? 1 : 2}`
    : `${m} > ${n} * (${n} - 1) ${isPy ? "//" : "/"} 2${it.loops ? ` + ${n}` : ""}`;

// the optional switches of C++'s rand.graph, written up to the last one that is on: , /*directed=*/false, /*loops=*/true
const graphFlags = (it: Ingredient) => {
  const flags: [string, boolean][] = [["directed", it.direction === "directed"], ["loops", it.loops], ["repeats", it.repeats]];
  const last = flags.map(([, on]) => on).lastIndexOf(true);
  return flags.slice(0, last + 1).map(([name, on]) => `, /*${name}=*/${on}`).join("");
};

export function cppCode(items: Ingredient[], mode: Mode): Code {
  const S = mode === "shrink";
  const uses = new Set<string>();
  // rand, or rand without some edge cases for the call that follows
  const R = (off: string[] = []) => (off.length ? `rand.noEdgeCases({${off.map(quote).join(", ")}})` : "rand");
  const number = (lo: string, hi: string, isSize: boolean, off: string[] = []) => (S ? `${R(off)}.${isSize ? "number" : "value"}(${lo}, ${hi})` : `rnd(${lo}, ${hi})`);
  const size = (e: string, off: string[] = []) => {
    const r = rangeOf(e);
    return r ? number(cpp(r[0]), cpp(r[1]), true, off) : cpp(e);
  };
  const helper = (name: string) => (uses.add(name), S ? `rand.${name}` : `${name}Of`);
  // the limits a list gives: /*sumAtMost=*/20, /*sumAtLeast=*/5. A missing one is LLONG_MAX / LLONG_MIN; one at the end can be left out
  const limits = (it: Ingredient, what: string, optional: boolean) => {
    const most = it.total.trim() ? cpp(it.total) : "LLONG_MAX", least = it.totalMin.trim() ? cpp(it.totalMin) : "LLONG_MIN";
    const out = [`/*${what}AtMost=*/${most}`, `/*${what}AtLeast=*/${least}`];
    return (optional && least === "LLONG_MIN" ? out.slice(0, 1) : out).join(", ");
  };

  // an expression for one value of it, or null if it takes statements. (Returns null before writing to out.)
  const simple = (it: Ingredient, out: string[], owner: string, isSize: boolean, parent?: Ingredient): string | null => {
    const length = () => size(it.len, edgesOff(it, parent, "length"));
    switch (it.kind) {
      case "number":
        return number(cpp(it.lo), cpp(it.hi), isSize, edgesOff(it, parent, isSize ? "size" : "value"));
      case "string": {
        const N = length();
        if (it.text === "brackets") return `${helper("brackets")}(${N}, ${quote(it.chars)})`;
        const cs = quote(expandChars(it.chars));
        return it.text === "palindrome" ? `${helper("palindrome")}(${N}, ${cs})` : S ? `${R(edgesOff(it, parent, "string"))}.text(${N}, ${cs})` : `${helper("text")}(${N}, ${cs})`;
      }
      case "list": {
        const item = it.of[0], L = R(edgesOff(it, parent, "list"));
        if (it.order !== "any") return null;
        if (hasTotal(it) && item.kind === "number") return S ? `${L}.numbers(${length()}, ${cpp(item.lo)}, ${cpp(item.hi)}, ${limits(it, "sum", true)})` : null;
        if (hasTotal(it)) {
          const [a, b] = lengthRange(item).map(cpp);
          if (!S) uses.add("numbers"); // (stringsOf uses numbersOf)
          return `${helper("strings")}(${length()}, ${a}, ${b}, ${quote(expandChars(item.chars))}, ${limits(it, "totalLength", S)})`;
        }
        if (item.kind === "number") return S ? `${L}.${it.distinct ? "distinct" : "numbers"}(${length()}, ${cpp(item.lo)}, ${cpp(item.hi)})` : null;
        if (!it.distinct) return null;
        return `${helper("unique")}(${length()}, ${maker(item, out, `${owner}Item`, it)})`;
      }
      case "tuple":
        return partsDepend(it) ? null : `${cppType(it)}{${it.of.map((p, i) => value(p, out, `${owner}${cap(p.name)}`, usedAsSize(it.of, i), it)).join(", ")}}`;
      default:
        return null;
    }
  };
  // an expression for one value: simple, or a call to a lambda put in out first
  const value = (it: Ingredient, out: string[], owner: string, isSize: boolean, parent?: Ingredient) =>
    simple(it, out, owner, isSize, parent) ?? `${maker(it, out, owner, parent)}()`;
  // a lambda that makes one value: a short one written in place, or the name of one put in out
  const maker = (it: Ingredient, out: string[], owner: string, parent?: Ingredient): string => {
    const body: string[] = [];
    const e = simple(it, body, owner, false, parent);
    // (a tuple's type is already in the lambda's: return {a, b}, not pair<int, int>{a, b})
    if (e !== null && !body.length) return `[&]() -> ${cppType(it)} { return ${e.startsWith(cppType(it) + "{") ? e.slice(cppType(it).length) : e}; }`;
    if (e !== null) body.push(`return ${e};`);
    else if (it.kind === "tuple") {
      it.of.forEach((p, i) => body.push(`${cppType(p)} ${p.name} = ${value(p, body, `${owner}${cap(p.name)}`, usedAsSize(it.of, i), it)};`));
      body.push(`return {${it.of.map((p) => p.name).join(", ")}};`);
    } else body.push(...statements(it, "result", body, owner, parent), "return result;");
    out.push(`auto ${owner} = [&]() -> ${cppType(it)} {${it.kind === "tuple" ? `  // one item of ${owner.replace(/Item$/, "")}` : ""}`, indent(body.join("\n")), "};");
    return owner;
  };
  // statements that declare v and fill it with a random value of it (lambdas they call go in out)
  const statements = (it: Ingredient, v: string, out: string[], owner: string, parent?: Ingredient): string[] => {
    const T = cppType(it), lo = cpp(it.lo), hi = cpp(it.hi), N = cpp(it.len), base = it.zero ? 0 : 1;
    const e = simple(it, out, owner, it.kind === "number", parent);
    if (e !== null) return [`${T} ${v} = ${e};`];
    const lines: string[] = [];
    if (it.kind === "list") {
      const item = it.of[0], len = size(it.len, edgesOff(it, parent, "length"));
      const unsorted = simple({ ...it, order: "any", edgeOff: [...(it.edgeOff ?? []), "sorted", "reversed"] }, out, owner, false, parent); // (sorted after, so those two are off)
      if (unsorted !== null) lines.push(`${T} ${v} = ${unsorted};`);
      else if (hasTotal(it)) lines.push(`${T} ${v};`, `${helper("numbers")}(${v}, ${len}, ${cpp(item.lo)}, ${cpp(item.hi)}, ${limits(it, "sum", false)});`);
      else if (item.kind === "number" && it.distinct) {
        lines.push(`${T} ${v}(${len});`, `{`, `    set<${cppType(item)}> seen;`);
        lines.push(`    for (auto& item : ${v}) do item = ${number(cpp(item.lo), cpp(item.hi), false)}; while (!seen.insert(item).second);`, `}`);
      } else lines.push(`${T} ${v}(${len});`, `for (auto& item : ${v}) item = ${value(item, out, `${owner}Item`, false, it)};`);
      if (it.order !== "any") lines.push(isDown(it.order) ? `sort(${v}.rbegin(), ${v}.rend());  // biggest first` : `sort(${v}.begin(), ${v}.end());`);
    } else if (it.kind === "tuple") {
      it.of.forEach((p, i) => lines.push(`${cppType(p)} ${p.name} = ${value(p, out, `${owner}${cap(p.name)}`, usedAsSize(it.of, i), it)};`));
      lines.push(`${T} ${v} = {${it.of.map((p) => p.name).join(", ")}};`);
    } else if (it.kind === "tree" && it.parents) {
      lines.push(`${T} ${v}${it.rootOut ? "" : ` = {${cpp(it.rootParent)}}`};  // ${parentsNote(it)}`);
      lines.push(`for (int node = ${base + 1}; node < ${base ? `${N} + 1` : N}; node++) ${v}.push_back(${number(String(base), "node - 1", false, edgesOff(it, undefined, "parents"))});`);
    } else if ((it.kind === "tree" || it.kind === "graph") && S) {
      const call =
        it.kind === "tree"
          ? `${R(edgesOff(it, undefined, "shape"))}.tree(${N}, /*firstNode=*/${base})`
          : `${R(edgesOff(it, undefined, "shape"))}.graph(${N}, ${cpp(it.m)}, /*firstNode=*/${base}, /*connected=*/${it.connected}${graphFlags(it)})`;
      if (it.weighted) lines.push(`${T} ${v};`, `for (auto [node1, node2] : ${call}) ${v}.push_back({node1, node2, (int)${R(edgesOff(it, undefined, "weights"))}.value(${lo}, ${hi})});`);
      else if (it.edgeAs === "list") lines.push(`${T} ${v};`, `for (auto [node1, node2] : ${call}) ${v}.push_back({node1, node2});`);
      else lines.push(`${T} ${v} = ${call};`);
    } else if (it.kind === "tree" || it.kind === "graph") {
      const wt = it.weighted ? `, (int)rnd(${lo}, ${hi})` : "";
      lines.push(`${T} ${v};`, `{`);
      if (it.kind === "tree") {
        lines.push(`    vector<int> lab(${N});  // random labels, so node ${base} isn't always the root`);
        lines.push(`    iota(lab.begin(), lab.end(), ${base});`, `    shuffle(lab.begin(), lab.end(), rng);`);
        lines.push(`    for (int i = 1; i < (int)lab.size(); i++) ${v}.push_back({lab[rnd(0, i - 1)], lab[i]${wt}});`);
      } else {
        lines.push(`    vector<int> lab(${N});  // ${it.direction === "dag" ? "a random order; every edge goes forward in it, so there is no cycle" : "random labels"}`);
        lines.push(`    iota(lab.begin(), lab.end(), ${base});`, `    shuffle(lab.begin(), lab.end(), rng);`);
        const put = it.repeats ? "push_back" : "insert";
        lines.push(`    if (${tooManyEdges(N, cpp(it.m), it, false)}) throw invalid_argument("impossible: too many edges for the nodes");`);
        lines.push(`    ${it.repeats ? "vector" : "set"}<pair<int, int>> es;  // pairs of positions in lab, first ${it.loops ? "<=" : "<"} second`);
        if (it.connected) lines.push(`    for (int i = 1; i < (int)lab.size(); i++) es.${put}({(int)rnd(0, i - 1), i});  // a random tree first, so it is connected`);
        lines.push(`    while ((int)es.size() < ${cpp(it.m)}) {  // ${it.loops ? "edges from a node to itself allowed" : "no edge from a node to itself"}, ${it.repeats ? "repeats allowed" : "no edge twice"}`);
        lines.push(`        int i = rnd(0, (int)lab.size() - 1), j = rnd(0, (int)lab.size() - 1);`);
        lines.push(`        ${it.loops ? "" : "if (i != j) "}es.${put}({min(i, j), max(i, j)});`, `    }`);
        if (it.direction === "directed") {
          lines.push(`    for (auto [i, j] : es) {`, `        if (rnd(0, 1)) swap(i, j);  // some edges point back, so there can be cycles`);
          lines.push(`        ${v}.push_back({lab[i], lab[j]${wt}});`, `    }`);
        } else lines.push(`    for (auto [i, j] : es) ${v}.push_back({lab[i], lab[j]${wt}});`);
        lines.push(`    shuffle(${v}.begin(), ${v}.end(), rng);`);
      }
      lines.push(`}`);
    }
    return lines;
  };

  const out: string[] = [];
  for (const it of items) {
    const before: string[] = [];
    const lines = statements(it, it.name, before, it.name);
    for (const sp of it.spots) {
      const v = it.name, at = cpp(sp.at), lo = cpp(sp.lo), hi = cpp(sp.hi);
      const there = /^\d+$/.test(at) ? `(int)${v}.size() > ${at}` : `0 <= ${at} && ${at} < (int)${v}.size()`;
      lines.push(`if (${there}) ${v}[${at}] = ${lo === hi ? lo : number(lo, hi, false, edgesOff(it, undefined, "spot"))};  // a rule for one spot`);
    }
    out.push(...before, ...lines);
  }
  return { body: out.join("\n"), uses };
}

// static: seeded once, not on every test
export const CPP_SETUP = `static mt19937_64 rng(random_device{}());
auto rnd = [](long long lo, long long hi) { return uniform_int_distribution<long long>(lo, hi)(rng); };`;

// plain mode's helpers (shrink mode has them in Rand)
const CPP_HELPERS: Record<string, string> = {
  numbers: `auto numbersOf = [&](auto& out, long long count, long long lo, long long hi, long long sumAtMost, long long sumAtLeast) {  // their sum within the limits
    long long most = min(count * hi, sumAtMost), least = max(count * lo, sumAtLeast);
    if (least > most)
        throw invalid_argument("impossible: " + to_string(count) + " values from " + to_string(lo) + " to " + to_string(hi) + " can't add up to" +
                               (sumAtLeast != LLONG_MIN ? " at least " + to_string(sumAtLeast) : "") +
                               (sumAtLeast != LLONG_MIN && sumAtMost != LLONG_MAX ? " and" : "") + (sumAtMost != LLONG_MAX ? " at most " + to_string(sumAtMost) : ""));
    long long total = 0;
    for (long long at = 0; at < count; at++) {
        long long rest = count - 1 - at;  // leaves room for the ones still to come: each is at least lo and at most hi
        out.push_back(rnd(max(lo, least - total - rest * hi), min(hi, most - total - rest * lo)));
        total += out.back();
    }
    shuffle(out.begin(), out.end(), rng);  // (otherwise the first ones tend to be the biggest)
};`,
  strings: `auto stringsOf = [&](long long count, long long shortest, long long longest, const string& chars, long long totalLengthAtMost, long long totalLengthAtLeast) {
    vector<long long> lengths;
    numbersOf(lengths, count, shortest, longest, totalLengthAtMost, totalLengthAtLeast);
    vector<string> out;
    for (long long length : lengths) {
        string s(length, ' ');
        for (char& ch : s) ch = chars[rnd(0, (int)chars.size() - 1)];
        out.push_back(s);
    }
    return out;
};`,
  text: `auto textOf = [&](int length, const string& chars) {
    string s(length, ' ');
    for (char& ch : s) ch = chars[rnd(0, (int)chars.size() - 1)];
    return s;
};`,
  palindrome: `auto palindromeOf = [&](int length, const string& chars) {
    string s(length, ' ');
    for (int at = 0; at * 2 < length; at++) s[at] = s[length - 1 - at] = chars[rnd(0, (int)chars.size() - 1)];
    return s;
};`,
  brackets: `auto bracketsOf = [&](int length, const string& pairs) {  // balanced, like "(()[])"; an odd length is one shorter
    length -= length % 2;
    string s, closers;
    for (int at = 0; at < length; at++)
        if (!closers.empty() && ((int)closers.size() == length - at || rnd(0, 1))) s += closers.back(), closers.pop_back();
        else {
            int k = rnd(0, (int)pairs.size() / 2 - 1);
            s += pairs[2 * k], closers += pairs[2 * k + 1];
        }
    return s;
};`,
  unique: `auto uniqueOf = [&](long long count, auto make) {  // count different values from make()
    vector<decltype(make())> out;
    set<decltype(make())> seen;
    while ((long long)out.size() < count)
        if (auto x = make(); seen.insert(x).second) out.push_back(x);
    return out;
};`,
};

export function cppProgram(items: Ingredient[]): string {
  const names = inputs(items).map((i) => i.name);
  const use = names.length === 1 ? `auto ${names[0]} = genTest();` : `auto [${names.join(", ")}] = genTest();`;
  const ret = names.length === 1 ? `return ${names[0]};` : `return tuple{${names.join(", ")}};`;
  const { body, uses } = cppCode(items, "plain");
  const helpers = Object.keys(CPP_HELPERS).filter((h) => uses.has(h)).map((h) => CPP_HELPERS[h]);
  return [
    "// one random test. Use it like:",
    `//     ${use}`,
    `//     cout << ${example(names)} << "\\n";`,
    "// (works at the top of the file or inside a function)",
    "auto genTest = []() {",
    indent(CPP_SETUP),
    ...(helpers.length ? [indent(helpers.join("\n"))] : []),
    "",
    indent(body),
    names.length ? "    // add your own randomization logic here if needed, or skip invalid cases if needed" : "",
    names.length ? `    ${ret}` : "",
    "};",
  ].join("\n");
}
