"use client";

// The Visualizer tab (/templates/visualizer): type edges, see the tree / forest / DAG / graph, click a node to root it.
// Parsing and layout live in lib/graph-visualizer.ts; this file draws them and handles clicks, drags, pan and zoom.

import { useEffect, useMemo, useRef, useState } from "react";
import {
  analyze,
  layoutDag,
  layoutForce,
  layoutForest,
  parseEdges,
  parseValues,
  shiftEdgesText,
  sortLabels,
  type Layout,
  type Point,
} from "@/lib/graph-visualizer";

const SAMPLE_EDGES = "0 1\n0 2\n1 3\n1 4\n2 5\n4 6\n4 7";
const STORAGE_KEY = "graph-visualizer-v1";
const MAX_NODES = 5000;
const MAX_FORCE_NODES = 1500; // the spring layout is quadratic per step

type View = { x: number; y: number; w: number; h: number };
type Drag =
  | { kind: "node"; id: string; sx: number; sy: number; ox: number; oy: number; moved: boolean }
  | { kind: "pan"; sx: number; sy: number; view: View; moved: boolean }
  | { kind: "draw" };

const PEN_COLORS = ["#dc2626", "#2563eb", "#16a34a", "#ea580c", "#9333ea", "#171717"];
const radius = (label: string) => Math.max(15, 6 + 4 * label.length);

