// Data + layout helpers for the Tracer tab (components/RecursionTracer.tsx).
// The Python side is public/tracer-harness.py; it returns one Call per traced call, in call order. Here they are
// merged into states: one per distinct (function, arguments), with its answer and the states it used.

import dagre from "dagre";

export type Call = {
  id: number;
  p: number; // caller's id, -1 for a top-level call
  fn: string;
  a: string; // argument text
  r: string | null; // return text
  s: number; // step when it started
  e: number; // step when it finished (-1 if never)
  c: number; // LeetCode test case
  g: number; // times this function was defined before (redefined inside solve() per test case, etc.)
  err?: boolean; // raised an exception
};

export type TraceResult = {
  calls: Call[];
  total: number;
  stdout: string;
  error: string | null;
  lc: string | null;
  cases: { call: string; result: string | null }[];
  traced: string[];
  missing: string[];
  globals?: string[]; // traced functions defined once, at the top level (not inside solve() etc.)
  ms: number;
};

export type State = {
  key: string; // "dp(2, True)"
  fn: string;
  a: string;
  parts: string[]; // the arguments, split
  values: string[]; // distinct answers (more than one = a bug: the answer depends on something outside the arguments)
  calls: number;
  uses: string[]; // states it called, in first-call order
  usedBy: string[];
  firstStart: number;
  firstEnd: number;
  err: boolean;
};

export type Group = { id: string; label: string; states: Map<string, State>; order: string[] };

/** Split an argument text like "3, (1, 2), 'a,b'" at its top-level commas. */
export function splitArgs(a: string): string[] {
  if (!a.trim()) return [];
  const out: string[] = [];
  let depth = 0, quote = "", cur = "";
  for (let i = 0; i < a.length; i++) {
    const ch = a[i];
    if (quote) {
      if (ch === "\\") {
        cur += ch + (a[++i] ?? "");
        continue;
      }
      if (ch === quote) quote = "";
    } else if (ch === "'" || ch === '"') quote = ch;
    else if ("([{".includes(ch)) depth++;
    else if (")]}".includes(ch)) depth--;
    else if (ch === "," && depth === 0) {
      out.push(cur.trim());
      cur = "";
      continue;
    }
    cur += ch;
  }
  out.push(cur.trim());
  return out;
}

/** Numbers by value, False < True, everything else as text. */
export function compareArg(x: string, y: string): number {
  const nx = x === "False" ? 0 : x === "True" ? 1 : Number(x);
  const ny = y === "False" ? 0 : y === "True" ? 1 : Number(y);
  const okx = x !== "" && !Number.isNaN(nx), oky = y !== "" && !Number.isNaN(ny);
  if (okx && oky) return nx - ny;
  if (okx !== oky) return okx ? -1 : 1;
  return x < y ? -1 : x > y ? 1 : 0;
}

export function compareParts(p: string[], q: string[]) {
  for (let i = 0; i < Math.min(p.length, q.length); i++) {
    const c = compareArg(p[i], q[i]);
    if (c) return c;
  }
  return p.length - q.length;
}

/**
 * Calls -> groups of states. A group is one LeetCode test case, or one definition of the function (a dp defined
 * inside solve() is new for every test case), so states from different runs don't mix.
 */
export function buildGroups(calls: Call[], lc: boolean): Group[] {
  const groups = new Map<string, Group>();
  const keyOf = (c: Call) => `${c.fn}(${c.a})`;
  const gid = (c: Call) => `${c.c}:${c.g}`;
  for (const c of calls) {
    const id = gid(c);
    let g = groups.get(id);
    if (!g) {
      const label = lc ? `test case ${c.c + 1}` : `test ${groups.size + 1}`;
      groups.set(id, (g = { id, label, states: new Map(), order: [] }));
    }
    const key = keyOf(c);
    let st = g.states.get(key);
    if (!st) {
      st = { key, fn: c.fn, a: c.a, parts: splitArgs(c.a), values: [], calls: 0, uses: [], usedBy: [],
             firstStart: c.s, firstEnd: c.e, err: false };
      g.states.set(key, st);
      g.order.push(key);
    }
    st.calls++;
    if (c.err) st.err = true;
    else if (c.r != null && !st.values.includes(c.r)) st.values.push(c.r);
    if (c.p >= 0 && gid(calls[c.p]) === id) {
      const parent = g.states.get(keyOf(calls[c.p]))!;
      if (!parent.uses.includes(key)) parent.uses.push(key);
      if (!st.usedBy.includes(parent.key)) st.usedBy.push(parent.key);
    }
  }
  // a test case whose function was defined more than once gets "(part k)" labels to tell its groups apart
  const list = [...groups.values()];
  if (lc) {
    const perCase = new Map<string, Group[]>();
    for (const g of list) (perCase.get(g.label) ?? perCase.set(g.label, []).get(g.label)!).push(g);
    for (const gs of perCase.values()) if (gs.length > 1) gs.forEach((g, i) => (g.label += ` (part ${i + 1})`));
  }
  return list;
}

