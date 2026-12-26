// Parsing, classifying and laying out the graphs typed into the Visualizer tab (/templates/visualizer).
// Pure functions only: components/GraphVisualizer.tsx draws the result.

import dagre from "dagre";

export type Edge = { u: string; v: string; w?: string };

export type ParsedEdges = {
  nodes: string[]; // every node label, in display order
  edges: Edge[];
  weighted: boolean;
  error?: string;
};

// "1 0" / "1 0 3" lines, LeetCode style [[1,0],[2,3]], or a printed Python list [(1, 0), (2, 3)].
// A line with one token is a node with no edges.
export function parseEdges(text: string): ParsedEdges {
  const rows: { tokens: string[]; line: number }[] = [];
  if (/[[(]/.test(text)) {
    // [[1,0,3],[2,3,1]] or [(1, 0, 3), ...]: every innermost [...] / (...) is one row (a lone [ ] around everything is ignored)
    const inner = [...text.matchAll(ROW)];
    inner.forEach((m, i) => {
      const tokens = m[1].split(",").map((t) => t.trim().replace(/^["']|["']$/g, "")).filter(Boolean);
      if (tokens.length) rows.push({ tokens, line: i + 1 });
    });
  } else {
    text.split("\n").forEach((raw, i) => {
      const tokens = raw.trim().split(/[\s,]+/).filter(Boolean);
      if (tokens.length) rows.push({ tokens, line: i + 1 });
    });
  }

  const edges: Edge[] = [];
  const seen = new Set<string>();
  const order: string[] = [];
  const add = (x: string) => {
    if (!seen.has(x)) {
      seen.add(x);
      order.push(x);
    }
  };
  let twos = 0;
  let threes = 0;
  for (const { tokens, line } of rows) {
    if (tokens.length === 1) add(tokens[0]);
    else if (tokens.length === 2 || tokens.length === 3) {
      add(tokens[0]);
      add(tokens[1]);
      edges.push({ u: tokens[0], v: tokens[1], w: tokens[2] });
      if (tokens.length === 2) twos++;
      else threes++;
    } else {
      return { nodes: [], edges: [], weighted: false, error: `row ${line} has ${tokens.length} numbers: use "a b" or "a b w"` };
    }
  }
  if (twos && threes) {
    return { nodes: [], edges: [], weighted: false, error: "some rows have a weight and some don't: give every edge 2 numbers, or every edge 3" };
  }
  return { nodes: sortLabels(order), edges, weighted: threes > 0 };
}

// one innermost bracketed row: [1,0] or (1, 0)
const ROW = /[[(]([^[\]()]*)[\])]/g;

const isNum = (s: string) => /^-?\d+(\.\d+)?$/.test(s);

// numeric labels in numeric order; anything else keeps the order it first appeared in
export function sortLabels(labels: string[]): string[] {
  return labels.every(isNum) ? [...labels].sort((a, b) => Number(a) - Number(b)) : labels;
}

// The -1 / +1 buttons rewrite the typed text: the node numbers in every edge move by d, the weights don't, and
// everything else (spacing, commas, brackets, non-number labels) stays as typed.
const shiftNum = (tok: string, d: number) => tok.replace(/^(["']?)(-?\d+)(["']?)$/, (_, a, n, b) => a + (Number(n) + d) + b);

// shift the first `count` tokens of a row, keeping its separators
function shiftRow(row: string, d: number, sep: RegExp, count: (tokens: number) => number): string {
  const parts = row.split(sep); // tokens at even indexes, separators (captured) at odd ones
  const tokenIdx = parts.map((p, i) => (i % 2 === 0 && p.trim() ? i : -1)).filter((i) => i >= 0);
  const k = count(tokenIdx.length);
  for (const i of tokenIdx.slice(0, k)) {
    const lead = parts[i].match(/^\s*/)![0];
    const trail = parts[i].match(/\s*$/)![0];
    parts[i] = lead + shiftNum(parts[i].trim(), d) + trail;
  }
  return parts.join("");
}

// edges: "a b" / "a b w" rows (a lone node too), or [[a,b,w],...] / [(a, b, w), ...]; rows with other lengths are left alone
export function shiftEdgesText(text: string, d: number): string {
  const nodesIn = (n: number) => (n <= 3 ? Math.min(n, 2) : 0);
  if (/[[(]/.test(text)) return text.replace(ROW, (all: string, inner: string) => all[0] + shiftRow(inner, d, /(,)/, nodesIn) + all[all.length - 1]);
  return text.split("\n").map((line) => shiftRow(line, d, /([\s,]+)/, nodesIn)).join("\n");
}

// values: only the "node value" form names nodes, so only it changes (a plain list is by position)
export function shiftValuesText(text: string, d: number): string {
  const lines = text.split("\n").map((l) => l.trim()).filter(Boolean);
  const pairLines = !text.includes("[") && lines.length > 1 && lines.every((l) => l.split(/[\s,]+/).length === 2);
  return pairLines ? text.split("\n").map((line) => shiftRow(line, d, /([\s,]+)/, (n) => (n === 2 ? 1 : 0))).join("\n") : text;
}

export type ParsedValues = { values: Map<string, string>; note?: string; error?: string };

// Optional node values. Two forms:
//   "node value" on every line (2+ lines)  -> that node gets that value
//   a plain list "5 3 8" or [5,3,8]        -> value i goes to node i; 0-indexed if some node is 0, else 1-indexed
export function parseValues(text: string, nodes: string[]): ParsedValues {
  const values = new Map<string, string>();
  if (!text.trim()) return { values };
  const lines = text.split("\n").map((l) => l.trim()).filter(Boolean);
  const pairLines = !text.includes("[") && lines.length > 1 && lines.every((l) => l.split(/[\s,]+/).length === 2);
  if (pairLines) {
    for (const l of lines) {
      const [node, val] = l.split(/[\s,]+/);
      values.set(node, val);
    }
    return { values, note: `${values.size} values given as "node value"` };
  }
  const tokens = text.replace(/[[\]]/g, " ").split(/[\s,]+/).map((t) => t.replace(/^["']|["']$/g, "")).filter(Boolean);
  const base = nodes.includes("0") || !nodes.length ? 0 : 1;
  tokens.forEach((t, i) => values.set(String(i + base), t));
  return { values, note: `list of ${tokens.length}: value i goes to node i, counting from ${base}` };
}

export type Kind = "tree" | "forest" | "dag" | "graph";

export type Analysis = {
  kind: Kind;
  directed: boolean;
  rootable: boolean; // trees, forests and DAGs can be rooted by clicking; graphs with a cycle can't
  why?: string; // why a graph can't be rooted
  components: string[][]; // undirected only: the connected components, each in node order
};

export function analyze(nodes: string[], edges: Edge[], directed: boolean): Analysis {
  if (directed) {
    const indeg = new Map(nodes.map((x) => [x, 0]));
    const out = adjacency(nodes, edges, true);
    for (const e of edges) indeg.set(e.v, (indeg.get(e.v) ?? 0) + 1);
    const queue = nodes.filter((x) => indeg.get(x) === 0);
    let done = 0;
    for (let i = 0; i < queue.length; i++) {
      done++;
      for (const { to } of out.get(queue[i])!) {
        indeg.set(to, indeg.get(to)! - 1);
        if (indeg.get(to) === 0) queue.push(to);
      }
    }
    if (done < nodes.length) return { kind: "graph", directed, rootable: false, why: "it has a directed cycle", components: [] };
    return { kind: "dag", directed, rootable: true, components: [] };
  }
  const components = undirectedComponents(nodes, edges);
  const compOf = new Map<string, number>();
  components.forEach((c, i) => c.forEach((x) => compOf.set(x, i)));
  const edgeCount = components.map(() => 0);
  for (const e of edges) edgeCount[compOf.get(e.u)!]++;
  const cyclic = components.some((c, i) => edgeCount[i] >= c.length);
  if (cyclic) return { kind: "graph", directed, rootable: false, why: "it has a cycle", components };
  return { kind: components.length === 1 ? "tree" : "forest", directed, rootable: true, components };
}

type Adj = Map<string, { to: string; edge: number }[]>;

function adjacency(nodes: string[], edges: Edge[], directed: boolean): Adj {
  const adj: Adj = new Map(nodes.map((x) => [x, []]));
  const rank = new Map(nodes.map((x, i) => [x, i]));
  edges.forEach((e, i) => {
    adj.get(e.u)!.push({ to: e.v, edge: i });
    if (!directed && e.u !== e.v) adj.get(e.v)!.push({ to: e.u, edge: i });
  });
  for (const list of adj.values()) list.sort((a, b) => rank.get(a.to)! - rank.get(b.to)!);
  return adj;
}

function undirectedComponents(nodes: string[], edges: Edge[]): string[][] {
  const adj = adjacency(nodes, edges, false);
  const seen = new Set<string>();
  const comps: string[][] = [];
  const rank = new Map(nodes.map((x, j) => [x, j]));
  for (const s of nodes) {
    if (seen.has(s)) continue;
    seen.add(s);
    const comp = [s];
    for (let i = 0; i < comp.length; i++) {
      for (const { to } of adj.get(comp[i])!) {
        if (!seen.has(to)) {
          seen.add(to);
          comp.push(to);
        }
      }
    }
    comps.push(comp.sort((a, b) => rank.get(a)! - rank.get(b)!));
  }
  return comps;
}

export type Point = { x: number; y: number };

export type NodeInfo = {
  depth?: number;
  parent?: string;
  subtree?: number; // nodes in its subtree (rooted trees), or nodes it can reach (rooted DAGs), itself included
  faded?: boolean; // not reachable from the chosen DAG root
  isRoot?: boolean;
};

export type Layout = {
  pos: Map<string, Point>;
  info: Map<string, NodeInfo>;
  height?: number; // rooted trees / DAGs: the most edges on a root-to-node path
  roots: string[];
  hidden: number; // DAG rooted somewhere: how many nodes it can't reach (drawn faded to the side)
};

const GAP_X = 64;
const GAP_Y = 84;

// Undirected forest. roots[i] roots component i (null: its first node, so the smallest label).
export function layoutForest(nodes: string[], edges: Edge[], components: string[][], chosen: Map<number, string>): Layout {
  const adj = adjacency(nodes, edges, false);
  const pos = new Map<string, Point>();
  const info = new Map<string, NodeInfo>();
  const roots: string[] = [];
  let nextLeaf = 0;
  let height = 0;
  components.forEach((comp, ci) => {
    const root = chosen.get(ci) ?? comp[0];
    roots.push(root);
    // iterative DFS: parents and children in label order
    const children = new Map<string, string[]>();
    const orderList: string[] = [];
    const stack: [string, string | undefined, number][] = [[root, undefined, 0]];
    while (stack.length) {
      const [x, p, d] = stack.pop()!;
      orderList.push(x);
      info.set(x, { depth: d, parent: p, isRoot: x === root });
      height = Math.max(height, d);
      const kids = adj.get(x)!.map((a) => a.to).filter((t) => t !== p);
      children.set(x, kids);
      for (let i = kids.length - 1; i >= 0; i--) stack.push([kids[i], x, d + 1]);
    }
    // subtree sizes, children before parents (reverse DFS order)
    for (let i = orderList.length - 1; i >= 0; i--) {
      const x = orderList[i];
      const kids = children.get(x)!;
      const size = 1 + kids.reduce((s, k) => s + info.get(k)!.subtree!, 0);
      info.get(x)!.subtree = size;
    }
    // leaves take the next free column, a parent sits over the middle of its children; post-order with a
    // stack, not recursion, so a 10^4-long path doesn't overflow
    const placeIter = (start: string) => {
      const st: [string, boolean][] = [[start, false]];
      while (st.length) {
        const [x, expanded] = st.pop()!;
        const kids = children.get(x)!;
        if (!kids.length || expanded) {
          if (!kids.length) pos.set(x, { x: nextLeaf++ * GAP_X, y: info.get(x)!.depth! * GAP_Y });
          else {
            const xs = kids.map((k) => pos.get(k)!.x);
            pos.set(x, { x: (Math.min(...xs) + Math.max(...xs)) / 2, y: info.get(x)!.depth! * GAP_Y });
          }
          continue;
        }
        st.push([x, true]);
        for (let i = kids.length - 1; i >= 0; i--) st.push([kids[i], false]);
      }
    };
    placeIter(root);
    nextLeaf += 1; // a gap column between trees
  });
  return { pos, info, height, roots, hidden: 0 };
}

function dagreLayout(nodes: string[], edges: Edge[]): Map<string, Point> {
  const g = new dagre.graphlib.Graph({ multigraph: true });
  g.setGraph({ rankdir: "TB", nodesep: 28, ranksep: 64, marginx: 0, marginy: 0 });
  g.setDefaultEdgeLabel(() => ({}));
  for (const x of nodes) g.setNode(x, { width: 40, height: 40 });
  edges.forEach((e, i) => g.setEdge(e.u, e.v, {}, String(i)));
  dagre.layout(g);
  return new Map(nodes.map((x) => [x, { x: g.node(x).x, y: g.node(x).y }]));
}

// DAG. With a root: only what it reaches is laid out in layers under it; the rest is drawn faded to the right.
export function layoutDag(nodes: string[], edges: Edge[], root: string | null): Layout {
  const info = new Map<string, NodeInfo>();
  if (root == null) {
    const indeg = new Map(nodes.map((x) => [x, 0]));
    for (const e of edges) indeg.set(e.v, indeg.get(e.v)! + 1);
    return { pos: dagreLayout(nodes, edges), info, roots: nodes.filter((x) => indeg.get(x) === 0), hidden: 0 };
  }
  const out = adjacency(nodes, edges, true);
  // longest-path depth from the root, in topological order of the reachable part
  const reach = new Set([root]);
  const stack = [root];
  while (stack.length) {
    for (const { to } of out.get(stack.pop()!)!) {
      if (!reach.has(to)) {
        reach.add(to);
        stack.push(to);
      }
    }
  }
  const inside = nodes.filter((x) => reach.has(x));
  const outside = nodes.filter((x) => !reach.has(x));
  const inEdges = edges.filter((e) => reach.has(e.u) && reach.has(e.v));
  const pos = dagreLayout(inside, inEdges);
  const indeg = new Map(inside.map((x) => [x, 0]));
  for (const e of inEdges) indeg.set(e.v, indeg.get(e.v)! + 1);
  const depth = new Map([[root, 0]]);
  const topo = [root];
  for (let i = 0; i < topo.length; i++) {
    for (const { to } of out.get(topo[i])!) {
      depth.set(to, Math.max(depth.get(to) ?? 0, depth.get(topo[i])! + 1));
      indeg.set(to, indeg.get(to)! - 1);
      if (indeg.get(to) === 0) topo.push(to);
    }
  }
  let height = 0;
  for (const x of inside) {
    height = Math.max(height, depth.get(x)!);
    // (reach counts are a search per node: skipped on big graphs)
    info.set(x, { depth: depth.get(x), isRoot: x === root, subtree: inside.length <= 1500 ? reachCount(x, out) : undefined });
  }
  if (outside.length) {
    const rest = dagreLayout(outside, edges.filter((e) => !reach.has(e.u) && !reach.has(e.v)));
    const maxX = Math.max(...inside.map((x) => pos.get(x)!.x));
    const minX = Math.min(...outside.map((x) => rest.get(x)!.x));
    for (const x of outside) {
      pos.set(x, { x: rest.get(x)!.x - minX + maxX + 2 * GAP_X, y: rest.get(x)!.y });
      info.set(x, { faded: true });
    }
  }
  return { pos, info, height, roots: [root], hidden: outside.length };
}

function reachCount(s: string, out: Adj): number {
  const seen = new Set([s]);
  const st = [s];
  while (st.length) {
    for (const { to } of out.get(st.pop()!)!) {
      if (!seen.has(to)) {
        seen.add(to);
        st.push(to);
      }
    }
  }
  return seen.size;
}

// General graph: each connected piece gets its own fixed-seed spring layout (same input, same picture), then the
// pieces are packed in rows, biggest first, so a lone node can't fly off and shrink everything else.
export function layoutForce(nodes: string[], edges: Edge[]): Layout {
  const comps = undirectedComponents(nodes, edges).sort((a, b) => b.length - a.length);
  const compOf = new Map<string, number>();
  comps.forEach((c, i) => c.forEach((x) => compOf.set(x, i)));
  const compEdges: Edge[][] = comps.map(() => []);
  for (const e of edges) compEdges[compOf.get(e.u)!].push(e);
  const boxes = comps.map((c, i) => {
    const p = springPiece(c, compEdges[i]);
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const q of p.values()) {
      x0 = Math.min(x0, q.x);
      y0 = Math.min(y0, q.y);
      x1 = Math.max(x1, q.x);
      y1 = Math.max(y1, q.y);
    }
    return { p, x0, y0, w: x1 - x0, h: y1 - y0 };
  });
  const PAD = 90;
  const area = boxes.reduce((s, b) => s + (b.w + PAD) * (b.h + PAD), 0);
  const rowWidth = Math.max(boxes[0]?.w ?? 0, Math.sqrt(area) * 1.4);
  const pos = new Map<string, Point>();
  let cx = 0, cy = 0, rowH = 0;
  for (const b of boxes) {
    if (cx > 0 && cx + b.w > rowWidth) {
      cx = 0;
      cy += rowH + PAD;
      rowH = 0;
    }
    for (const [id, q] of b.p) pos.set(id, { x: q.x - b.x0 + cx, y: q.y - b.y0 + cy });
    cx += b.w + PAD;
    rowH = Math.max(rowH, b.h);
  }
  return { pos, info: new Map(), roots: [], hidden: 0 };
}

function springPiece(nodes: string[], edges: Edge[]): Map<string, Point> {
  const n = nodes.length;
  const idx = new Map(nodes.map((x, i) => [x, i]));
  const R = Math.max(40, n * 14);
  const xs = nodes.map((_, i) => R * Math.cos((2 * Math.PI * i) / Math.max(n, 1)));
  const ys = nodes.map((_, i) => R * Math.sin((2 * Math.PI * i) / Math.max(n, 1)));
  const k = 90; // ideal edge length
  const pairs = edges.filter((e) => e.u !== e.v).map((e) => [idx.get(e.u)!, idx.get(e.v)!]);
  const iters = n > 400 ? 120 : 300;
  for (let it = 0; it < iters; it++) {
    const t = k * 1.5 * (1 - it / iters) + 1; // cooling: the most a node moves this step
    const dx = new Float64Array(n);
    const dy = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        let ex = xs[i] - xs[j];
        let ey = ys[i] - ys[j];
        let d2 = ex * ex + ey * ey;
        if (d2 < 0.01) {
          ex = 0.1 * (i - j);
          ey = 0.1;
          d2 = ex * ex + ey * ey;
        }
        const f = (k * k) / d2; // repulsion k^2/d, as a multiple of the unit vector * d
        dx[i] += ex * f;
        dy[i] += ey * f;
        dx[j] -= ex * f;
        dy[j] -= ey * f;
      }
    }
    for (const [a, b] of pairs) {
      const ex = xs[a] - xs[b];
      const ey = ys[a] - ys[b];
      const d = Math.sqrt(ex * ex + ey * ey) || 0.01;
      const f = d / k; // attraction d^2/k
      dx[a] -= ex * f;
      dy[a] -= ey * f;
      dx[b] += ex * f;
      dy[b] += ey * f;
    }
    for (let i = 0; i < n; i++) {
      // a weak pull to the centre
      dx[i] -= xs[i] * 0.01;
      dy[i] -= ys[i] * 0.01;
      const d = Math.sqrt(dx[i] * dx[i] + dy[i] * dy[i]) || 1;
      const step = Math.min(d, t);
      xs[i] += (dx[i] / d) * step;
      ys[i] += (dy[i] / d) * step;
    }
  }
  return new Map(nodes.map((x, i) => [x, { x: xs[i], y: ys[i] }]));
}