export function GraphVisualizer() {
  const [edgesText, setEdgesText] = useState(SAMPLE_EDGES);
  const [valuesText, setValuesText] = useState("");
  const [directed, setDirected] = useState(false);
  // net -1 / +1 clicks since the edges were last typed by hand (shown as (-1), (+2), ...)
  const [shift, setShift] = useState(0);
  const [loaded, setLoaded] = useState(false);
  // which one sits inside the circle when nodes have values (the other goes on the small corner tag)
  const [inside, setInside] = useState<"label" | "value">("label");
  // whiteboard: pen strokes in graph coordinates, so they pan and zoom with the graph
  const [drawing, setDrawing] = useState(false);
  const [strokes, setStrokes] = useState<{ color: string; pts: Point[] }[]>([]);
  const [pen, setPen] = useState(PEN_COLORS[0]);
  // write "label=" / "val=" before each number, so it's clear which is which
  const [prefix, setPrefix] = useState({ label: false, val: false });
  // ctrl/cmd+Z takes back the last stroke (not while typing in a box)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!(e.ctrlKey || e.metaKey) || e.shiftKey || e.key.toLowerCase() !== "z") return;
      const t = e.target as HTMLElement;
      if (t.closest("input, textarea, [contenteditable]")) return;
      setStrokes((s) => {
        if (s.length) e.preventDefault();
        return s.slice(0, -1);
      });
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // last session's input (read after mount so the server render matches)
  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "null");
      if (saved) {
        setEdgesText(saved.edgesText ?? SAMPLE_EDGES);
        setValuesText(saved.valuesText ?? "");
        setDirected(!!saved.directed);
        setShift(Number(saved.shift) || 0);
        if (saved.inside === "value") setInside("value");
      }
    } catch {}
    setLoaded(true);
  }, []);
  useEffect(() => {
    if (loaded) localStorage.setItem(STORAGE_KEY, JSON.stringify({ edgesText, valuesText, directed, shift, inside }));
  }, [loaded, edgesText, valuesText, directed, shift, inside]);

  const parsed = useMemo(() => parseEdges(edgesText), [edgesText]);
  const values = useMemo(() => parseValues(valuesText, parsed.nodes), [valuesText, parsed.nodes]);
  const shiftBy = (d: number) => {
    setEdgesText((t) => shiftEdgesText(t, d));
    setShift((s) => s + d);
  };
  // nodes that only appear in the values list are real nodes with no edges
  const nodes = useMemo(() => {
    const extra = [...values.values.keys()].filter((x) => !parsed.nodes.includes(x));
    return extra.length ? sortLabels([...parsed.nodes, ...extra]) : parsed.nodes;
  }, [parsed.nodes, values.values]);
  const edges = parsed.edges;
  const analysis = useMemo(() => analyze(nodes, edges, directed), [nodes, edges, directed]);

  // the chosen roots belong to one input: typing new edges or flipping "directed" forgets them
  const graphKey = `${directed}|${edgesText}|${nodes.length}`;
  const [rootState, setRootState] = useState<{ key: string; forest: Map<number, string>; dag: string | null }>({
    key: "",
    forest: new Map(),
    dag: null,
  });
  // (memoized: a fresh empty Map every render would re-run the layout and reset the view forever)
  const roots = useMemo(
    () => (rootState.key === graphKey ? rootState : { key: graphKey, forest: new Map<number, string>(), dag: null }),
    [rootState, graphKey]
  );

  const hasValues = values.values.size > 0;
  // text in the circle and on the corner tag (a node with no value keeps its label inside)
  const shown = (id: string) => {
    const val = values.values.get(id);
    // the "label=" / "val=" words are drawn small; only the number sizes the circle
    const L = { text: id, pre: prefix.label ? "label=" : "" };
    const V = val == null ? undefined : { text: String(val), pre: prefix.val ? "val=" : "" };
    return inside === "value" && V ? { main: V, tag: L } : { main: L, tag: V };
  };
  const nodeR = (id: string) => radius(shown(id).main.text);

  const tooBig = nodes.length > MAX_NODES || (analysis.kind === "graph" && nodes.length > MAX_FORCE_NODES);
  const layout: Layout | null = useMemo(() => {
    if (parsed.error || tooBig || !nodes.length) return null;
    if (analysis.kind === "tree" || analysis.kind === "forest") return layoutForest(nodes, edges, analysis.components, roots.forest);
    if (analysis.kind === "dag") return layoutDag(nodes, edges, roots.dag);
    return layoutForce(nodes, edges);
  }, [parsed.error, tooBig, nodes, edges, analysis, roots.forest, roots.dag]);

  // nodes dragged by hand, until the layout changes
  const [moved, setMoved] = useState<Map<string, Point>>(new Map());
  const pos = (x: string) => moved.get(x) ?? layout!.pos.get(x)!;

  const bounds = useMemo(() => {
    if (!layout || !layout.pos.size) return { x: -100, y: -100, w: 200, h: 200 };
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const [id, p] of layout.pos) {
      const r = radius(id) + 30;
      x0 = Math.min(x0, p.x - r);
      y0 = Math.min(y0, p.y - r);
      x1 = Math.max(x1, p.x + r);
      y1 = Math.max(y1, p.y + r);
    }
    return { x: x0, y: y0, w: Math.max(x1 - x0, 200), h: Math.max(y1 - y0, 160) };
  }, [layout]);
  const [view, setView] = useState<View>(bounds);
  useEffect(() => {
    setView(bounds);
    setMoved(new Map());
  }, [bounds]);

  const svgRef = useRef<SVGSVGElement>(null);
  const drag = useRef<Drag | null>(null);
  const viewRef = useRef(view);
  useEffect(() => {
    viewRef.current = view; // the wheel listener reads the latest view
  });

  // svg units per screen pixel (the svg keeps its aspect ratio, so the larger ratio wins)
  const unitsPerPx = () => {
    const r = svgRef.current!.getBoundingClientRect();
    const v = viewRef.current;
    return Math.max(v.w / r.width, v.h / r.height);
  };

  // wheel zoom around the cursor (a non-passive listener, so the page doesn't scroll)
  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      const r = svg.getBoundingClientRect();
      const v = viewRef.current;
      const s = Math.max(v.w / r.width, v.h / r.height);
      // the visible area is centred in the box, so measure the cursor from the centre
      const cx = v.x + v.w / 2 + (e.clientX - r.left - r.width / 2) * s;
      const cy = v.y + v.h / 2 + (e.clientY - r.top - r.height / 2) * s;
      const f = Math.exp(e.deltaY * 0.0015);
      setView({ x: cx - (cx - v.x) * f, y: cy - (cy - v.y) * f, w: v.w * f, h: v.h * f });
    };
    svg.addEventListener("wheel", onWheel, { passive: false });
    return () => svg.removeEventListener("wheel", onWheel);
  }, [layout]);

  // screen point -> graph coordinates
  const toGraph = (e: React.PointerEvent): Point => {
    const m = svgRef.current!.getScreenCTM()!.inverse();
    const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(m);
    return { x: q.x, y: q.y };
  };

  const onNodeDown = (e: React.PointerEvent, id: string) => {
    if (drawing) return; // the svg's own handler starts the stroke
    e.stopPropagation();
    svgRef.current!.setPointerCapture(e.pointerId);
    const p = pos(id);
    drag.current = { kind: "node", id, sx: e.clientX, sy: e.clientY, ox: p.x, oy: p.y, moved: false };
  };
  const onBgDown = (e: React.PointerEvent) => {
    svgRef.current!.setPointerCapture(e.pointerId);
    if (drawing) {
      drag.current = { kind: "draw" };
      setStrokes((s) => [...s, { color: pen, pts: [toGraph(e)] }]);
      return;
    }
    drag.current = { kind: "pan", sx: e.clientX, sy: e.clientY, view, moved: false };
  };
  const onMove = (e: React.PointerEvent) => {
    const d = drag.current;
    if (!d) return;
    if (d.kind === "draw") {
      const q = toGraph(e);
      setStrokes((s) => {
        const last = s[s.length - 1];
        return [...s.slice(0, -1), { ...last, pts: [...last.pts, q] }];
      });
      return;
    }
    const dx = e.clientX - d.sx;
    const dy = e.clientY - d.sy;
    if (Math.abs(dx) + Math.abs(dy) > 4) d.moved = true;
    if (!d.moved) return;
    const s = unitsPerPx();
    if (d.kind === "node") setMoved((m) => new Map(m).set(d.id, { x: d.ox + dx * s, y: d.oy + dy * s }));
    else setView({ ...d.view, x: d.view.x - dx * s, y: d.view.y - dy * s });
  };
  const onUp = () => {
    const d = drag.current;
    drag.current = null;
    if (d?.kind === "node" && !d.moved) rootAt(d.id);
  };

  const rootAt = (id: string) => {
    if (!analysis.rootable) return;
    if (analysis.kind === "dag") {
      // clicking the current root again goes back to the whole DAG
      setRootState({ ...roots, dag: roots.dag === id ? null : id });
    } else {
      const ci = analysis.components.findIndex((c) => c.includes(id));
      setRootState({ ...roots, forest: new Map(roots.forest).set(ci, id) });
    }
  };

  // edges between the same two nodes bend apart; i is the edge's slot among them
  const edgeSlots = useMemo(() => {
    const groups = new Map<string, number[]>();
    edges.forEach((e, i) => {
      if (e.u === e.v) return;
      const k = e.u < e.v ? `${e.u}\u0000${e.v}` : `${e.v}\u0000${e.u}`;
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k)!.push(i);
    });
    const slot = new Map<number, number>();
    for (const list of groups.values()) list.forEach((ei, j) => slot.set(ei, j - (list.length - 1) / 2));
    return slot;
  }, [edges]);

  const rootedTree = analysis.kind === "tree" || analysis.kind === "forest";
  const showArrows = directed;

  return (
    <div className="flex flex-col gap-4 lg:flex-row">
      <div className="flex w-full flex-col gap-3 lg:w-80 lg:shrink-0">
        <label className="text-sm font-semibold text-foreground">
          Edges
          {/* the formats stay visible: a placeholder disappears as soon as the box has text (and it is saved) */}
          <Formats
            items={[
              { title: "one per line", example: "1 2\n3 4" },
              { title: "weighted", example: "1 2 10\n2 3 5" },
              { title: "a list", example: "[[1,2],[2,3]]\n[(1,2),(2,3)]\n[[1,2,10],…] | weighted\n[(1,2,10),…] | weighted" },
            ]}
          />
          <textarea
            value={edgesText}
            onChange={(e) => {
              setEdgesText(e.target.value);
              setShift(0); // typed by hand: this is the new starting point
            }}
            spellCheck={false}
            rows={12}
            className="mt-1 w-full rounded-md border border-border bg-card p-2 font-mono text-sm text-foreground"
            placeholder={"1 0\n2 3\n5 6"}
          />
        </label>
        <div className="flex flex-wrap items-center gap-2 text-sm text-foreground">
          <span className="font-semibold">Node labels:</span>
          <button
            onClick={() => shiftBy(-1)}
            className="rounded border border-border px-2 py-0.5 font-mono text-xs hover:bg-muted"
            title="Subtract 1 from every node in the edges (1-indexed → 0-indexed)"
          >
            −1
          </button>
          <button
            onClick={() => shiftBy(1)}
            className="rounded border border-border px-2 py-0.5 font-mono text-xs hover:bg-muted"
            title="Add 1 to every node in the edges (0-indexed → 1-indexed)"
          >
            +1
          </button>
          {shift !== 0 && (
            <>
              <span className="font-mono text-sm font-semibold text-red-600" title="net change since you last typed the edges">
                ({shift > 0 ? "+" : "-"}
                {Math.abs(shift)})
              </span>
              <button onClick={() => shiftBy(-shift)} className="text-xs text-muted-foreground underline hover:text-foreground">
                undo
              </button>
            </>
          )}
        </div>
        <label className="flex items-center gap-2 text-sm text-foreground">
          <input type="checkbox" checked={directed} onChange={(e) => setDirected(e.target.checked)} className="h-4 w-4" />
          Directed <span className="text-muted-foreground">(a b w means a → b with weight w)</span>
        </label>
        <label className="text-sm font-semibold text-foreground">
          Node values
          <span className="ml-1 font-normal text-muted-foreground">(optional)</span>
          <Formats
            items={[
              { title: "in node order", example: "5 3 8", note: "1st node gets 5" },
              { title: "a list", example: "[5,3,8]", note: "same, in node order" },
            ]}
          />
          <textarea
            value={valuesText}
            onChange={(e) => setValuesText(e.target.value)}
            spellCheck={false}
            rows={5}
            className="mt-1 w-full rounded-md border border-border bg-card p-2 font-mono text-sm text-foreground"
            placeholder={"5 3 8 1"}
          />
        </label>
        {values.note && <p className="text-xs text-muted-foreground">{values.note}</p>}
        <p className="text-xs text-muted-foreground">
          A row with one number is a node with no edges. Drag nodes to move them, drag the background to pan, scroll to
          zoom.
        </p>
      </div>

      <div className="flex min-w-0 flex-1 flex-col gap-2">
        <div className="flex flex-wrap items-center gap-2 text-sm">
          {parsed.error ? (
            <span className="text-red-600">{parsed.error}</span>
          ) : tooBig ? (
            <span className="text-red-600">
              {nodes.length} nodes is too many to draw here (limit {analysis.kind === "graph" ? MAX_FORCE_NODES : MAX_NODES}
              {analysis.kind === "graph" ? " for graphs with a cycle" : ""})
            </span>
          ) : (
            <Summary
              kind={analysis.kind}
              directed={directed}
              why={analysis.why}
              n={nodes.length}
              m={edges.length}
              trees={analysis.components.length}
              layout={layout}
              dagRoot={roots.dag}
            />
          )}
          <div className="ml-auto flex flex-wrap items-center justify-end gap-2 whitespace-nowrap">
            {analysis.kind === "dag" && roots.dag != null && (
              <button
                onClick={() => setRootState({ ...roots, dag: null })}
                className="rounded border border-border px-2 py-0.5 text-xs hover:bg-muted"
              >
                Whole DAG
              </button>
            )}
            {hasValues && (
              <div className="flex overflow-hidden rounded border border-border text-xs" title="What goes inside the circle">
                {(["label", "value"] as const).map((k) => (
                  <button
                    key={k}
                    onClick={() => setInside(k)}
                    className={`px-2 py-0.5 ${inside === k ? "bg-foreground text-background" : "hover:bg-muted"}`}
                  >
                    {k === "label" ? "Label inside" : "Value inside"}
                  </button>
                ))}
              </div>
            )}
            {hasValues &&
              (["label", "val"] as const).map((k) => (
                <button
                  key={k}
                  onClick={() => setPrefix((p) => ({ ...p, [k]: !p[k] }))}
                  className={`rounded border border-border px-2 py-0.5 font-mono text-xs ${prefix[k] ? "bg-foreground text-background" : "hover:bg-muted"}`}
                  title={`Write "${k}=" before each ${k === "val" ? "value" : "label"}`}
                >
                  {k}=
                </button>
              ))}
            <button
              onClick={() => setDrawing((d) => !d)}
              className={`rounded border border-border px-2 py-0.5 text-xs ${drawing ? "bg-foreground text-background" : "hover:bg-muted"}`}
              title="Draw on the graph with the mouse (ctrl/cmd+Z undoes the last stroke)"
            >
              Draw
            </button>
            <button
              onClick={() => {
                setView(bounds);
                setMoved(new Map());
              }}
              className="rounded border border-border px-2 py-0.5 text-xs hover:bg-muted"
            >
              Reset view
            </button>
          </div>
        </div>

        <div className="relative">
          {(drawing || strokes.length > 0) && (
            <div className="absolute left-2 top-2 z-10 flex items-center gap-1.5 rounded-md border border-border bg-card/90 px-2 py-1">
              {drawing &&
                PEN_COLORS.map((c) => (
                  <button
                    key={c}
                    onClick={() => setPen(c)}
                    className={`h-4 w-4 rounded-full border-2 ${pen === c ? "border-foreground" : "border-transparent"}`}
                    style={{ background: c }}
                    title="Pen color"
                  />
                ))}
              {strokes.length > 0 && (
                <button onClick={() => setStrokes([])} className="ml-1 text-xs text-muted-foreground underline hover:text-foreground">
                  clear
                </button>
              )}
            </div>
          )}
        <svg
          ref={svgRef}
          viewBox={`${view.x} ${view.y} ${view.w} ${view.h}`}
          onPointerDown={onBgDown}
          onPointerMove={onMove}
          onPointerUp={onUp}
          onPointerCancel={() => (drag.current = null)}
          className="h-[75vh] w-full touch-none select-none rounded-md border border-border bg-card"
          style={{ cursor: drawing ? "crosshair" : "grab" }}
        >
          <defs>
            <marker id="gv-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
              <path d="M0,0 L10,5 L0,10 z" fill="hsl(var(--muted-foreground))" />
            </marker>
          </defs>
          {layout && (
            <>
              {edges.map((e, i) => {
                const g = edgeGeometry(pos(e.u), pos(e.v), nodeR(e.u), nodeR(e.v), e.u === e.v, edgeSlots.get(i) ?? 0, e.u < e.v, showArrows);
                const faded = layout.info.get(e.u)?.faded || layout.info.get(e.v)?.faded;
                return (
                  <g key={i} opacity={faded ? 0.25 : 1}>
                    <path
                      d={g.d}
                      fill="none"
                      stroke="hsl(var(--muted-foreground))"
                      strokeWidth={1.6}
                      markerEnd={showArrows ? "url(#gv-arrow)" : undefined}
                    />
                    {e.w != null && (
                      <text
                        x={g.label.x}
                        y={g.label.y}
                        textAnchor="middle"
                        dominantBaseline="central"
                        fontSize={12}
                        fill="hsl(var(--foreground))"
                        stroke="hsl(var(--card))"
                        strokeWidth={4}
                        paintOrder="stroke"
                      >
                        {e.w}
                      </text>
                    )}
                  </g>
                );
              })}
              {nodes.map((id) => {
                const p = pos(id);
                const r = nodeR(id);
                const txt = shown(id);
                const info = layout.info.get(id) ?? {};
                const isRoot = info.isRoot || (analysis.kind === "dag" && roots.dag == null && layout.roots.includes(id));
                const val = values.values.get(id);
                const tip = [
                  `node ${id}`,
                  val != null && `value ${val}`,
                  info.depth != null && `depth ${info.depth}`,
                  info.parent != null && `parent ${info.parent}`,
                  info.subtree != null && (rootedTree ? `subtree size ${info.subtree}` : `reaches ${info.subtree} nodes (itself included)`),
                  analysis.rootable && (analysis.kind === "dag" && roots.dag === id ? "click: show the whole DAG" : "click: root here"),
                ]
                  .filter(Boolean)
                  .join("\n");
                return (
                  <g
                    key={id}
                    transform={`translate(${p.x},${p.y})`}
                    opacity={info.faded ? 0.3 : 1}
                    onPointerDown={(e) => onNodeDown(e, id)}
                    style={{ cursor: analysis.rootable ? "pointer" : "move" }}
                  >
                    <title>{tip}</title>
                    <circle
                      r={r}
                      fill={isRoot ? "hsl(var(--primary))" : "hsl(var(--background))"}
                      stroke={isRoot ? "hsl(var(--primary))" : "hsl(var(--foreground) / 0.55)"}
                      strokeWidth={1.6}
                    />
                    <text
                      y={txt.main.pre ? 3 : 0}
                      textAnchor="middle"
                      dominantBaseline="central"
                      fontSize={13}
                      fontWeight={600}
                      fill={isRoot ? "hsl(var(--primary-foreground))" : "hsl(var(--foreground))"}
                    >
                      {txt.main.text}
                    </text>
                    {txt.main.pre && (
                      <text
                        y={-8}
                        textAnchor="middle"
                        dominantBaseline="central"
                        fontSize={7}
                        fill={isRoot ? "hsl(var(--primary-foreground))" : "hsl(var(--muted-foreground))"}
                      >
                        {txt.main.pre}
                      </text>
                    )}
                    {txt.tag != null && (
                      <text
                        x={r * 0.75}
                        y={-r * 0.85}
                        fontSize={12}
                        fontWeight={700}
                        fill="hsl(var(--accent))"
                        stroke="hsl(var(--card))"
                        strokeWidth={4}
                        paintOrder="stroke"
                      >
                        {txt.tag.pre && <tspan fontSize={8} fontWeight={500}>{txt.tag.pre}</tspan>}
                        {txt.tag.text}
                      </text>
                    )}
                  </g>
                );
              })}
            </>
          )}
          {strokes.map((st, i) => (
            <polyline
              key={i}
              points={st.pts.map((q) => `${q.x},${q.y}`).join(" ")}
              fill="none"
              stroke={st.color}
              strokeWidth={2.5}
              vectorEffect="non-scaling-stroke"
              strokeLinecap="round"
              strokeLinejoin="round"
              pointerEvents="none"
            />
          ))}
        </svg>
        </div>
      </div>
    </div>
  );
}

