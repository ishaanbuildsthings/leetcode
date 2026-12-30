"use client";

// The Visualizer tab (/templates/visualizer): type edges, see the tree / forest / DAG / graph, click a node to root it.
// Parsing and layout live in lib/graph-visualizer.ts; this file draws them and handles clicks, drags, pan and zoom.
//
// The board can be split into panes ("steps"): Duplicate copies a pane (graph, drawing, view) right after it, and each
// copy is edited on its own. The edges / values boxes edit the pane clicked last; how labels / values are shown is
// shared by every pane, and so is drawing: the ✎ Draw button on any pane's header turns it on or off for all of them.
// Each pane picks its own pen color.

import { memo, useCallback, useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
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
  | { kind: "draw" }
  | { kind: "erase" };
type Stroke = { color: string; pts: Point[] };
// the chosen roots belong to one input (key): typing new edges or flipping "directed" forgets them
type Roots = { key: string; forest: Map<number, string>; dag: string | null };
// one pane: its own graph, drawing, roots, hand-moved nodes and view (null view: fit the graph)
type Pane = {
  id: number;
  edgesText: string;
  valuesText: string;
  directed: boolean;
  // net -1 / +1 clicks since the edges were last typed by hand (shown as (-1), (+2), ...)
  shift: number;
  strokes: Stroke[];
  // earlier drawings, newest last: ctrl/cmd+Z goes back one (a stroke, an erase, an erase all)
  undo: Stroke[][];
  // how this pane draws its labels / values (the top bar sets every pane's at once, the pane's ⚙ just its own)
  display: Display;
  // this pane's pen color, and whether the mouse draws or erases
  pen: string;
  tool: "pen" | "eraser";
  roots: Roots;
  moved: Map<string, Point>;
  view: View | null;
};
// show: which numbers are drawn at all (a hidden one leaves its spot empty; nothing moves or resizes)
type Display = { inside: "label" | "value"; prefix: { label: boolean; val: boolean }; show: { label: boolean; val: boolean } };
const DEFAULT_DISPLAY: Display = { inside: "label", prefix: { label: false, val: false }, show: { label: true, val: true } };
const copyDisplay = (d: Display): Display => ({ inside: d.inside, prefix: { ...d.prefix }, show: { ...d.show } });
type Confirm = { x: number; y: number; text: string; ok: string; run: () => void };

// red, blue, green, orange, purple, black, then yellow, pink, cyan, lime, brown, gray (all dark enough to read on the card)
const PEN_COLORS = ["#dc2626", "#2563eb", "#16a34a", "#ea580c", "#9333ea", "#171717", "#ca8a04", "#db2777", "#0891b2", "#65a30d", "#92400e", "#6b7280"];
// the side panel: its starting width, and how narrow / wide the handle can make it (at most 60% of the window; dragged
// under 80px it folds away to nothing, and the handle stays to drag it back out)
const SIDE_DEFAULT = 320;
const clampSide = (w: number) => (w < 80 ? 0 : Math.round(Math.min(w, Math.max(200, window.innerWidth * 0.6))));
// how many pen colors show in a pane's header (the rest are behind the multicolor button)
const MAIN_COLORS = 3;
// the eraser's radius in screen pixels (big: it rubs out a wide band)
const ERASER_RADIUS = 40;
const UNDO_LIMIT = 100;
const radius = (label: string) => Math.max(15, 6 + 4 * label.length);
// a pane's drawing changed: the old one goes on its undo list
const remember = (p: Pane): Stroke[][] => [...p.undo.slice(-(UNDO_LIMIT - 1)), p.strokes];

// The strokes with everything inside the circle (c, r) cut away: a stroke the circle crosses splits in two, exactly at
// the circle's edge. Returns the same array when nothing was touched.
function eraseStrokes(strokes: Stroke[], c: Point, r: number): Stroke[] {
  const out: Stroke[] = [];
  let changed = false;
  for (const st of strokes) {
    const pts = st.pts;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const q of pts) {
      x0 = Math.min(x0, q.x);
      y0 = Math.min(y0, q.y);
      x1 = Math.max(x1, q.x);
      y1 = Math.max(y1, q.y);
    }
    if (c.x + r < x0 || c.x - r > x1 || c.y + r < y0 || c.y - r > y1) {
      out.push(st); // nowhere near it
      continue;
    }
    if (pts.length < 2) {
      if ((pts[0].x - c.x) ** 2 + (pts[0].y - c.y) ** 2 > r * r) out.push(st);
      else changed = true;
      continue;
    }
    const pieces: Point[][] = [];
    let cur: Point[] = [];
    const flush = () => {
      if (cur.length >= 2) pieces.push(cur);
      cur = [];
    };
    for (let i = 0; i + 1 < pts.length; i++) {
      const a = pts[i], b = pts[i + 1];
      const dx = b.x - a.x, dy = b.y - a.y, fx = a.x - c.x, fy = a.y - c.y;
      // where a + t (b - a) is inside the circle: t1 < t < t2, cut to 0..1
      const A = dx * dx + dy * dy, B = 2 * (fx * dx + fy * dy), C = fx * fx + fy * fy - r * r;
      let inside: [number, number] | null = null;
      if (A === 0) inside = C < 0 ? [0, 1] : null;
      else {
        const disc = B * B - 4 * A * C;
        if (disc > 0) {
          const sq = Math.sqrt(disc);
          const lo = Math.max(0, (-B - sq) / (2 * A)), hi = Math.min(1, (-B + sq) / (2 * A));
          if (lo < hi) inside = [lo, hi];
        }
      }
      if (!cur.length) cur.push(a);
      if (!inside) {
        cur.push(b);
        continue;
      }
      changed = true;
      const at = (t: number) => ({ x: a.x + dx * t, y: a.y + dy * t });
      if (inside[0] > 0) cur.push(at(inside[0]));
      else cur.pop(); // (a itself is inside)
      flush();
      if (inside[1] < 1) cur.push(at(inside[1]), b);
    }
    flush();
    if (pieces.length === 1 && pieces[0].length === pts.length && !changed) out.push(st);
    else for (const piece of pieces) out.push({ color: st.color, pts: piece });
  }
  return changed ? out : strokes;
}
const emptyRoots = (): Roots => ({ key: "", forest: new Map(), dag: null });
const newPane = (id: number, from: Partial<Pane> = {}): Pane => ({
  id,
  edgesText: SAMPLE_EDGES,
  valuesText: "",
  directed: false,
  shift: 0,
  strokes: [],
  undo: [],
  display: copyDisplay(DEFAULT_DISPLAY),
  pen: PEN_COLORS[0],
  tool: "pen",
  roots: emptyRoots(),
  moved: new Map(),
  view: null,
  ...from,
});
// a full copy (the maps too), so editing the copy never touches the original
const copyPane = (p: Pane, id: number): Pane => ({
  ...p,
  id,
  strokes: p.strokes.map((s) => ({ color: s.color, pts: [...s.pts] })),
  undo: [],
  display: copyDisplay(p.display),
  roots: { ...p.roots, forest: new Map(p.roots.forest) },
  moved: new Map(p.moved),
  view: p.view && { ...p.view },
});

