"use client";

// Generic seg tree visualizer tab: runs code that uses a generic seg tree's debug version (Seg, LazySeg, DynamicSeg,
// LazyDynamicSeg), Python or C++, plain input or LeetCode style, in this browser tab, and steps through every node each
// operation visits, drawing the tree (each node's range, Node and pending tag) and the real array after every step.
// Python: public/segviz-harness.py swaps the debug versions' do-nothing _trace / _show for recorders. C++: compiled with
// SEG_VIZ, so _trace / _show call public/tracer-cpp/segviz.hpp. Data + layout helpers: lib/seg-viz.ts.

import { CodeArea, useStripOnPaste } from "@/components/StripDebug";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { PYODIDE_BASE, PYODIDE_LOCAL } from "@/lib/tracer";
import { COMPILE_WORKER_SOURCE, RUN_WORKER_SOURCE, crashText, instrument, lcMain } from "@/lib/cpp-tracer";
import {
  LABEL_H,
  LINE_H,
  SMALL_LINE_H,
  PAD_X,
  PAD_Y,
  rawsIn,
  type BoxLine,
  type VizNode,
  VIZ_PY_WORKER_SOURCE,
  VIZ_TREES,
  exampleInput,
  exampleUse,
  fillDebug,
  layoutTree,
  parseVizTrace,
  type VizResult,
  type VizTree,
} from "@/lib/seg-viz";

const TIMEOUT_S = 10;
type Lang = "py" | "cpp";
type Status = "idle" | "loading" | "running" | "done";

const detectLang = (code: string): Lang =>
  /^\s*#\s*include\b|\bint\s+main\s*\(|\busing\s+namespace\b|\bstd::|\bcout\s*<<|\bcin\s*>>|^\s*(public|private)\s*:|\bvector\s*<|^\s*struct\s+\w+\s*\{/m.test(code)
    ? "cpp"
    : "py";
const blobUrl = (src: string) => URL.createObjectURL(new Blob([src], { type: "text/javascript" }));
const tidyClang = (s: string) => {
  const t = s
    .replace(/a\.cpp:(\d+):(\d+):/g, "line $1:$2:")
    .replace(/\.\/_(tr|segviz|lc)\.hpp/g, "(visualizer header)")
    .trim();
  return t.length > 6000 ? t.slice(0, 6000) + "\n…" : t;
};
const range = (l: string, r: string) => `${l}...${r}`;
const btn = "rounded border border-border px-2 py-0.5 text-xs hover:bg-muted disabled:opacity-40";