function Summary({
  kind,
  directed,
  why,
  n,
  m,
  trees,
  layout,
  dagRoot,
}: {
  kind: string;
  directed: boolean;
  why?: string;
  n: number;
  m: number;
  trees: number;
  layout: Layout | null;
  dagRoot: string | null;
}) {
  const counts = `${n} node${n === 1 ? "" : "s"}, ${m} edge${m === 1 ? "" : "s"}`;
  const badge = (text: string) => (
    <span className="rounded bg-primary px-2 py-0.5 text-xs font-semibold text-primary-foreground">{text}</span>
  );
  if (kind === "tree" && layout)
    return (
      <span className="flex flex-wrap items-center gap-2 text-foreground">
        {badge("Tree")} {counts} · rooted at <b>{layout.roots[0]}</b> · height {layout.height}
        <span className="text-muted-foreground">· click a node to root there</span>
      </span>
    );
  if (kind === "forest" && layout)
    return (
      <span className="flex flex-wrap items-center gap-2 text-foreground">
        {badge(`Forest of ${trees} trees`)} {counts} · roots {layout.roots.join(", ")}
        <span className="text-muted-foreground">· click a node to root its tree there</span>
      </span>
    );
  if (kind === "dag" && layout)
    return dagRoot == null ? (
      <span className="flex flex-wrap items-center gap-2 text-foreground">
        {badge("DAG")} {counts} · sources {layout.roots.join(", ")}
        <span className="text-muted-foreground">· click a node to root there (shows what it reaches)</span>
      </span>
    ) : (
      <span className="flex flex-wrap items-center gap-2 text-foreground">
        {badge("DAG")} rooted at <b>{dagRoot}</b> · reaches {n - layout.hidden} of {n} · longest path {layout.height}
        {layout.hidden > 0 && <span className="text-muted-foreground">· the {layout.hidden} it can&apos;t reach are faded</span>}
      </span>
    );
  return (
    <span className="flex flex-wrap items-center gap-2 text-foreground">
      {badge(directed ? "Directed graph" : "Graph")} {counts}
      {why && <span className="text-muted-foreground">· can&apos;t be rooted: {why}</span>}
    </span>
  );
}