export function GraphVisualizer() {
  const [panes, setPanes] = useState<Pane[]>(() => [newPane(1)]);
  const nextId = useRef(2);
  const [activeId, setActiveId] = useState(1);
  const active = panes.find((p) => p.id === activeId) ?? panes[0];
  const [loaded, setLoaded] = useState(false);
  // the top bar's display controls change every pane's settings
  const setAllDisplays = (fn: (d: Display) => Display) => setPanes((ps) => ps.map((p) => ({ ...p, display: fn(p.display) })));
  // drawing mode, for every pane at once (the mouse draws instead of moving nodes / panning)
  const [drawing, setDrawing] = useState(false);
  const toggleDrawing = useCallback(() => setDrawing((d) => !d), []);
  // panes side by side before the next row starts, and the big view over the whole page
  const [perRow, setPerRow] = useState(2);
  // the side panel's width on wide screens, set by dragging the handle between it and the panes
  const [sideWidth, setSideWidth] = useState(SIDE_DEFAULT);
  const startSideDrag = (e: React.PointerEvent<HTMLDivElement>) => {
    e.preventDefault();
    const handle = e.currentTarget;
    handle.setPointerCapture(e.pointerId);
    const x0 = e.clientX, w0 = sideWidth;
    const move = (ev: PointerEvent) => setSideWidth(clampSide(w0 + ev.clientX - x0));
    const up = () => {
      handle.removeEventListener("pointermove", move);
      handle.removeEventListener("pointerup", up);
      handle.removeEventListener("pointercancel", up);
    };
    handle.addEventListener("pointermove", move);
    handle.addEventListener("pointerup", up);
    handle.addEventListener("pointercancel", up);
  };
  const [expanded, setExpanded] = useState(false);
  const [confirm, setConfirm] = useState<Confirm | null>(null);
  // Fit to page: each pane fits its view when this number goes up
  const [fitTick, setFitTick] = useState(0);
  const [dragId, setDragId] = useState<number | null>(null);
  const [overId, setOverId] = useState<number | null>(null);
  // the active pane draws its summary (kind, counts, roots) into the bar above the panes
  const [summarySlot, setSummarySlot] = useState<HTMLDivElement | null>(null);

  const update = useCallback((id: number, fn: (p: Pane) => Pane) => setPanes((ps) => ps.map((p) => (p.id === id ? fn(p) : p))), []);

  // ctrl/cmd+Z takes back the active pane's last stroke, erase or erase all (not while typing in a box)
  const activeRef = useRef(active);
  useEffect(() => {
    activeRef.current = active;
  });
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!(e.ctrlKey || e.metaKey) || e.shiftKey || e.key.toLowerCase() !== "z") return;
      if (e.target instanceof Element && e.target.closest("input, textarea, [contenteditable]")) return;
      const a = activeRef.current;
      if (!a.undo.length && !a.strokes.length) return;
      e.preventDefault();
      // (a drawing saved from an earlier visit has no undo list: then take back its last stroke)
      update(a.id, (p) => (p.undo.length ? { ...p, strokes: p.undo[p.undo.length - 1], undo: p.undo.slice(0, -1) } : { ...p, strokes: p.strokes.slice(0, -1) }));
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [update]);

  // Esc: closes the confirm first, then the big view
  useEffect(() => {
    if (!confirm && !expanded) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      if (confirm) setConfirm(null);
      else setExpanded(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [confirm, expanded]);
  // the page behind the big view doesn't scroll
  useEffect(() => {
    if (!expanded) return;
    const old = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = old;
    };
  }, [expanded]);

  // last session's panes (read after mount so the server render matches); older saves had one board's fields
  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "null");
      if (saved) {
        const list: Partial<Pane>[] = Array.isArray(saved.panes) ? saved.panes : [saved];
        // every pane draws the same graph (the boxes on the left); older saves could differ, so the first pane's wins
        const g = list[0] ?? {};
        const restored = list.map((s, i) =>
          newPane(i + 1, {
            edgesText: g.edgesText ?? SAMPLE_EDGES,
            valuesText: g.valuesText ?? "",
            directed: !!g.directed,
            shift: Number(g.shift) || 0,
            strokes: Array.isArray(s.strokes) ? s.strokes : [],
            pen: PEN_COLORS.includes(s.pen ?? "") ? s.pen : PEN_COLORS[0],
            // (older saves had one setting for the whole board)
            display: readDisplay(s.display ?? { inside: saved.inside, show: saved.show }),
          }),
        );
        if (restored.length) {
          // eslint-disable-next-line react-hooks/set-state-in-effect -- (read after mount, so the server render matches)
          setPanes(restored);
          setActiveId(1);
          nextId.current = restored.length + 1;
        }
        if ([1, 2, 3, 4].includes(saved.perRow)) setPerRow(saved.perRow);
        if (saved.sideWidth != null && Number(saved.sideWidth) >= 0) setSideWidth(clampSide(Number(saved.sideWidth)));
      }
    } catch {}
    setLoaded(true);
  }, []);
  useEffect(() => {
    if (!loaded) return;
    const keep = panes.map(({ edgesText, valuesText, directed, shift, strokes, pen, display }) => ({
      edgesText,
      valuesText,
      directed,
      shift,
      strokes,
      pen,
      display,
    }));
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ panes: keep, perRow, sideWidth }));
  }, [loaded, panes, perRow, sideWidth]);

  // the boxes on the left are the graph every pane draws: a change there goes to all of them (a pane's own things are
  // its drawing, view, dragged nodes, root and ⚙ settings)
  const updateGraph = (fn: (p: Pane) => Pane) => setPanes((ps) => ps.map(fn));
  const parsed = useMemo(() => parseEdges(active.edgesText), [active.edgesText]);
  const values = useMemo(() => parseValues(active.valuesText, parsed.nodes), [active.valuesText, parsed.nodes]);
  // the top bar's label / value controls show once there are values
  const anyValues = active.valuesText.trim() !== "";
  const shiftBy = (d: number) => updateGraph((p) => ({ ...p, edgesText: shiftEdgesText(p.edgesText, d), shift: p.shift + d }));

  // ---- pane actions
  const duplicate = useCallback((id: number) => {
    const fresh = nextId.current++;
    setPanes((ps) => {
      const i = ps.findIndex((p) => p.id === id);
      return [...ps.slice(0, i + 1), copyPane(ps[i], fresh), ...ps.slice(i + 1)];
    });
    setActiveId(fresh);
  }, []);
  // a confirm whose button sits right under the mouse, so a second click in the same spot says yes
  const askClear = useCallback(
    (id: number, e: React.MouseEvent) =>
      setConfirm({
        x: e.clientX,
        y: e.clientY,
        text: "Erase all of this pane's drawing?",
        ok: "Erase all",
        run: () => update(id, (p) => ({ ...p, undo: remember(p), strokes: [] })),
      }),
    [update],
  );
  // every pane's drawing at once (each pane can take its own back with ctrl/cmd+Z)
  const askClearAll = (e: React.MouseEvent) =>
    setConfirm({
      x: e.clientX,
      y: e.clientY,
      text: "Erase the drawing on every pane?",
      ok: "Erase all panes",
      run: () => setPanes((ps) => ps.map((p) => (p.strokes.length ? { ...p, undo: remember(p), strokes: [] } : p))),
    });
  const askRemove = useCallback(
    (id: number, e: React.MouseEvent) =>
      setConfirm({
        x: e.clientX,
        y: e.clientY,
        text: "Remove this pane?",
        ok: "Remove",
        run: () => setPanes((ps) => (ps.length > 1 ? ps.filter((p) => p.id !== id) : ps)),
      }),
    [],
  );
  const dropOn = useCallback(
    (target: number) => {
      setOverId(null);
      setDragId(null);
      if (dragId == null || dragId === target) return;
      setPanes((ps) => {
        const from = ps.findIndex((p) => p.id === dragId);
        const to = ps.findIndex((p) => p.id === target);
        const out = [...ps];
        const [moving] = out.splice(from, 1);
        out.splice(to, 0, moving);
        return out;
      });
    },
    [dragId],
  );
  const dnd = useMemo(
    () => ({
      start: (id: number) => setDragId(id),
      over: (id: number) => setOverId(id),
      end: () => {
        setDragId(null);
        setOverId(null);
      },
      drop: dropOn,
    }),
    [dropOn],
  );

  const cols = Math.min(perRow, panes.length);
  // one pane: tall; several: shorter, so a row fits on screen (the big view fills its rows instead)
  const paneHeight = expanded ? "" : panes.length === 1 ? "75vh" : cols >= 3 ? "42vh" : "55vh";
  const btn = "rounded border border-border px-2 py-0.5 text-xs hover:bg-muted";

  return (
    <div className="flex flex-col gap-4 lg:flex-row lg:gap-0" style={{ "--side-w": `${sideWidth}px` } as React.CSSProperties}>
      <div className={`flex w-full flex-col gap-3 lg:w-[var(--side-w)] lg:shrink-0 lg:overflow-hidden ${sideWidth === 0 ? "lg:hidden" : ""}`}>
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
            value={active.edgesText}
            // typed by hand: this is the new starting point for the -1 / +1 count
            onChange={(e) => {
              const text = e.target.value;
              updateGraph((p) => ({ ...p, edgesText: text, shift: 0 }));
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
          {active.shift !== 0 && (
            <>
              <span className="font-mono text-sm font-semibold text-red-600" title="net change since you last typed the edges">
                ({active.shift > 0 ? "+" : "-"}
                {Math.abs(active.shift)})
              </span>
              <button onClick={() => shiftBy(-active.shift)} className="text-xs text-muted-foreground underline hover:text-foreground">
                undo
              </button>
            </>
          )}
        </div>
        <label className="flex items-center gap-2 text-sm text-foreground">
          <input
            type="checkbox"
            checked={active.directed}
            onChange={(e) => {
              const on = e.target.checked;
              updateGraph((p) => ({ ...p, directed: on }));
            }}
            className="h-4 w-4"
          />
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
            value={active.valuesText}
            onChange={(e) => {
              const text = e.target.value;
              updateGraph((p) => ({ ...p, valuesText: text }));
            }}
            spellCheck={false}
            rows={5}
            className="mt-1 w-full rounded-md border border-border bg-card p-2 font-mono text-sm text-foreground"
            placeholder={"5 3 8 1"}
          />
        </label>
        {values.note && <p className="text-xs text-muted-foreground">{values.note}</p>}
        <p className="text-xs text-muted-foreground">
          A row with one number is a node with no edges. Drag nodes to move them, drag the background to pan, pinch or
          ctrl/cmd + scroll to zoom, Fit to page to see everything again. ✎ Draw on a pane&apos;s header (on any pane) turns drawing on for all of them; + on a pane copies it, to
          write out the next step on its own copy.
        </p>
      </div>

      {/* drag left / right to resize the side panel (wide screens; double-click: back to the starting width) */}
      <div
        onPointerDown={startSideDrag}
        onDoubleClick={() => setSideWidth(SIDE_DEFAULT)}
        className="group relative hidden w-4 shrink-0 cursor-col-resize touch-none select-none lg:block"
        title={sideWidth === 0 ? "Drag right to bring back the side panel (double-click to reset)" : "Drag to resize the side panel; all the way left hides it (double-click to reset)"}
      >
        {/* a thin line the whole height, and a small dotted grip that stays in view while the page scrolls */}
        <div className="absolute inset-y-0 left-1/2 w-px -translate-x-1/2 bg-border group-hover:bg-muted-foreground/60" />
        <div className="sticky top-[45vh] mx-auto grid h-9 w-3 grid-cols-2 place-items-center gap-y-0.5 rounded-sm border border-border bg-card px-[2px] py-1 group-hover:border-muted-foreground/60 group-active:border-primary">
          {Array.from({ length: 6 }, (_, i) => (
            <span key={i} className="h-[3px] w-[3px] rounded-full bg-muted-foreground/50 group-hover:bg-muted-foreground" />
          ))}
        </div>
      </div>
      {expanded && <div className="fixed inset-0 z-40 bg-black/40" onClick={() => setExpanded(false)} />}
      <div
        className={
          expanded
            ? "fixed inset-3 z-50 flex flex-col gap-2 rounded-lg border border-border bg-background p-3 shadow-2xl"
            : "flex min-w-0 flex-1 flex-col gap-2"
        }
      >
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <div ref={setSummarySlot} className="flex min-w-0 flex-wrap items-center gap-2" />
          <div className="ml-auto flex flex-wrap items-center justify-end gap-2 whitespace-nowrap">
            {anyValues && <DisplayControls displays={panes.map((p) => p.display)} set={setAllDisplays} hasValues scope="every pane" />}
            {panes.length > 1 && panes.some((p) => p.strokes.length) && (
              <button onClick={askClearAll} className={btn} title="Erase the drawing on every pane (ctrl/cmd+Z on a pane brings its drawing back)">
                Erase all panes
              </button>
            )}
            <button onClick={() => setFitTick((t) => t + 1)} className={btn} title="Fit every pane to its graph and drawing (moved nodes stay where they are)">
              Fit to page
            </button>
            {panes.length > 1 && (
              <div className="flex items-center overflow-hidden rounded border border-border text-xs" title="Panes side by side in a row">
                <span className="px-1.5 text-muted-foreground">per row</span>
                {[1, 2, 3, 4].map((k) => (
                  <button key={k} onClick={() => setPerRow(k)} className={`px-1.5 py-0.5 ${perRow === k ? "bg-foreground text-background" : "hover:bg-muted"}`}>
                    {k}
                  </button>
                ))}
              </div>
            )}
            <button
              onClick={() => setExpanded((x) => !x)}
              className={btn}
              title={expanded ? "Back to the page (Esc)" : "Fill the screen with the panes"}
            >
              {expanded ? "⤡ Exit" : "⤢ Expand"}
            </button>
          </div>
        </div>

        <div
          className={`grid gap-2 ${expanded ? "min-h-0 flex-1 overflow-auto" : ""}`}
          style={{
            gridTemplateColumns: `repeat(${cols}, minmax(0, 1fr))`,
            gridAutoRows: expanded ? "minmax(280px, 1fr)" : undefined,
          }}
        >
          {panes.map((p, i) => (
            <GraphPane
              key={p.id}
              pane={p}
              index={i}
              count={panes.length}
              active={p.id === active.id}
              update={update}
              setActive={setActiveId}
              fitTick={fitTick}
              drawing={drawing}
              toggleDrawing={toggleDrawing}
              height={paneHeight}
              summarySlot={p.id === active.id ? summarySlot : null}
              onDuplicate={duplicate}
              onClear={askClear}
              onRemove={askRemove}
              dnd={dnd}
              dragging={dragId === p.id}
              dropTarget={overId === p.id && dragId != null && dragId !== p.id}
            />
          ))}
        </div>
      </div>

      {confirm && <ConfirmAtMouse confirm={confirm} close={() => setConfirm(null)} />}
    </div>
  );
}

// A small yes / no whose yes button is centred on where the mouse was, above the page.
function ConfirmAtMouse({ confirm, close }: { confirm: Confirm; close: () => void }) {
  const ref = useRef<HTMLDivElement>(null);
  // the question slides sideways to stay on screen near an edge (the button stays under the mouse)
  const captionRef = useRef<HTMLDivElement>(null);
  const [nudge, setNudge] = useState(0);
  useLayoutEffect(() => {
    const r = captionRef.current?.getBoundingClientRect();
    if (!r) return;
    const over = r.right + 8 - window.innerWidth;
    const under = 8 - r.left;
    // eslint-disable-next-line react-hooks/set-state-in-effect -- (measured once it is on screen)
    setNudge(over > 0 ? -over : under > 0 ? under : 0);
  }, [confirm]);
  // a press anywhere else is a no
  useEffect(() => {
    const onDown = (e: PointerEvent) => {
      if (!ref.current?.contains(e.target as Node)) close();
    };
    window.addEventListener("pointerdown", onDown, true);
    return () => window.removeEventListener("pointerdown", onDown, true);
  }, [close]);
  return (
    <div ref={ref} className="fixed z-[70] h-0 w-0" style={{ left: confirm.x, top: confirm.y }}>
      <div
        ref={captionRef}
        className="absolute -top-10 left-0 -translate-x-1/2 whitespace-nowrap rounded bg-foreground px-2 py-1 text-[11px] text-background shadow"
        style={{ marginLeft: nudge }}
      >
        {confirm.text}
      </div>
      <button
        autoFocus
        onClick={() => {
          confirm.run();
          close();
        }}
        className="absolute left-0 top-0 -translate-x-1/2 -translate-y-1/2 whitespace-nowrap rounded bg-red-600 px-3 py-1 text-xs font-semibold text-white shadow hover:bg-red-700"
      >
        {confirm.ok}
      </button>
      <button
        onClick={close}
        className="absolute left-0 top-4 -translate-x-1/2 whitespace-nowrap rounded bg-card px-1.5 text-[11px] text-muted-foreground underline shadow hover:text-foreground"
      >
        cancel
      </button>
    </div>
  );
}

type PaneProps = {
  pane: Pane;
  index: number;
  count: number;
  active: boolean;
  update: (id: number, fn: (p: Pane) => Pane) => void;
  setActive: (id: number) => void;
  fitTick: number;
  drawing: boolean;
  toggleDrawing: () => void;
  // a css height, or "" to fill the grid row (the big view)
  height: string;
  // where the active pane writes its summary (null for the others)
  summarySlot: HTMLElement | null;
  onDuplicate: (id: number) => void;
  onClear: (id: number, e: React.MouseEvent) => void;
  onRemove: (id: number, e: React.MouseEvent) => void;
  dnd: { start: (id: number) => void; over: (id: number) => void; end: () => void; drop: (id: number) => void };
  dragging: boolean;
  dropTarget: boolean;
};

// A saved display setting, with anything missing filled in from the default.
function readDisplay(d: { inside?: string; prefix?: { label?: boolean; val?: boolean }; show?: { label?: boolean; val?: boolean } } | undefined): Display {
  return {
    inside: d?.inside === "value" ? "value" : "label",
    prefix: { label: !!d?.prefix?.label, val: !!d?.prefix?.val },
    show: { label: d?.show?.label !== false, val: d?.show?.val !== false },
  };
}

// Closes a card when the mouse goes down anywhere outside ref.
function useCloseOutside(ref: React.RefObject<HTMLElement | null>, open: boolean, close: () => void) {
  const closeRef = useRef(close);
  useEffect(() => {
    closeRef.current = close;
  });
  useEffect(() => {
    if (!open) return;
    const onDown = (e: PointerEvent) => {
      if (!ref.current?.contains(e.target as Node)) closeRef.current();
    };
    window.addEventListener("pointerdown", onDown, true);
    return () => window.removeEventListener("pointerdown", onDown, true);
  }, [open, ref]);
}

// The label / value controls, for every pane (the top bar) or one pane (its ⚙). In the top bar a checkbox or button
// shows as on only when every pane has it on; changing it sets it on all of them.
function DisplayControls({
  displays,
  set,
  hasValues,
  scope,
  column,
}: {
  displays: Display[];
  set: (fn: (d: Display) => Display) => void;
  hasValues: boolean;
  scope: string;
  column?: boolean;
}) {
  const same = <T,>(f: (d: Display) => T): T | null => (displays.every((d) => f(d) === f(displays[0])) ? f(displays[0]) : null);
  const inside = same((d) => d.inside);
  const box = "rounded border border-border px-2 py-0.5 text-xs font-mono";
  const kinds = hasValues ? (["label", "val"] as const) : (["label"] as const);
  return (
    <div className={`flex ${column ? "flex-col items-start gap-2" : "items-center gap-2"} text-xs text-foreground`}>
      {hasValues && (
        <div className="flex overflow-hidden rounded border border-border" title={`What goes inside the circle, on ${scope}`}>
          {(["label", "value"] as const).map((k) => (
            <button
              key={k}
              onClick={() => set((d) => ({ ...d, inside: k }))}
              className={`px-2 py-0.5 ${inside === k ? "bg-foreground text-background" : "hover:bg-muted"}`}
            >
              {k === "label" ? "Label inside" : "Value inside"}
            </button>
          ))}
        </div>
      )}
      <div className="flex items-center gap-2" title={`Which numbers are drawn, on ${scope}`}>
        <span className="text-muted-foreground">show:</span>
        {[...kinds].reverse().map((k) => (
          <label key={k} className="flex cursor-pointer items-center gap-1">
            <input
              type="checkbox"
              checked={displays.every((d) => d.show[k])}
              onChange={(e) => {
                const on = e.target.checked;
                set((d) => ({ ...d, show: { ...d.show, [k]: on } }));
              }}
              className="h-3.5 w-3.5"
            />
            {k === "val" ? "values" : "labels"}
          </label>
        ))}
      </div>
      <div className="flex items-center gap-2">
        {kinds.map((k) => {
          const on = displays.every((d) => d.prefix[k]);
          return (
            <button
              key={k}
              onClick={() => set((d) => ({ ...d, prefix: { ...d.prefix, [k]: !on } }))}
              className={`${box} ${on ? "bg-foreground text-background" : "hover:bg-muted"}`}
              title={`Write "${k}=" before each ${k === "val" ? "value" : "label"}, on ${scope}`}
            >
              {k}=
            </button>
          );
        })}
      </div>
    </div>
  );
}

// One pen color to pick (big: the size in the more-colors card).
function Swatch({ color, on, pick, big }: { color: string; on: boolean; pick: (c: string) => void; big?: boolean }) {
  return (
    <button
      onClick={() => pick(color)}
      className={`${big ? "h-5 w-5" : "h-3.5 w-3.5"} shrink-0 rounded-full border-2 ${on ? "border-foreground" : "border-transparent"}`}
      style={{ background: color }}
      title="Pen color for this pane"
    />
  );
}

// One pane: its header (number, drag to move, duplicate (+) / remove (✕); while drawing, pen, eraser, erase all) and its graph.
const GraphPane = memo(function GraphPane({
  pane,
  index,
  count,
  active,
  update,
  setActive,
  fitTick,
  drawing,
  toggleDrawing,
  height,
  summarySlot,
  onDuplicate,
  onClear,
  onRemove,
  dnd,
  dragging,
  dropTarget,
}: PaneProps) {
  // whiteboard: pen strokes in graph coordinates, so they pan and zoom with the graph
  const { edgesText, valuesText, directed, strokes, moved, pen } = pane;
  const set = (fn: (p: Pane) => Pane) => update(pane.id, fn);
  const { inside, prefix, show } = pane.display;
  const arrowId = `gv-arrow-${useId().replace(/[^a-zA-Z0-9_-]/g, "")}`;

  const parsed = useMemo(() => parseEdges(edgesText), [edgesText]);
  const values = useMemo(() => parseValues(valuesText, parsed.nodes), [valuesText, parsed.nodes]);
  // nodes that only appear in the values list are real nodes with no edges
  const nodes = useMemo(() => {
    const extra = [...values.values.keys()].filter((x) => !parsed.nodes.includes(x));
    return extra.length ? sortLabels([...parsed.nodes, ...extra]) : parsed.nodes;
  }, [parsed.nodes, values.values]);
  const edges = parsed.edges;
  const analysis = useMemo(() => analyze(nodes, edges, directed), [nodes, edges, directed]);

  const graphKey = `${directed}|${edgesText}|${nodes.length}`;
  // (memoized: a fresh empty Map every render would re-run the layout and reset the view forever)
  const roots = useMemo(() => (pane.roots.key === graphKey ? pane.roots : { ...emptyRoots(), key: graphKey }), [pane.roots, graphKey]);
  const setRoots = (r: Roots) => set((p) => ({ ...p, roots: r }));

  // text in the circle and on the corner tag (a node with no value keeps its label inside)
  const shown = (id: string) => {
    const val = values.values.get(id);
    // the "label=" / "val=" words are drawn small; only the number sizes the circle
    // (hidden: drawn blank, so the circle keeps its size)
    const L = { text: id, pre: prefix.label ? "label=" : "", hidden: !show.label };
    const V = val == null ? undefined : { text: String(val), pre: prefix.val ? "val=" : "", hidden: !show.val };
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
  const view = pane.view ?? bounds;
  // the fitted view: every node where it is now (moved ones too) and all of the drawing. 100% zoom is this view.
  const fitBox = useMemo((): View => {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    const take = (x: number, y: number, r: number) => {
      x0 = Math.min(x0, x - r);
      y0 = Math.min(y0, y - r);
      x1 = Math.max(x1, x + r);
      y1 = Math.max(y1, y + r);
    };
    if (layout) for (const [id, q] of layout.pos) take((moved.get(id) ?? q).x, (moved.get(id) ?? q).y, radius(id) + 30);
    for (const st of strokes) for (const q of st.pts) take(q.x, q.y, 12);
    if (x0 === Infinity) return bounds;
    return { x: x0, y: y0, w: Math.max(x1 - x0, 200), h: Math.max(y1 - y0, 160) };
  }, [layout, moved, strokes, bounds]);
  // Fit to page (top bar): every pane fits when this number goes up
  const lastFit = useRef(fitTick);
  useEffect(() => {
    if (lastFit.current === fitTick) return;
    lastFit.current = fitTick;
    update(pane.id, (p) => ({ ...p, view: fitBox }));
  }, [fitTick, fitBox, update, pane.id]);
  // this pane's zoom, as a percent of the fitted view, and its − / + (around the middle of the pane)
  const zoomPct = Math.round((fitBox.w / view.w) * 100);
  const zoomBy = (f: number) => {
    const cx = view.x + view.w / 2, cy = view.y + view.h / 2;
    const w = view.w / f, h = view.h / f;
    set((p) => ({ ...p, view: { x: cx - w / 2, y: cy - h / 2, w, h } }));
  };
  const setView = (v: View) => set((p) => ({ ...p, view: v }));
  // a new layout (new edges, a new root) fits the view again and forgets moved nodes; a pane that was just made as a
  // copy keeps the view and nodes it was copied with
  const lastBounds = useRef(bounds);
  useEffect(() => {
    if (lastBounds.current === bounds) return;
    lastBounds.current = bounds;
    update(pane.id, (p) => ({ ...p, view: null, moved: new Map() }));
  }, [bounds, update, pane.id]);

  const svgRef = useRef<SVGSVGElement>(null);
  const drag = useRef<Drag | null>(null);
  // the eraser's outline under the mouse (graph coordinates; r: its radius at the zoom it was measured at)
  const [lens, setLens] = useState<{ x: number; y: number; r: number } | null>(null);
  const erasing = drawing && pane.tool === "eraser";
  // the more-colors card: open / closed, and whether the pen uses one of its colors
  const [moreOpen, setMoreOpen] = useState(false);
  const moreRef = useRef<HTMLDivElement>(null);
  const moreOn = pane.tool === "pen" && PEN_COLORS.indexOf(pen) >= MAIN_COLORS;
  const pickPen = (c: string) => {
    set((p) => ({ ...p, pen: c, tool: "pen" }));
    setMoreOpen(false);
  };
  // a press anywhere outside a card closes it
  useCloseOutside(moreRef, moreOpen, () => setMoreOpen(false));
  // the ⚙ card: this pane's own label / value settings
  const [gearOpen, setGearOpen] = useState(false);
  const gearRef = useRef<HTMLDivElement>(null);
  useCloseOutside(gearRef, gearOpen, () => setGearOpen(false));
  const setDisplay = (fn: (d: Display) => Display) => set((p) => ({ ...p, display: fn(p.display) }));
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

  // zoom around the cursor with a trackpad pinch or ctrl/cmd + scroll (a plain scroll moves the page, as usual; a
  // non-passive listener, so a zoom doesn't also scroll the page)
  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    const onWheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      const r = svg.getBoundingClientRect();
      const v = viewRef.current;
      const s = Math.max(v.w / r.width, v.h / r.height);
      // the visible area is centred in the box, so measure the cursor from the centre
      const cx = v.x + v.w / 2 + (e.clientX - r.left - r.width / 2) * s;
      const cy = v.y + v.h / 2 + (e.clientY - r.top - r.height / 2) * s;
      const f = Math.exp(e.deltaY * 0.0015);
      update(pane.id, (p) => ({ ...p, view: { x: cx - (cx - v.x) * f, y: cy - (cy - v.y) * f, w: v.w * f, h: v.h * f } }));
    };
    svg.addEventListener("wheel", onWheel, { passive: false });
    return () => svg.removeEventListener("wheel", onWheel);
  }, [update, pane.id]);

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
    if (erasing) {
      drag.current = { kind: "erase" };
      const q = toGraph(e);
      const r = ERASER_RADIUS * unitsPerPx();
      set((p) => ({ ...p, undo: remember(p), strokes: eraseStrokes(p.strokes, q, r) }));
      return;
    }
    if (drawing) {
      drag.current = { kind: "draw" };
      const q = toGraph(e);
      set((p) => ({ ...p, undo: remember(p), strokes: [...p.strokes, { color: pen, pts: [q] }] }));
      return;
    }
    drag.current = { kind: "pan", sx: e.clientX, sy: e.clientY, view, moved: false };
  };
  const onMove = (e: React.PointerEvent) => {
    if (erasing) {
      const q = toGraph(e);
      const r = ERASER_RADIUS * unitsPerPx();
      setLens({ ...q, r });
      if (drag.current?.kind === "erase") set((p) => ({ ...p, strokes: eraseStrokes(p.strokes, q, r) }));
      return;
    }
    const d = drag.current;
    if (!d || d.kind === "erase") return; // (an erase that outlived erasing mode)
    if (d.kind === "draw") {
      const q = toGraph(e);
      set((p) => {
        const last = p.strokes[p.strokes.length - 1];
        return last ? { ...p, strokes: [...p.strokes.slice(0, -1), { ...last, pts: [...last.pts, q] }] } : p;
      });
      return;
    }
    const dx = e.clientX - d.sx;
    const dy = e.clientY - d.sy;
    if (Math.abs(dx) + Math.abs(dy) > 4) d.moved = true;
    if (!d.moved) return;
    const s = unitsPerPx();
    if (d.kind === "node") set((p) => ({ ...p, moved: new Map(p.moved).set(d.id, { x: d.ox + dx * s, y: d.oy + dy * s }) }));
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
      setRoots({ ...roots, dag: roots.dag === id ? null : id });
    } else {
      const ci = analysis.components.findIndex((c) => c.includes(id));
      setRoots({ ...roots, forest: new Map(roots.forest).set(ci, id) });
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
  const headBtn = "rounded px-1 py-0.5 text-muted-foreground hover:bg-muted hover:text-foreground disabled:opacity-40 disabled:hover:bg-transparent";

  return (
    <div
      onPointerDownCapture={() => setActive(pane.id)}
      onDragOver={(e) => {
        e.preventDefault();
        dnd.over(pane.id);
      }}
      onDrop={(e) => {
        e.preventDefault();
        dnd.drop(pane.id);
      }}
      className={`relative flex min-h-0 flex-col rounded-md border bg-card ${active && count > 1 ? "border-primary ring-1 ring-primary" : "border-border"} ${
        dropTarget ? "outline-dashed outline-2 outline-offset-2 outline-primary" : ""
      } ${dragging ? "opacity-50" : ""}`}
      style={height ? { height } : undefined}
    >
      {summarySlot &&
        createPortal(
          parsed.error ? (
            <span className="text-red-600">{parsed.error}</span>
          ) : tooBig ? (
            <span className="text-red-600">
              {nodes.length} nodes is too many to draw here (limit {analysis.kind === "graph" ? MAX_FORCE_NODES : MAX_NODES}
              {analysis.kind === "graph" ? " for graphs with a cycle" : ""})
            </span>
          ) : (
            <>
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
              {analysis.kind === "dag" && roots.dag != null && (
                <button onClick={() => setRoots({ ...roots, dag: null })} className="rounded border border-border px-2 py-0.5 text-xs hover:bg-muted">
                  Whole DAG
                </button>
              )}
            </>
          ),
          summarySlot,
        )}
      {/* the header, one row: drag it to move the pane; while drawing it holds the pen colors, the eraser and Erase all;
          + copies the pane, ✕ removes it (it wraps only when the pane is too narrow, so nothing is cut off) */}
      <div
        draggable
        onDragStart={(e) => {
          e.dataTransfer.effectAllowed = "move";
          e.dataTransfer.setData("text/plain", String(pane.id));
          dnd.start(pane.id);
        }}
        onDragEnd={dnd.end}
        className="flex cursor-grab flex-wrap items-center gap-x-1 gap-y-0.5 border-b border-border px-2 py-0.5 text-xs active:cursor-grabbing"
        title="Drag to move this pane"
      >
        <span className="select-none text-muted-foreground">⠿</span>
        <span className="shrink-0 font-medium text-foreground">{index + 1}</span>
        <button
          onClick={toggleDrawing}
          className={`ml-1 shrink-0 whitespace-nowrap rounded px-1 py-0.5 ${drawing ? "bg-foreground text-background" : "text-muted-foreground hover:bg-muted hover:text-foreground"}`}
          title={
            drawing
              ? "Stop drawing, on every pane (the mouse moves nodes and pans again)"
              : "Draw on the panes with the mouse (on for every pane; ctrl/cmd+Z undoes the last stroke on the pane you're on)"
          }
        >
          ✎ Draw
        </button>
        {drawing && (
          <>
            {PEN_COLORS.slice(0, MAIN_COLORS).map((c) => (
              <Swatch key={c} color={c} on={pen === c && pane.tool === "pen"} pick={pickPen} />
            ))}
            {/* the rest of the colors, in a small card (the button shows the color in use when it's one of them) */}
            <div ref={moreRef} className="relative">
              <button
                onClick={() => setMoreOpen((o) => !o)}
                className={`flex h-3.5 w-3.5 shrink-0 items-center justify-center rounded-full border-2 ${
                  moreOn ? "border-foreground" : "border-transparent"
                }`}
                style={{ background: "conic-gradient(#dc2626, #ca8a04, #16a34a, #0891b2, #2563eb, #9333ea, #db2777, #dc2626)" }}
                title="More colors"
              >
                {moreOn && <span className="h-1.5 w-1.5 rounded-full ring-1 ring-white" style={{ background: pen }} />}
              </button>
              {moreOpen && (
                <div className="absolute left-0 top-5 z-20 grid w-max grid-cols-[repeat(5,1.25rem)] gap-1.5 rounded-md border border-border bg-card p-2 shadow-lg">
                  {PEN_COLORS.slice(MAIN_COLORS).map((c) => (
                    <Swatch key={c} color={c} on={pen === c && pane.tool === "pen"} pick={pickPen} big />
                  ))}
                </div>
              )}
            </div>
            <button
              onClick={() => set((p) => ({ ...p, tool: p.tool === "eraser" ? "pen" : "eraser" }))}
              className={`ml-0.5 whitespace-nowrap rounded px-1 py-0.5 ${erasing ? "bg-foreground text-background" : "text-muted-foreground hover:bg-muted hover:text-foreground"}`}
              title="Eraser: drag over the drawing to rub it out (the dashed circle shows how much; ctrl/cmd+Z undoes it)"
            >
              Eraser
            </button>
            <button
              onClick={(e) => onClear(pane.id, e)}
              disabled={!strokes.length}
              className={`${headBtn} whitespace-nowrap`}
              title="Erase all of the drawing on this pane (ctrl/cmd+Z brings it back)"
            >
              Erase all
            </button>
          </>
        )}
        <div className="ml-auto flex shrink-0 items-center gap-0.5">
          <div ref={gearRef} className="relative">
            <button
              onClick={() => setGearOpen((o) => !o)}
              className={`flex h-5 w-5 items-center justify-center rounded ${gearOpen ? "bg-muted text-foreground" : "text-muted-foreground hover:bg-muted hover:text-foreground"}`}
              title="This pane's settings (labels / values)"
            >
              <svg viewBox="0 0 16 16" className="h-3.5 w-3.5" fill="none" stroke="currentColor" strokeWidth={1.4}>
                <circle cx="8" cy="8" r="2.2" />
                <path d="M8 1.5v2M8 12.5v2M1.5 8h2M12.5 8h2M3.4 3.4l1.4 1.4M11.2 11.2l1.4 1.4M3.4 12.6l1.4-1.4M11.2 4.8l1.4-1.4" strokeLinecap="round" />
              </svg>
            </button>
            {gearOpen && (
              <div className="absolute right-0 top-6 z-20 flex w-max cursor-default flex-col items-start gap-2 rounded-md border border-border bg-card p-2.5 shadow-lg">
                <span className="text-[11px] font-semibold text-muted-foreground">Pane {index + 1} only</span>
                <DisplayControls displays={[pane.display]} set={setDisplay} hasValues={values.values.size > 0} scope="this pane" column />
              </div>
            )}
          </div>
          <button
            onClick={() => onDuplicate(pane.id)}
            className="flex h-5 w-5 items-center justify-center rounded text-green-600 hover:bg-green-600/10 hover:text-green-700"
            title="Duplicate: copy this pane (graph, drawing, view) right after it, to edit on its own"
          >
            {/* (drawn, not typed: a + glyph sits low in its box) */}
            <svg viewBox="0 0 12 12" className="h-3 w-3" stroke="currentColor" strokeWidth={2.2} strokeLinecap="round">
              <path d="M6 1.5v9M1.5 6h9" />
            </svg>
          </button>
          {count > 1 && (
            <button
              onClick={(e) => onRemove(pane.id, e)}
              className="flex h-5 w-5 items-center justify-center rounded text-muted-foreground hover:bg-muted hover:text-foreground"
              title="Remove this pane"
            >
              <svg viewBox="0 0 12 12" className="h-2.5 w-2.5" stroke="currentColor" strokeWidth={1.6} strokeLinecap="round">
                <path d="M2 2l8 8M10 2l-8 8" />
              </svg>
            </button>
          )}
        </div>
      </div>
      <svg
        ref={svgRef}
        viewBox={`${view.x} ${view.y} ${view.w} ${view.h}`}
        onPointerDown={onBgDown}
        onPointerMove={onMove}
        onPointerUp={onUp}
        onPointerCancel={() => (drag.current = null)}
        onPointerLeave={() => setLens(null)}
        className="min-h-0 w-full flex-1 touch-none select-none rounded-b-md"
        style={{ cursor: erasing ? "none" : drawing ? "crosshair" : "grab" }}
      >
        <defs>
          <marker id={arrowId} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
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
                    markerEnd={showArrows ? `url(#${arrowId})` : undefined}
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
                  {!txt.main.hidden && (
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
                  )}
                  {txt.main.pre && !txt.main.hidden && (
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
                  {txt.tag != null && !txt.tag.hidden && (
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
        {erasing && lens && (
          <circle
            cx={lens.x}
            cy={lens.y}
            r={lens.r}
            fill="hsl(var(--foreground) / 0.06)"
            stroke="hsl(var(--foreground) / 0.6)"
            strokeWidth={1}
            strokeDasharray="3 3"
            vectorEffect="non-scaling-stroke"
            pointerEvents="none"
          />
        )}
      </svg>
      {/* this pane's zoom: − / percent of the fitted view / + / fit */}
      <div className="pointer-events-none absolute bottom-1.5 right-1.5 flex items-center">
        <div className="pointer-events-auto flex items-center overflow-hidden rounded-md border border-border bg-card/90 text-xs text-muted-foreground shadow-sm">
          <button onClick={() => zoomBy(1 / 1.25)} className="px-1.5 py-0.5 hover:bg-muted hover:text-foreground" title="Zoom out">
            −
          </button>
          <span className="min-w-[3.2em] select-none text-center tabular-nums text-foreground" title="Zoom (100% = fitted)">
            {zoomPct}%
          </span>
          <button onClick={() => zoomBy(1.25)} className="px-1.5 py-0.5 hover:bg-muted hover:text-foreground" title="Zoom in">
            +
          </button>
          <button
            onClick={() => set((p) => ({ ...p, view: fitBox }))}
            className="flex items-center border-l border-border px-1.5 py-1 hover:bg-muted hover:text-foreground"
            title="Fit this pane to its graph and drawing"
          >
            <svg viewBox="0 0 12 12" className="h-3 w-3" fill="none" stroke="currentColor" strokeWidth={1.4} strokeLinecap="round">
              <path d="M1 4V1h3M8 1h3v3M11 8v3H8M4 11H1V8" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
});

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
        <span className="text-muted-foreground">· click a node to root</span>
      </span>
    );
  if (kind === "forest" && layout)
    return (
      <span className="flex flex-wrap items-center gap-2 text-foreground">
        {badge(`Forest of ${trees} trees`)} {counts} · roots {layout.roots.join(", ")}
        <span className="text-muted-foreground">· click a node to root</span>
      </span>
    );
  if (kind === "dag" && layout)
    return dagRoot == null ? (
      <span className="flex flex-wrap items-center gap-2 text-foreground">
        {badge("DAG")} {counts} · sources {layout.roots.join(", ")}
        <span className="text-muted-foreground" title="Rooting a node shows what it reaches">· click a node to root</span>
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