export function SegTreeVisualizer() {
  const [lang, setLang] = useState<Lang>("py");
  const [tree, setTree] = useState<VizTree>("LazySeg");
  const [code, setCode] = useState("");
  const [stdin, setStdin] = useState("");
  const [tests, setTests] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [phase, setPhase] = useState("");
  const [result, setResult] = useState<VizResult | null>(null);
  const [fatal, setFatal] = useState<string | null>(null);
  const [pos, setPos] = useState(0);

  const lcMode = /^class\s+Solution\b/m.test(code);
  const strip = useStripOnPaste();
  const input = lcMode ? tests : stdin;
  const setInput = lcMode ? setTests : setStdin;

  // ---- examples: the debug version from this site, its example switched on, and code that uses it ----
  const texts = useRef(new Map<string, string>());
  const exampleId = useRef(0);
  const loadExample = useCallback(async (l: Lang, t: VizTree, lc: boolean) => {
    const id = ++exampleId.current;
    const file = `${VIZ_TREES.find((x) => x.id === t)!.file}.debug.${l}`;
    let text = texts.current.get(file);
    if (text === undefined) {
      try {
        const res = await fetch(`/range-query-templates/_generic/${file}`);
        if (!res.ok) throw new Error(String(res.status));
        text = await res.text();
        texts.current.set(file, text);
      } catch {
        text = l === "py" ? `# (couldn't load ${file})\n` : `// (couldn't load ${file})\n`;
      }
    }
    if (id !== exampleId.current) return;
    setCode(fillDebug(text, l, t).trimEnd() + "\n" + exampleUse(t, l, lc));
    if (lc) setTests(exampleInput(t, true));
    else setStdin(exampleInput(t, false));
  }, []);
  useEffect(() => {
    loadExample("py", "LazySeg", false);
  }, [loadExample]);

  // ---- running ----
  const runId = useRef(0);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const pyWorker = useRef<Worker | null>(null);
  const cppCompile = useRef<Worker | null>(null);
  const cppRun = useRef<Worker | null>(null);
  const compilerReady = useRef(false);
  const stopAll = () => {
    clearTimeout(timer.current);
    pyWorker.current?.terminate();
    pyWorker.current = null;
    cppRun.current?.terminate();
    cppRun.current = null;
  };
  useEffect(
    () => () => {
      stopAll();
      cppCompile.current?.terminate();
    },
    [],
  );

  const clearRight = () => {
    runId.current++;
    stopAll();
    setResult(null);
    setFatal(null);
    setStatus("idle");
    setPhase("");
  };

  const switchLang = (l: Lang) => {
    if (l === lang) return;
    setLang(l);
    clearRight();
    loadExample(l, tree, lcMode);
  };

  const show = (r: VizResult) => {
    setResult(r);
    setFatal(null);
    setPos(0);
    setStatus("done");
    setPhase("");
  };
  const fail = (msg: string) => {
    stopAll();
    setFatal(msg);
    setResult(null);
    setStatus("done");
    setPhase("");
  };

  const runPy = (id: number) => {
    if (!pyWorker.current) {
      const w = new Worker(blobUrl(VIZ_PY_WORKER_SOURCE));
      w.onmessage = (e) => {
        const m = e.data;
        if (m.id !== runId.current) return;
        if (m.type === "started") {
          setStatus("running");
          setPhase("Running…");
          timer.current = setTimeout(() => fail(`Stopped after ${TIMEOUT_S} s: an infinite loop, or too slow to run in the browser.`), TIMEOUT_S * 1000);
        } else if (m.type === "result") {
          clearTimeout(timer.current);
          show(JSON.parse(m.json) as VizResult);
        } else if (m.type === "fatal") fail(m.message);
      };
      w.onerror = (e) => fail(e.message || "The Python worker crashed.");
      pyWorker.current = w;
      setStatus("loading");
      setPhase("Loading Python…");
    } else {
      setStatus("running");
      setPhase("Running…");
    }
    pyWorker.current.postMessage({ id, base: PYODIDE_BASE, local: `${window.location.origin}${PYODIDE_LOCAL}`, origin: window.location.origin, code, stdin: input });
  };

  const compile = (src: string, lc: boolean) =>
    new Promise<{ wasm?: Uint8Array; stderr: string; fatal?: string }>((resolve) => {
      if (!cppCompile.current) cppCompile.current = new Worker(blobUrl(COMPILE_WORKER_SOURCE), { type: "module" });
      const w = cppCompile.current;
      const drop = () => {
        w.terminate();
        if (cppCompile.current === w) cppCompile.current = null;
      };
      w.onmessage = (e) => {
        const m = e.data;
        if (m.type === "progress") setPhase(`Loading the C++ compiler… ${m.pct}%`);
        else if (m.type === "compiled") resolve({ wasm: m.wasm, stderr: m.stderr });
        else if (m.type === "compileError") resolve({ stderr: m.stderr });
        else if (m.type === "fatal") {
          drop();
          resolve({ stderr: "", fatal: m.message });
        }
      };
      w.onerror = (e) => {
        drop();
        resolve({ stderr: "", fatal: e.message || "the compiler's worker crashed" });
      };
      w.postMessage({ id: 1, origin: window.location.origin, code: src, lc, segviz: true });
    });

  const runCpp = (id: number) => {
    let main = "";
    let lcMethod: string | null = null;
    try {
      // (only to find the LeetCode method and its arguments: nothing is traced, so the code compiles as written)
      const lc = instrument(code, "_segviz_traces_nothing_").lc;
      if (lc) {
        main = lcMain(lc, input);
        lcMethod = lc.method;
      }
    } catch (e) {
      return fail(String((e as Error).message ?? e));
    }
    setStatus(compilerReady.current ? "running" : "loading");
    setPhase(compilerReady.current ? "Compiling…" : "Loading the C++ compiler…");
    (async () => {
      const c = await compile(code + main, !!lcMethod);
      if (id !== runId.current) return;
      if (c.fatal) return fail(c.fatal);
      compilerReady.current = true;
      if (!c.wasm) return fail(tidyClang(c.stderr));
      setStatus("running");
      setPhase("Running…");
      const w = new Worker(blobUrl(RUN_WORKER_SOURCE));
      cppRun.current = w;
      let out = "", err = "", tr = "";
      const finish = (crash: string | null, stopped: string | null, ms: number) => {
        clearTimeout(timer.current);
        w.terminate();
        if (cppRun.current === w) cppRun.current = null;
        if (id !== runId.current) return;
        const p = parseVizTrace(tr);
        const error = p.thrown
          ? `It threw: ${p.thrown}`
          : stopped ?? (crash ? crashText(crash, err) : p.trees.length || p.stopped ? null : NO_TREE);
        show({ ...p, stdout: out + (err ? (out && !out.endsWith("\n") ? "\n" : "") + err : ""), error, lc: lcMethod, ms });
      };
      w.onmessage = (e) => {
        const m = e.data;
        if (m.type === "chunk") {
          out += m.out;
          err += m.err;
          tr += m.trace;
        } else if (m.type === "started")
          timer.current = setTimeout(() => finish(null, `Stopped after ${TIMEOUT_S} s: an infinite loop, or too slow. The steps so far are shown.`, TIMEOUT_S * 1000), TIMEOUT_S * 1000);
        else if (m.type === "done") finish(m.crash, null, m.ms);
      };
      w.onerror = (e) => finish(e.message || "the program's worker crashed", null, 0);
      w.postMessage({ id, wasm: c.wasm, stdin: lcMethod ? "" : input, maxOut: 200000 });
    })();
  };

  const run = () => {
    const id = ++runId.current;
    stopAll();
    setFatal(null);
    if (lang === "cpp") runCpp(id);
    else runPy(id);
  };

  // ---- stepping ----
  const events = useMemo(() => result?.events ?? [], [result]);
  // each operation: its steps, then the event when it finished
  const ops = useMemo(() => {
    const out: { start: number; end: number }[] = [];
    let start = 0;
    events.forEach((e, i) => {
      if (e.k === "o") {
        out.push({ start, end: i });
        start = i + 1;
      }
    });
    if (start < events.length) out.push({ start, end: events.length - 1 }); // (stopped in the middle of one)
    return out;
  }, [events]);
  const at = Math.min(pos, Math.max(events.length - 1, 0));
  const ev = events[at] ?? null;
  const opIdx = ops.findIndex((o) => at >= o.start && at <= o.end);
  const op = ops[opIdx] ?? null;
  const pic = ev && result ? result.snaps[ev.s] : null;
  const manyTrees = (result?.trees.length ?? 0) > 1;
  const treeName = (t: number) => {
    const tr = result?.trees.find((x) => x.id === t);
    return tr ? (manyTrees ? `${tr.name} #${t + 1}` : tr.name) : "";
  };
  // the brute-force check, at an operation's last step: which nodes differ from the plain copy of the array
  const chk = op && at === op.end ? events[op.end]?.chk : undefined;
  const badWant = useMemo(() => new Map((chk?.bad ?? []).map(([id, want]) => [id, want])), [chk]);
  // each node shows the array elements it covers (on by default: debug-sized trees are small)
  const [showElems, setShowElems] = useState(true);
  const lazyTree = !!ev && treeName(ev.t).includes("Lazy");
  const dynTree = !!ev && treeName(ev.t).includes("Dynamic");
  // what each box says: nodeI, node, lazy tag (lazy trees), the raw array values it covers
  const linesOf = useCallback(
    (node: VizNode | null, tl: string, tr: string): BoxLine[] => {
      const lines: BoxLine[] = [];
      if (node) {
        lines.push({ label: "nodeI=" + node[0], text: "", tone: "muted" });
        lines.push({ label: "", text: node[3] }); // the Node as nodeStr writes it
        // (a leaf never holds a tag: a tag is a note for the children, so one reaching a leaf is applied to it at once)
        if (lazyTree) lines.push({ label: "tag:", text: (tl !== tr && node[4]) || "none", tone: tl !== tr && node[4] !== null ? "tag" : "muted" });
        const want = badWant.get(node[0]);
        if (want !== undefined) lines.push({ label: "should be:", text: want, tone: "bad" });
      }
      // only for the plain 4n Seg: lazy trees keep no raw value after a range update, and a dynamic tree's array is
      // mostly never set
      if (showElems && !lazyTree && !dynTree && result && ev && pic) {
        const vals = rawsIn(result.raws, ev.t, at, pic, tl, tr, dynTree);
        const nodesIn = pic.elems.filter((e) => vals.length && inRange(e, tl, tr));
        const shown = vals.map((v) => v ?? "?");
        // (small text, no label; at most 16 values, the rest counted)
        const MAX_VALUES = 16;
        let text = shown.slice(0, MAX_VALUES).join(" ");
        if (shown.length > MAX_VALUES) text += ` … +${shown.length - MAX_VALUES} more`;
        const hover = vals.some((v) => v === null)
          ? "? = changed by a range update (the tree keeps no raw values). Their Nodes:\n" +
            nodesIn.map(([l, r, t], i) => (vals[i] === null ? `${range(l, r)} ${t}` : "")).filter(Boolean).join("\n")
          : undefined;
        lines.push({ label: "", text, small: true, hover });
      }
      return lines;
    },
    [lazyTree, dynTree, showElems, result, ev, pic, at, badWant],
  );
  const layout = useMemo(() => (pic ? layoutTree(pic, linesOf) : null), [pic, linesOf]);

  // what this operation has changed so far (against the tree just before it started), and the nodes it has visited
  // pieces: the nodes found fully inside the range so far (a query's or update's decomposition), left to right
  const { changed, visited, pieces } = useMemo(() => {
    const changed = new Set<number>(), visited = new Set<number>();
    const pieces: { n: number; l: string; r: string }[] = [];
    if (!ev || !result || !op) return { changed, visited, pieces };
    for (let i = op.start; i <= at; i++) {
      const e = events[i];
      if (e.k !== "s" || e.t !== ev.t) continue;
      visited.add(e.n);
      if (e.w.startsWith("fully inside") && !pieces.some((p) => p.n === e.n)) pieces.push({ n: e.n, l: e.l, r: e.r });
    }
    let prev = op.start - 1;
    while (prev >= 0 && events[prev].t !== ev.t) prev--; // (nothing before it, like the build: nothing to compare)
    if (prev >= 0 && events[prev].s !== ev.s) {
      const before = new Map(result.snaps[events[prev].s].nodes.map((nd) => [nd[0], nd]));
      for (const nd of result.snaps[ev.s].nodes) {
        const b = before.get(nd[0]);
        if (!b || b[3] !== nd[3] || b[4] !== nd[4]) changed.add(nd[0]);
      }
    }
    return { changed, visited, pieces };
  }, [ev, result, op, at, events]);
  const pieceIds = useMemo(() => new Set(pieces.map((p) => p.n)), [pieces]);

  const go = useCallback((i: number) => setPos(Math.max(0, Math.min(i, events.length - 1))), [events.length]);
  // a step back / forward, never out of this operation (op ▶▶ / Shift + → moves on)
  const stepIn = useCallback(
    (d: 1 | -1) => {
      if (op) go(Math.max(op.start, Math.min(at + d, op.end)));
    },
    [op, at, go],
  );
  // the operation before / after, at its last step (the whole breakdown at once; ⏮ first goes back to its start)
  const goOp = useCallback(
    (d: 1 | -1) => {
      const k = opIdx + d;
      if (opIdx >= 0 && k >= 0 && k < ops.length) go(ops[k].end);
    },
    [ops, opIdx, go],
  );
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement | null;
      if (t?.closest?.("textarea, input, select") || !events.length) return;
      if (e.key === "ArrowRight") {
        if (e.shiftKey) goOp(1);
        else stepIn(1);
      } else if (e.key === "ArrowLeft") {
        if (e.shiftKey) goOp(-1);
        else stepIn(-1);
      } else if (e.key === "Home" && op) go(op.start);
      else if (e.key === "End" && op) go(op.end);
      else return;
      e.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [events.length, go, goOp, stepIn, op]);

  // keep the node being visited in view
  const box = useRef<HTMLDivElement | null>(null);
  // zoom: buttons, Ctrl / Cmd + scroll (or a trackpad pinch); Fit: the zoom that shows the whole tree in the box
  const [zoom, setZoom] = useState(1);
  const zoomBy = useCallback((f: number) => setZoom((z) => Math.min(3, Math.max(0.15, z * f))), []);
  const [boxSize, setBoxSize] = useState({ w: 0, h: 0 });
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setBoxSize({ w: el.clientWidth - 24, h: window.innerHeight * 0.62 - 24 }));
    ro.observe(el);
    return () => ro.disconnect();
  }, [result]);
  const fitScale = layout && boxSize.w > 0 ? Math.min(2, boxSize.w / layout.width, boxSize.h / layout.height) : 1;
  // fitted again for each new run and each operation clicked in the list (once that picture is laid out)
  const [fitReq, setFitReq] = useState(0);
  const fittedFor = useRef<[VizResult | null, number]>([null, -1]);
  useEffect(() => {
    if (!result || !layout || boxSize.w <= 0) return;
    if (fittedFor.current[0] === result && fittedFor.current[1] === fitReq) return;
    fittedFor.current = [result, fitReq];
    setZoom(fitScale);
  }, [result, layout, boxSize.w, fitScale, fitReq]);
  const scale = zoom;
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const onWheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      zoomBy(Math.exp(-e.deltaY * 0.01));
    };
    el.addEventListener("wheel", onWheel, { passive: false });
    return () => el.removeEventListener("wheel", onWheel);
  }, [result, zoomBy]);
  useEffect(() => {
    if (!ev || ev.k !== "s") return;
    box.current?.querySelector<HTMLElement>(`[data-node="${ev.n}"]`)?.scrollIntoView({ block: "nearest", inline: "nearest" });
  }, [ev]);

  const busy = status === "loading" || status === "running";

  return (
    <div className="flex flex-col gap-4 lg:flex-row">
      {/* ---- left: code + input ---- */}
      <div className="flex w-full shrink-0 flex-col gap-3 lg:w-[460px]">
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm font-semibold text-foreground">{lang === "cpp" ? "C++ code" : "Python code"}</span>
          <div className="ml-auto flex overflow-hidden rounded-md border border-border text-xs" title="Pasting code sets this from what the code looks like">
            {(["py", "cpp"] as const).map((l) => (
              <button
                key={l}
                onClick={() => switchLang(l)}
                className={`px-2.5 py-1 ${lang === l ? "bg-[hsl(var(--primary))] text-white" : "hover:bg-muted"}`}
              >
                {l === "cpp" ? "C++" : "Python"}
              </button>
            ))}
          </div>
        </div>
        {/* the mode comes from the code (a class Solution is LeetCode mode); picking one loads that mode's example */}
        <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
          <span>Mode</span>
          <div className="flex overflow-hidden rounded-md border border-border" title="Set by your code: a class Solution runs in LeetCode mode">
            {([false, true] as const).map((lc) => (
              <button
                key={String(lc)}
                onClick={() => {
                  if (lc === lcMode) return;
                  clearRight();
                  loadExample(lang, tree, lc);
                }}
                className={`px-2.5 py-1 ${lcMode === lc ? "bg-[hsl(var(--primary))] text-white" : "text-foreground hover:bg-muted"}`}
              >
                {lc ? "LeetCode (class Solution)" : "Plain (reads input)"}
              </button>
            ))}
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
          <span>Example with the</span>
          <select
            value={tree}
            onChange={(e) => {
              // picking a tree loads its example (same language and mode) and clears the right side
              const t = e.target.value as VizTree;
              setTree(t);
              clearRight();
              loadExample(lang, t, lcMode);
            }}
            className="rounded border border-border bg-background px-1.5 py-0.5 text-xs text-foreground"
          >
            {VIZ_TREES.map((t) => (
              <option key={t.id} value={t.id}>
                {t.label}
              </option>
            ))}
          </select>
          <button
            onClick={() => {
              clearRight();
              loadExample(lang, tree, lcMode);
            }}
            className="underline hover:text-foreground"
            title="Replace the code box with this tree's debug version (its example filled in) and code that uses it, in the mode picked above"
          >
            load example
          </button>
        </div>
        <CodeArea
          value={code}
          onChange={setCode}
          onPaste={(e) => {
            const ta = e.currentTarget;
            const pasted = e.clipboardData.getData("text");
            const next = code.slice(0, ta.selectionStart) + pasted + code.slice(ta.selectionEnd);
            const l = pasted.trim() ? detectLang(next) : lang;
            if (pasted.trim()) setLang(l);
            strip.paste(e, code, setCode, l, /^class\s+Solution\b/m.test(next));
          }}
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
              e.preventDefault();
              run();
              return;
            }
            if (e.key !== "Tab" || e.shiftKey) return;
            e.preventDefault();
            const ta = e.currentTarget;
            const s = ta.selectionStart;
            const next = code.slice(0, s) + "    " + code.slice(ta.selectionEnd);
            setCode(next);
            requestAnimationFrame(() => ta.setSelectionRange(s + 4, s + 4));
          }}
        />
        {strip.checks(lang, lcMode)}
        <label className="flex flex-col gap-1 text-sm font-semibold text-foreground">
          {lcMode ? (
            <>
              Test cases <span className="font-normal text-muted-foreground">(like the problem&apos;s examples: name = value, cases separated by a blank line)</span>
            </>
          ) : (
            <>
              Input{" "}
              <span className="font-normal text-muted-foreground">
                (multiple test cases work, sort of: there&apos;s no way to see where one ends, so each seg tree your code builds gets its
                own number, &quot;LazySeg #1&quot;, &quot;LazySeg #2&quot;, … in Operations)
              </span>
            </>
          )}
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            spellCheck={false}
            className="h-28 w-full resize-y rounded-md border border-border bg-background p-2 font-mono text-xs font-normal text-foreground"
          />
        </label>
        <div className="flex items-center gap-3">
          <button
            onClick={run}
            className="rounded-md bg-[hsl(var(--primary))] px-4 py-1.5 text-sm font-semibold text-white hover:opacity-90"
            title="Run (Cmd/Ctrl + Enter in the code box)"
          >
            Run
          </button>
          {busy && (
            <span className="flex items-center gap-2 text-xs text-muted-foreground">
              <span className="inline-block h-3 w-3 animate-spin rounded-full border-2 border-muted-foreground border-t-transparent" />
              {phase}
            </span>
          )}
          {result && !busy && <span className="text-xs text-muted-foreground">ran in {result.ms} ms</span>}
        </div>
      </div>

      {/* ---- right: the tree ---- */}
      <div className="flex min-w-0 flex-1 flex-col gap-3">
        {fatal && <pre className="whitespace-pre-wrap rounded-md border border-red-300 bg-red-50 p-3 text-xs text-red-800">{fatal}</pre>}
        {result?.error && <pre className="whitespace-pre-wrap rounded-md border border-red-300 bg-red-50 p-3 text-xs text-red-800">{result.error}</pre>}
        {result?.stopped && <p className="rounded-md border border-amber-300 bg-amber-50 p-2 text-xs text-amber-900">{result.stopped}</p>}
        {!result && !fatal && (
          <p className="rounded-md border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
            Run to see visualization
          </p>
        )}
        {result && events.length > 0 && ev && pic && layout && (
          <div className="flex min-w-0 flex-col gap-3 xl:flex-row">
            {/* operations */}
            <div className="flex max-h-[70vh] w-full shrink-0 flex-col overflow-y-auto rounded-md border border-border xl:w-[250px]">
              <p
                className="sticky top-0 border-b border-border bg-background px-2 py-1 text-xs font-semibold text-foreground"
                title="Python: classes named Seg / LazySeg / DynamicSeg / LazyDynamicSeg get their _trace / _show swapped for recorders. C++: the debug version calls the visualizer inside #ifdef SEG_VIZ. Keep the class, method and field names as they are."
              >
                Operations{" "}
                <span className="font-normal text-muted-foreground">(found automatically: the debug version reports each one)</span>
              </p>
              {dynTree && (
                <p className="border-b border-border px-2 py-1 text-[11px] text-muted-foreground">
                  Nodes are only created if they must be created
                  {lazyTree
                    ? ", or when a tag is pushed down to a child that didn't exist yet. A tag is only pushed when an operation has to go below its node (a node fully inside the range keeps its tag)"
                    : ""}
                  .
                </p>
              )}
              {ops.map((o, k) => {
                const end = events[o.end];
                // a heading where the test case (LeetCode) or the tree (several trees) changes, instead of a label on every row
                const prev = k ? events[ops[k - 1].end] : null;
                const caseHead = result.lc && (!prev || prev.c !== end.c);
                const treeHead = manyTrees && (!prev || prev.t !== end.t);
                const head = [caseHead ? `test case ${end.c + 1}` : "", treeHead ? treeName(end.t) : ""].filter(Boolean).join(" · ");
                return (
                  <div key={k}>
                    {head && <p className="bg-muted px-2 py-0.5 text-[11px] font-semibold text-muted-foreground">{head}</p>}
                    <button
                      onClick={() => {
                        go(o.end);
                        setFitReq((k) => k + 1);
                      }}
                      className={`block w-full border-b border-border px-2 py-1 text-left font-mono text-[11px] ${k === opIdx ? "bg-[hsl(var(--primary))]/10 text-foreground" : "text-muted-foreground hover:bg-muted"}`}
                      title={end.k === "o" ? end.w : "stopped during this operation"}
                    >
                      {end.k === "o" ? end.w : "(stopped)"}
                    </button>
                  </div>
                );
              })}
            </div>

            <div className="flex min-w-0 flex-1 flex-col gap-2">
              {/* controls: the slider covers this operation's steps (its last step is when it finished) */}
              <div className="flex flex-wrap items-center gap-1.5">
                <button className={btn} onClick={() => goOp(-1)} disabled={opIdx <= 0} title="The operation before (Shift + ←)">
                  ◀◀ op
                </button>
                <span className="mx-1 h-4 w-px bg-border" />
                <button className={btn} onClick={() => op && go(op.start)} disabled={!op || at === op.start} title="This operation's first step (Home)">
                  ⏮ first
                </button>
                <button className={btn} onClick={() => stepIn(-1)} disabled={!op || at <= op.start} title="← (stays in this operation)">
                  ◀ step
                </button>
                <input
                  type="range"
                  min={op?.start ?? 0}
                  max={op?.end ?? 0}
                  value={at}
                  onChange={(e) => go(+e.target.value)}
                  disabled={!op || op.start === op.end}
                  className="mx-1 min-w-[120px] flex-1"
                  aria-label="Step in this operation"
                />
                <button className={btn} onClick={() => stepIn(1)} disabled={!op || at >= op.end} title="→ (stays in this operation)">
                  step ▶
                </button>
                <button className={btn} onClick={() => op && go(op.end)} disabled={!op || at === op.end} title="This operation's last step (End)">
                  last ⏭
                </button>
                <span className="mx-1 h-4 w-px bg-border" />
                <button className={btn} onClick={() => goOp(1)} disabled={opIdx >= ops.length - 1} title="The next operation (Shift + →)">
                  op ▶▶
                </button>
                <span className="ml-1 text-xs tabular-nums text-muted-foreground">
                  step {op ? at - op.start + 1 : 0} / {op ? op.end - op.start + 1 : 0} of operation {opIdx + 1} / {ops.length}
                </span>
              </div>
              <p className="rounded-md bg-muted px-3 py-2 font-mono text-xs text-foreground">
                {manyTrees && <span className="mr-2 font-sans font-semibold">{treeName(ev.t)}</span>}
                {result.lc && <span className="mr-2 font-sans text-muted-foreground">test case {ev.c + 1}</span>}
                {ev.k === "s" ? (
                  <>
                    <span className="font-semibold">node {range(ev.l, ev.r)}</span>: {ev.w}
                  </>
                ) : (
                  <>
                    <span className="font-semibold">done</span>: {ev.w}
                  </>
                )}
              </p>

              {/* the brute-force check: silent when everything matches */}
              {chk && (chk.err || chk.bad.length > 0 || (chk.q && chk.q[0] !== chk.q[1])) && (
                <p className="-mt-1 text-xs text-red-600">
                  {chk.err
                    ? `Check stopped: ${chk.err}`
                    : chk.bad.length
                      ? `✗ ${chk.bad.length >= 8 ? "8+" : chk.bad.length} nodes are wrong (red)`
                      : ""}
                  {!chk.err && chk.q && chk.q[0] !== chk.q[1] ? `${chk.bad.length ? "; " : "✗ "}answer should be ${chk.q[0]}` : ""}
                </p>
              )}

              {/* zoom */}
              <div className="-mb-1 flex items-center justify-end gap-1">
                <button className={btn} onClick={() => zoomBy(1 / 1.1)} title="Zoom out (Ctrl / Cmd + scroll)">
                  −
                </button>
                <button className={`${btn} w-14 tabular-nums`} onClick={() => setZoom(1)} title="Back to 100%">
                  {Math.round(zoom * 100)}%
                </button>
                <button className={btn} onClick={() => zoomBy(1.1)} title="Zoom in (Ctrl / Cmd + scroll)">
                  +
                </button>
                <button className={btn} onClick={() => setZoom(fitScale)} title="Zoom so the whole tree fits the box">
                  Fit
                </button>
              </div>

              {/* the tree */}
              <div ref={box} className="h-[62vh] overflow-auto rounded-md border border-border p-3">
                <div style={{ width: layout.width * scale, height: layout.height * scale }}>
                <div className="relative" style={{ width: layout.width, height: layout.height, transform: `scale(${scale})`, transformOrigin: "0 0" }}>
                  <svg className="pointer-events-none absolute inset-0" width={layout.width} height={layout.height}>
                    {layout.placed.map((p, i) =>
                      p.parent === null ? null : (
                        <line
                          key={i}
                          x1={layout.placed[p.parent].x + layout.placed[p.parent].w / 2}
                          y1={layout.placed[p.parent].y + layout.placed[p.parent].h}
                          x2={p.x + p.w / 2}
                          y2={p.y - LABEL_H}
                          className={p.node ? "stroke-border" : "stroke-border opacity-60"}
                          strokeDasharray={p.node ? undefined : "3 3"}
                          strokeWidth={1.5}
                        />
                      ),
                    )}
                  </svg>
                  {layout.placed.map((p, i) => {
                    if (!p.node) return null;
                    const id = p.node[0];
                    const current = ev.k === "s" && ev.n === id;
                    const seen = visited.has(id);
                    const piece = pieceIds.has(id);
                    const diff = changed.has(id);
                    return (
                      <div key={i}>
                      <RangeLabel p={p} />
                      <div
                        data-node={id}
                        className={`absolute rounded-md border ${
                          // two separate signals: the border says visiting now (ring) / a piece of the range (thick indigo);
                          // the fill says changed by this op (yellow), else visiting / visited earlier (blue). They combine freely.
                          `${
                            current
                              ? "border-[hsl(var(--primary))] ring-2 ring-[hsl(var(--primary))] "
                              : badWant.has(id)
                                ? "border-red-500 ring-1 ring-red-500 "
                                : piece
                                ? "border-indigo-500 ring-1 ring-indigo-500 "
                                : diff
                                  ? "border-amber-300 "
                                  : seen
                                    ? "border-sky-300 "
                                    : "border-border "
                          }${
                            diff
                              ? "bg-amber-100"
                              : current
                                  ? "bg-[hsl(var(--primary))]/15"
                                  : seen
                                    ? "bg-sky-50"
                                    : "bg-background"
                          }`
                        }`}
                        style={{ left: p.x, top: p.y, width: p.w, height: p.h, padding: `${PAD_Y}px ${PAD_X}px` }}
                      >
                        <Lines lines={p.lines} />
                      </div>
                      </div>
                    );
                  })}
                </div>
                </div>
              </div>
              <div className="flex flex-wrap gap-3 text-[11px] text-muted-foreground">
                {!lazyTree && !dynTree && (
                  <label className="flex items-center gap-1 font-medium text-foreground">
                    <input type="checkbox" checked={showElems} onChange={(e) => setShowElems(e.target.checked)} />
                    show each node&apos;s array values
                  </label>
                )}
                <span className="text-foreground">Border:</span>
                <span><span className="mr-1 inline-block h-2.5 w-2.5 rounded-sm border-2 border-[hsl(var(--primary))] bg-background align-middle" />visiting now</span>
                <span><span className="mr-1 inline-block h-2.5 w-2.5 rounded-sm border-2 border-indigo-500 bg-background align-middle" />range decomposition</span>
                <span className="ml-2 text-foreground">Fill:</span>
                <span><span className="mr-1 inline-block h-2.5 w-2.5 rounded-sm border border-amber-300 bg-amber-100 align-middle" />changed by this operation so far (its Node or tag)</span>
                <span><span className="mr-1 inline-block h-2.5 w-2.5 rounded-sm border border-sky-300 bg-sky-50 align-middle" />visited earlier in this operation</span>
                {lazyTree && (
                  <span>
                    <span className="font-mono font-semibold text-foreground">tag</span>: waiting to be pushed to children
                  </span>
                )}
              </div>

            </div>
          </div>
        )}
        {result && result.cases.length > 0 && (
          <div>
            <p className="mb-1 text-xs font-semibold text-foreground">
              Test case answers <span className="font-normal text-muted-foreground">(what the Solution method returned)</span>
            </p>
            <div className="flex flex-col gap-1.5">
              {result.cases.map((c, i) => (
                <div key={i} className="rounded-md border border-border px-2 py-1.5 font-mono text-[11px]">
                  <p className="font-sans text-[11px] font-semibold text-muted-foreground">Test case {i + 1}</p>
                  <p className="break-all text-muted-foreground">{c.call}</p>
                  <p className="break-all text-foreground">→ {c.result ?? "(didn't finish)"}</p>
                </div>
              ))}
            </div>
          </div>
        )}
        {result && result.stdout && (
          <div>
            <p className="mb-1 text-xs font-semibold text-foreground">
              Printed output
            </p>
            <pre className="max-h-48 overflow-auto whitespace-pre-wrap rounded-md border border-border p-2 font-mono text-[11px] text-foreground">{result.stdout}</pre>
          </div>
        )}
      </div>
    </div>
  );
}