// the path for one edge, and where its weight goes. slot != 0 bends it (several edges between the same two nodes);
// `forward` says whether u is the smaller label, so a→b and b→a bend to opposite sides.
function edgeGeometry(p: Point, q: Point, ru: number, rv: number, self: boolean, slot: number, forward: boolean, arrow: boolean) {
  const tip = arrow ? 2 : 0;
  if (self) {
    const r = ru;
    const s = { x: p.x - 0.55 * r, y: p.y - 0.83 * r };
    const e = { x: p.x + 0.55 * r, y: p.y - 0.83 * r };
    return {
      d: `M${s.x},${s.y} C${p.x - 1.9 * r},${p.y - 3.2 * r} ${p.x + 1.9 * r},${p.y - 3.2 * r} ${e.x},${e.y}`,
      label: { x: p.x, y: p.y - 2.75 * r },
    };
  }
  const dx = q.x - p.x;
  const dy = q.y - p.y;
  const len = Math.hypot(dx, dy) || 1;
  if (slot === 0) {
    const ux = dx / len;
    const uy = dy / len;
    const s = { x: p.x + ux * ru, y: p.y + uy * ru };
    const e = { x: q.x - ux * (rv + tip), y: q.y - uy * (rv + tip) };
    return { d: `M${s.x},${s.y} L${e.x},${e.y}`, label: { x: (s.x + e.x) / 2, y: (s.y + e.y) / 2 } };
  }
  const bend = (forward ? 1 : -1) * slot * 44;
  const c = { x: (p.x + q.x) / 2 - (dy / len) * bend, y: (p.y + q.y) / 2 + (dx / len) * bend };
  const toward = (a: Point, b: Point, r: number) => {
    const l = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    return { x: a.x + ((b.x - a.x) / l) * r, y: a.y + ((b.y - a.y) / l) * r };
  };
  const s = toward(p, c, ru);
  const e = toward(q, c, rv + tip);
  return {
    d: `M${s.x},${s.y} Q${c.x},${c.y} ${e.x},${e.y}`,
    label: { x: 0.25 * s.x + 0.5 * c.x + 0.25 * e.x, y: 0.25 * s.y + 0.5 * c.y + 0.25 * e.y },
  };
}

// accepted input formats, shown as small examples side by side; an example line "text | note" gets a small grey note
function Formats({ items }: { items: { title: string; example: string; note?: string }[] }) {
  return (
    <span className="mt-1 grid grid-cols-[1fr_1fr_1.5fr] gap-2 font-normal">
      {items.map((f) => (
        <span key={f.title} className="block">
          <span className="block text-[11px] text-muted-foreground">{f.title}</span>
          <span className="block whitespace-pre rounded border border-border bg-muted/40 px-1.5 py-1 font-mono text-[11px] leading-4 text-foreground">
            {/* "text | note": the note is shown small and grey after the line */}
            {f.example.split("\n").map((line, i) => {
              const [text, note] = line.split(" | ");
              return (
                <span key={i} className="block">
                  {text}
                  {note && <span className="ml-1.5 font-sans text-[10px] text-muted-foreground">{note}</span>}
                </span>
              );
            })}
          </span>
          {f.note && <span className="block text-[10.5px] leading-4 text-muted-foreground">{f.note}</span>}
        </span>
      ))}
    </span>
  );
}