export const answerText = (s: State) => (s.err ? "raised" : s.values.length ? s.values.join(" | ") : "…");
export const isBad = (s: State) => s.err || s.values.length > 1;

export const NODE_H = 40;
const clip = (s: string, n: number) => (s.length <= n ? s : s.slice(0, n - 1) + "…");
export const stateLabel = (s: State) => clip(s.key, 48);
export const valueLabel = (s: State) => clip("= " + answerText(s), 48);
const nodeWidth = (s: State) => Math.min(Math.max(Math.max(stateLabel(s).length, valueLabel(s).length) * 7.2 + 20, 60), 380);

export type GraphLayout = {
  pos: Map<string, { x: number; y: number; w: number }>; // centre x, top y
  edges: [string, string][];
  width: number;
  height: number;
};

/** Each state once, arrows to the states it used, layered top-down (callers above what they call). */
export function layoutStates(g: Group): GraphLayout {
  const d = new dagre.graphlib.Graph();
  d.setGraph({ rankdir: "TB", nodesep: 18, ranksep: 46, marginx: 20, marginy: 20 });
  d.setDefaultEdgeLabel(() => ({}));
  const edges: [string, string][] = [];
  for (const k of g.order) {
    const s = g.states.get(k)!;
    d.setNode(k, { width: nodeWidth(s), height: NODE_H });
  }
  for (const k of g.order) for (const u of g.states.get(k)!.uses) if (u !== k) {
    d.setEdge(k, u);
    edges.push([k, u]);
  }
  dagre.layout(d);
  const pos = new Map<string, { x: number; y: number; w: number }>();
  let width = 0, height = 0;
  for (const k of g.order) {
    const n = d.node(k);
    pos.set(k, { x: n.x, y: n.y - NODE_H / 2, w: n.width });
    width = Math.max(width, n.x + n.width / 2 + 20);
    height = Math.max(height, n.y + NODE_H / 2 + 20);
  }
  return { pos, edges, width, height };
}

// The worker loads Pyodide (Python compiled to WebAssembly), then the harness from this site. It tries this site's own
// copy first (public/vendor, filled by `npm run fetch:offline`, so the debugger works offline), then the CDN.
export const PYODIDE_VERSION = "0.29.3";
export const PYODIDE_BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
export const PYODIDE_LOCAL = `/vendor/pyodide/${PYODIDE_VERSION}/`;
// LeetCode's SortedList / SortedDict / SortedSet: loaded only when the code mentions them (fetch-offline copies it too)
export const SORTED_WHEEL = "sortedcontainers-2.4.0-py2.py3-none-any.whl";

export const WORKER_SOURCE = `
let py = null, ready = null, sorted = null;
self.onmessage = async (e) => {
  const m = e.data;
  try {
    if (!ready) ready = (async () => {
      let base = m.base;
      try { importScripts(m.local + "pyodide.js"); base = m.local; } catch { importScripts(m.base + "pyodide.js"); }
      py = await loadPyodide({ indexURL: base });
      const src = await (await fetch(m.harnessUrl)).text();
      py.runPython(src);
    })();
    await ready;
    if (/sortedcontainers|\\bSorted(List|Dict|Set)\\b/.test(m.code)) {
      // from the same place as Pyodide (this site's copy, else the CDN); if this site's copy is missing, the CDN's
      sorted = sorted || (async () => {
        try { await py.loadPackage("sortedcontainers"); py.runPython("import sortedcontainers"); }
        catch { await py.loadPackage(m.base + "${SORTED_WHEEL}"); }
      })().catch((err) => { sorted = null; throw err; });
      await sorted;
    }
    self.postMessage({ id: m.id, type: "started" });
    const run = py.globals.get("_run");
    const json = run(m.code, m.stdin, m.fns, m.maxCalls);
    run.destroy();
    self.postMessage({ id: m.id, type: "result", json });
  } catch (err) {
    ready = ready && py ? ready : null;
    self.postMessage({ id: m.id, type: "fatal", message: String((err && err.message) || err) });
  }
};
`;