const NO_TREE =
  "No seg tree to show: the code has to use one of the generic seg trees' debug versions (Seg, LazySeg, DynamicSeg or " +
  "LazyDynamicSeg from a .debug file), and run an operation on it.";

// [tl, tr], just above its box
function RangeLabel({ p }: { p: { x: number; y: number; w: number; tl: string; tr: string } }) {
  return (
    <span
      className="absolute truncate text-center font-mono text-[9px] text-muted-foreground"
      style={{ left: p.x, top: p.y - LABEL_H, width: p.w, height: LABEL_H, lineHeight: `${LABEL_H - 2}px` }}
    >
      {range(p.tl, p.tr)}
    </span>
  );
}

// a box's labeled lines; they wrap (the layout made the box tall enough), never cut off
function Lines({ lines }: { lines: BoxLine[] }) {
  return (
    <>
      {lines.map((l, i) =>
        l.small ? (
          // the raw array values: small, under a thin line
          <p
            key={i}
            className="mt-[2px] whitespace-pre-wrap [overflow-wrap:anywhere] border-t border-border pt-px text-center font-mono text-[8px] text-foreground/80"
            style={{ lineHeight: `${SMALL_LINE_H}px` }}
            title={l.hover}
          >
            {l.text}
          </p>
        ) : (
          <p key={i} className="whitespace-pre-wrap [overflow-wrap:anywhere] font-mono text-[9px]" style={{ lineHeight: `${LINE_H}px` }}>
            <span className="text-muted-foreground">{l.label}</span>
            {l.text && (
              <span className={l.tone === "bad" ? " text-red-600" : l.tone === "tag" ? " font-semibold text-foreground" : l.tone === "muted" ? " text-muted-foreground" : " text-foreground/80"}>
                {(l.label ? " " : "") + l.text}
              </span>
            )}
          </p>
        ),
      )}
    </>
  );
}

const inRange = ([l, r]: [string, string, string], tl: string, tr: string) => {
  try {
    return BigInt(l) >= BigInt(tl) && BigInt(r) <= BigInt(tr);
  } catch {
    return false;
  }
};
