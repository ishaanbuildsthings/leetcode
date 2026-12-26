"use client";

// Tracer tab: runs the user's Python in the browser (Pyodide, in a Web Worker), wraps the recursive functions, and
// shows every distinct state once with its answer and the states it called: as a table or a dependency graph. Meant for finding the first wrong DP state quickly.
// Nothing is uploaded: the code runs in this tab. Data + layout helpers: lib/tracer.ts; Python side:
// public/tracer-harness.py.

import { useEffect, useMemo, useRef, useState } from "react";
import {
  NODE_H,
  PYODIDE_BASE,
  WORKER_SOURCE,
  answerText,
  buildGroups,
  compareParts,
  isBad,
  layoutStates,
  stateLabel,
  valueLabel,
  type Group,
  type State,
  type TraceResult,
} from "@/lib/tracer";

const STORE_KEY = "recursion-tracer-v2";
const MAX_CALLS = 5000; // calls recorded; the code keeps running past it
const MAX_GRAPH_STATES = 1500;
const TIMEOUT_S = 10;

const SAMPLE_CODE = `from functools import cache

def solve():
    n, k = map(int, input().split())
    a = list(map(int, input().split()))

    @cache
    def ways(i, left):
        # number of ways to pick items from a[i:] that sum to left
        if left == 0:
            return 1
        if i == n or left < 0:
            return 0
        return ways(i + 1, left - a[i]) + ways(i + 1, left)

    print(ways(0, k))

solve()
`;
const SAMPLE_INPUT = "4 5\n1 2 3 2\n";

type View = { x: number; y: number; w: number; h: number };
type Status = "idle" | "loading" | "running" | "done";
type Tab = "table" | "graph";
type Sort = "deps" | "start" | "args";
// File System Access API (Chrome/Edge); not in TypeScript's DOM types yet
type FileHandle = {
  name: string;
  getFile(): Promise<File>;
  queryPermission(o: { mode: "read" }): Promise<string>;
  requestPermission(o: { mode: "read" }): Promise<string>;
};

// ---- IndexedDB: keeps the linked file's handle across reloads (localStorage can't hold it) ----
function idb(): Promise<IDBDatabase> {
  return new Promise((res, rej) => {
    const r = indexedDB.open("recursion-tracer", 1);
    r.onupgradeneeded = () => r.result.createObjectStore("kv");
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
async function idbDo(mode: IDBTransactionMode, f: (s: IDBObjectStore) => IDBRequest) {
  const db = await idb();
  return new Promise<unknown>((res, rej) => {
    const req = f(db.transaction("kv", mode).objectStore("kv"));
    req.onsuccess = () => res(req.result);
    req.onerror = () => rej(req.error);
  });
}

// hover text for a red state
const redWhy = (s: State) =>
  s.err
    ? "Red: this call raised an error."
    : s.values.length > 1
      ? "Red: called more than once with these arguments and returned different answers, so the answer depends on something that isn't an argument (a global, a list being changed, a missing state dimension)."
      : undefined;

const btn = "rounded border border-border px-2 py-0.5 text-xs hover:bg-muted";

export function RecursionTracer() {
  const [code, setCode] = useState(SAMPLE_CODE);
  const [stdin, setStdin] = useState(SAMPLE_INPUT);
  const [fns, setFns] = useState("");
  const [loaded, setLoaded] = useState(false);

  const [status, setStatus] = useState<Status>("idle");
  const [result, setResult] = useState<TraceResult | null>(null);
  const [fatal, setFatal] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("table");
  const [groupIdx, setGroupIdx] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const [sort, setSort] = useState<Sort>("start"); // call order
  const [showCalls, setShowCalls] = useState(true);

  const [linked, setLinked] = useState<FileHandle | null>(null);
  const [reconnect, setReconnect] = useState<FileHandle | null>(null);
  const [autoRun, setAutoRun] = useState(true);
  const [fileNote, setFileNote] = useState<string | null>(null);
  const [canLink, setCanLink] = useState(false); // set after mount, so server and client HTML match

  const lcMode = /^class\s+Solution\b/m.test(code);

  // ---- persistence ----
  useEffect(() => {
    try {
      const s = JSON.parse(localStorage.getItem(STORE_KEY) ?? "null");
      if (s) {
        setCode(s.code ?? SAMPLE_CODE);
        setStdin(s.stdin ?? "");
        setFns(s.fns ?? "");
        setAutoRun(s.autoRun ?? true);
      }
    } catch {}
    setLoaded(true);
    setCanLink("showOpenFilePicker" in window);
    idbDo("readonly", (st) => st.get("file"))
      .then(async (h) => {
        const handle = h as FileHandle | undefined;
        if (!handle) return;
        if ((await handle.queryPermission({ mode: "read" })) === "granted") setLinked(handle);
        else setReconnect(handle);
      })
      .catch(() => {});
  }, []);
  useEffect(() => {
    if (loaded) localStorage.setItem(STORE_KEY, JSON.stringify({ code, stdin, fns, autoRun }));
  }, [loaded, code, stdin, fns, autoRun]);

  // ---- running (a Web Worker, so an infinite loop can be killed) ----
  const latest = useRef({ code, stdin, fns });
  const workerRef = useRef<Worker | null>(null);
  const runId = useRef(0);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const statusRef = useRef(status);

  const killWorker = () => {
    workerRef.current?.terminate();
    workerRef.current = null;
    clearTimeout(timer.current);
  };
  useEffect(() => killWorker, []);

  const fail = (msg: string) => {
    killWorker();
    setFatal(msg);
    setResult(null);
    setStatus("done");
  };

  const run = () => {
    if (statusRef.current === "running") killWorker(); // a previous run is still going: start over
    if (!workerRef.current) {
      const url = URL.createObjectURL(new Blob([WORKER_SOURCE], { type: "text/javascript" }));
      const w = new Worker(url);
      w.onmessage = (e) => {
        const m = e.data;
        if (m.id !== runId.current) return;
        if (m.type === "started") {
          setStatus("running");
          timer.current = setTimeout(
            () => fail(`Stopped after ${TIMEOUT_S} s: an infinite loop, or too slow to run in the browser.`),
            TIMEOUT_S * 1000,
          );
        } else if (m.type === "result") {
          clearTimeout(timer.current);
          setResult(JSON.parse(m.json) as TraceResult);
          setFatal(null);
          setSelected(null);
          setGroupIdx(0);
          setStatus("done");
        } else if (m.type === "fatal") fail(m.message);
      };
      w.onerror = (e) => fail(e.message || "The Python worker crashed.");
      workerRef.current = w;
      setStatus("loading");
    } else setStatus("running");
    const id = ++runId.current;
    const l = latest.current;
    workerRef.current.postMessage({
      id,
      base: PYODIDE_BASE,
      harnessUrl: `${window.location.origin}/tracer-harness.py`,
      code: l.code,
      stdin: l.stdin,
      fns: l.fns,
      maxCalls: MAX_CALLS,
    });
  };
  const runRef = useRef(run);

  // ---- linked file: re-read every second, rerun when it changes ----
  const autoRunRef = useRef(autoRun);
  useEffect(() => {
    if (!linked) return;
    let last = -1;
    let alive = true;
    const tick = async () => {
      try {
        const f = await linked.getFile();
        if (!alive || f.lastModified === last) return;
        const first = last === -1;
        last = f.lastModified;
        const text = await f.text();
        setCode(text);
        latest.current.code = text;
        if (first || autoRunRef.current) runRef.current();
      } catch {
        setLinked(null);
        setFileNote("Lost access to the file. Link it again.");
      }
    };
    tick();
    const t = setInterval(tick, 1000);
    return () => {
      alive = false;
      clearInterval(t);
    };
  }, [linked]);

  const linkFile = async () => {
    try {
      const [h] = await (window as unknown as { showOpenFilePicker: (o: object) => Promise<FileHandle[]> }).showOpenFilePicker({
        types: [{ description: "Python", accept: { "text/x-python": [".py"] } }],
      });
      setFileNote(null);
      setReconnect(null);
      setLinked(h);
      idbDo("readwrite", (st) => st.put(h, "file")).catch(() => {});
    } catch {} // picker cancelled
  };
  const unlink = () => {
    setLinked(null);
    setReconnect(null);
    idbDo("readwrite", (st) => st.delete("file")).catch(() => {});
  };
  const doReconnect = async () => {
    if (reconnect && (await reconnect.requestPermission({ mode: "read" })) === "granted") {
      setLinked(reconnect);
      setReconnect(null);
    }
  };

  // ---- derived ----
  const groups = useMemo(() => (result ? buildGroups(result.calls, !!result.lc) : []), [result]);
  const group: Group | null = groups[Math.min(groupIdx, groups.length - 1)] ?? null;
  const bad = useMemo(() => {
    let raised = 0, mixed = 0;
    for (const k of group?.order ?? []) {
      const st = group!.states.get(k)!;
      if (st.err) raised++;
      else if (st.values.length > 1) mixed++;
    }
    return { raised, mixed };
  }, [group]);
  const sel = selected && group ? group.states.get(selected) ?? null : null;


  const rows = useMemo(() => {
    if (!group) return [];
    let list = group.order.map((k) => group.states.get(k)!);
    if (sort === "args") list = [...list].sort((x, y) => (x.fn < y.fn ? -1 : x.fn > y.fn ? 1 : compareParts(x.parts, y.parts)));
    else if (sort === "deps") list = [...list].sort((x, y) => (x.firstEnd < 0 ? 1e15 : x.firstEnd) - (y.firstEnd < 0 ? 1e15 : y.firstEnd));
    return list;
  }, [group, sort]);

  const graph = useMemo(
    () => (group && tab === "graph" && group.order.length <= MAX_GRAPH_STATES ? layoutStates(group) : null),
    [group, tab],
  );

  // ---- graph view: fit, pan, zoom ----
  const svgRef = useRef<SVGSVGElement>(null);
  const [box, setBox] = useState({ w: 900, h: 560 });
  const fitAll = useMemo<View>(
    () => ({ x: 0, y: 0, w: Math.max(graph?.width ?? 300, 300), h: Math.max(graph?.height ?? 160, 160) }),
    [graph],
  );
  // fit everything if that keeps the text readable (at least 65% size); else actual size, starting top-left
  const fit = useMemo<View>(() => {
    const scale = Math.min(box.w / fitAll.w, box.h / fitAll.h);
    return scale >= 0.65 ? fitAll : { x: 0, y: 0, w: box.w, h: box.h };
  }, [fitAll, box]);
  const [view, setView] = useState<View>(fit);
  const [fitted, setFitted] = useState(fit);
  if (fitted !== fit) {
    setFitted(fit);
    setView(fit);
  }
  const viewRef = useRef(view);
  const drag = useRef<{ sx: number; sy: number; view: View; moved: boolean; target: string | null } | null>(null);

  // keep the refs that callbacks and timers read in sync with the latest render
  useEffect(() => {
    latest.current = { code, stdin, fns };
    statusRef.current = status;
    runRef.current = run;
    autoRunRef.current = autoRun;
    viewRef.current = view;
  });

  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    const ro = new ResizeObserver(([e]) => {
      const { width, height } = e.contentRect;
      if (width > 0) setBox((b) => (Math.abs(b.w - width) < 2 && Math.abs(b.h - height) < 2 ? b : { w: width, h: height }));
    });
    ro.observe(svg);
    const onWheel = (e: WheelEvent) => {
      e.preventDefault();
      const r = svg.getBoundingClientRect();
      const v = viewRef.current;
      const s = Math.max(v.w / r.width, v.h / r.height);
      const cx = v.x + v.w / 2 + (e.clientX - r.left - r.width / 2) * s;
      const cy = v.y + v.h / 2 + (e.clientY - r.top - r.height / 2) * s;
      const f = Math.exp(e.deltaY * 0.0015);
      setView({ x: cx - (cx - v.x) * f, y: cy - (cy - v.y) * f, w: v.w * f, h: v.h * f });
    };
    svg.addEventListener("wheel", onWheel, { passive: false });
    return () => {
      ro.disconnect();
      svg.removeEventListener("wheel", onWheel);
    };
  }, [graph]);

  const pick = (key: string) => {
    setSelected(key);
    if (tab === "table") {
      requestAnimationFrame(() =>
        document.querySelector(`tr[data-row="${CSS.escape(key)}"]`)?.scrollIntoView({ block: "nearest" }),
      );
    }
    const p = graph?.pos.get(key);
    if (p && tab === "graph") {
      const v = viewRef.current;
      const inside = p.x > v.x && p.x < v.x + v.w && p.y > v.y && p.y + NODE_H < v.y + v.h;
      if (!inside) setView({ ...v, x: p.x - v.w / 2, y: p.y + NODE_H / 2 - v.h / 2 });
    }
  };

  const busy = status === "loading" || status === "running";
  const neighbours = new Set(sel ? [...sel.uses, ...sel.usedBy] : []);

  return (
    <div className="mt-4 flex flex-col gap-4 lg:flex-row">
      {/* ---- left: code + input ---- */}
      <div className="flex w-full shrink-0 flex-col gap-3 lg:w-[420px]">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold text-foreground">Python code</span>
          <div className="ml-auto flex items-center gap-2 text-xs">
            {linked ? (
              <>
                <span className="text-muted-foreground">
                  linked: <span className="font-mono text-foreground">{linked.name}</span>
                </span>
                <button onClick={unlink} className="text-muted-foreground underline hover:text-foreground">
                  unlink
                </button>
              </>
            ) : reconnect ? (
              <button onClick={doReconnect} className={btn}>
                Reconnect {reconnect.name}
              </button>
            ) : canLink ? (
              <button onClick={linkFile} className={btn} title="Pick a .py file on your computer; the page re-reads it every second">
                Link a local file…
              </button>
            ) : null}
          </div>
        </div>
        {linked && (
          <label className="-mt-2 flex items-center gap-2 text-xs text-muted-foreground">
            <input type="checkbox" checked={autoRun} onChange={(e) => setAutoRun(e.target.checked)} />
            Rerun when the file is saved (edit it in your own editor)
          </label>
        )}
        {fileNote && <p className="-mt-2 text-xs text-red-600">{fileNote}</p>}
        <textarea
          value={code}
          onChange={(e) => setCode(e.target.value)}
          onKeyDown={(e) => {
            if (e.key !== "Tab" || e.shiftKey) return;
            e.preventDefault();
            const ta = e.currentTarget;
            const { selectionStart: a, selectionEnd: b } = ta;
            setCode(code.slice(0, a) + "    " + code.slice(b));
            requestAnimationFrame(() => ta.setSelectionRange(a + 4, a + 4));
          }}
          readOnly={!!linked}
          spellCheck={false}
          rows={18}
          className={`w-full rounded-md border border-border bg-card p-2 font-mono text-[13px] leading-5 text-foreground ${linked ? "opacity-80" : ""}`}
        />
        <label className="text-sm font-semibold text-foreground">
          {lcMode ? "Test cases" : "Input"}{" "}
          <span className="font-normal text-muted-foreground">
            {lcMode ? "(LeetCode format; class Solution found)" : "(what input() / sys.stdin reads)"}
          </span>
          <textarea
            value={stdin}
            onChange={(e) => setStdin(e.target.value)}
            spellCheck={false}
            rows={4}
            placeholder={lcMode ? "nums = [2,7,11,15], target = 9" : ""}
            className="mt-1 w-full rounded-md border border-border bg-card p-2 font-mono text-[13px] text-foreground"
          />
        </label>
        {lcMode && (
          <p className="-mt-2 text-xs text-muted-foreground">
            Paste an example from the problem, like <span className="font-mono">nums = [2,7,11,15], target = 9</span>{" "}
            (Output / Explanation lines are skipped; put a blank line between test cases), or LeetCode&apos;s
            console format: one argument per line. Each test case calls <span className="font-mono">Solution()</span>
            &apos;s method with those arguments.
          </p>
        )}
        <label className="text-sm font-semibold text-foreground">
          Functions to trace <span className="font-normal text-muted-foreground">(optional)</span>
          <input
            value={fns}
            onChange={(e) => setFns(e.target.value)}
            spellCheck={false}
            placeholder="blank = every function that calls itself"
            className="mt-1 w-full rounded-md border border-border bg-card p-2 font-mono text-[13px] text-foreground"
          />
        </label>
        <div className="flex items-center gap-3">
          <button
            onClick={run}
            disabled={status === "loading"}
            className="rounded-md bg-[hsl(var(--primary))] px-5 py-1.5 text-sm font-semibold text-white hover:opacity-90 disabled:opacity-60"
          >
            {status === "loading" ? "Loading Python…" : status === "running" ? "Running…" : "Run"}
          </button>
          {result && !busy && <span className="text-xs text-muted-foreground">ran in {result.ms} ms</span>}
        </div>
        <p className="text-xs text-muted-foreground">
          Runs in this browser tab; your code isn&apos;t uploaded. The first run downloads Python (~10 MB), which takes a
          few seconds.
        </p>

        {fatal && <pre className="whitespace-pre-wrap rounded-md border border-red-300 bg-red-50 p-2 text-xs text-red-700">{fatal}</pre>}
        {result?.error && (
          <pre className="whitespace-pre-wrap rounded-md border border-red-300 bg-red-50 p-2 font-mono text-xs text-red-700">{result.error}</pre>
        )}
        {result && (result.stdout || result.cases.length > 0) && (
          <div>
            <div className="text-sm font-semibold text-foreground">Output</div>
            <pre className="mt-1 max-h-48 overflow-auto whitespace-pre-wrap rounded-md border border-border bg-card p-2 font-mono text-xs text-foreground">
              {result.stdout}
              {result.cases.map((c, i) => (
                <div key={i}>
                  <span className="text-muted-foreground">{c.call} →</span>{" "}
                  <span className="font-semibold text-[hsl(var(--primary))]">{c.result ?? "(raised)"}</span>
                </div>
              ))}
            </pre>
          </div>
        )}
      </div>

      {/* ---- right: states ---- */}
      <div className="flex min-w-0 flex-1 flex-col gap-2">
        <div className="flex flex-wrap items-center gap-2 text-sm">
          {(
            [
              ["graph", "Graph"],
              ["table", "Table"],
            ] as const
          ).map(([t, label]) => {
            return (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`rounded px-2.5 py-0.5 text-xs font-semibold ${tab === t ? "bg-[hsl(var(--primary))] text-white" : "border border-border hover:bg-muted"}`}
              >
                {label}
              </button>
            );
          })}
          {groups.length > 1 && (
            <select
              value={Math.min(groupIdx, groups.length - 1)}
              onChange={(e) => {
                setGroupIdx(Number(e.target.value));
                setSelected(null);
              }}
              className="rounded border border-border bg-card px-1 py-0.5 text-xs"
              title={result?.lc ? "" : "The traced function was defined again (e.g. inside solve() for each test case)"}
            >
              {groups.map((g, i) => (
                <option key={g.id} value={i}>
                  {g.label}
                </option>
              ))}
            </select>
          )}
          {group && (
            <span className="text-xs text-muted-foreground">
              <span className="font-mono text-foreground">{result!.traced.join(", ")}</span> · {group.order.length} states
              {result!.total > result!.calls.length && ` (first ${result!.calls.length} of ${result!.total} calls recorded)`}
              {bad.mixed > 0 && (
                <span className="font-semibold text-red-600">
                  {" "}· {bad.mixed} state{bad.mixed === 1 ? "" : "s"} returned different answers for the same arguments
                </span>
              )}
              {bad.raised > 0 && (
                <span className="font-semibold text-red-600">
                  {" "}· {bad.raised} raised an error
                </span>
              )}
            </span>
          )}
        </div>
        {result?.missing.length ? <p className="text-xs text-red-600">Not found: {result.missing.join(", ")}.</p> : null}
        {result && result.traced.length === 0 && (
          <p className="text-xs text-red-600">No function calls itself, so nothing was traced. Name one in Functions to trace.</p>
        )}

        <div className="flex min-h-0 flex-col gap-3 xl:flex-row">
          <div className="min-w-0 flex-1">
            {!result ? (
              <div className="flex h-64 items-center justify-center rounded-md border border-border bg-card text-sm text-muted-foreground">
                Press Run to see the states
              </div>
            ) : tab === "table" ? (
              <div className="flex flex-col gap-2">
                <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                  <label className="flex items-center gap-1">
                    Order
                    <select value={sort} onChange={(e) => setSort(e.target.value as Sort)} className="rounded border border-border bg-card px-1 py-1">
                      <option value="start">call order (each state when it was first called)</option>
                      <option value="deps">dependencies first (each state after the states it calls)</option>
                      <option value="args">by arguments</option>
                    </select>
                  </label>
                  <label className="flex items-center gap-1">
                    <input type="checkbox" checked={showCalls} onChange={(e) => setShowCalls(e.target.checked)} />
                    show the states each one calls, with their answers
                  </label>
                </div>
                <div className="max-h-[70vh] overflow-auto rounded-md border border-border">
                  <table className="w-full text-left font-mono text-xs">
                    <thead className="sticky top-0 bg-card text-muted-foreground">
                      <tr>
                        <th className="px-2 py-1">state</th>
                        <th className="px-2 py-1">answer</th>
                        <th className="px-2 py-1">{showCalls ? "calls → their answers" : "calls"}</th>
                        <th className="px-2 py-1">times called</th>
                      </tr>
                    </thead>
                    <tbody>
                      {rows.slice(0, 3000).map((s) => (
                        <tr
                          key={s.key}
                          data-row={s.key}
                          title={redWhy(s)}
                          onClick={() => pick(s.key)}
                          className={`cursor-pointer border-t border-border ${selected === s.key ? "bg-[hsl(var(--primary)/0.12)]" : neighbours.has(s.key) ? "bg-muted/60" : "hover:bg-muted"} ${isBad(s) ? "text-red-600" : "text-foreground"}`}
                        >
                          <td className="px-2 py-1">{s.key}</td>
                          <td className="px-2 py-1 font-semibold">{answerText(s)}</td>
                          <td className="px-2 py-1 font-normal text-muted-foreground">
                            {!s.uses.length ? (
                              "nothing"
                            ) : !showCalls ? (
                              `${s.uses.length} state${s.uses.length === 1 ? "" : "s"}`
                            ) : (
                              <span className="flex flex-wrap gap-x-3 gap-y-0.5">
                                {s.uses.slice(0, 8).map((k) => {
                                  const t = group!.states.get(k)!;
                                  return (
                                    <button
                                      key={k}
                                      onClick={(e) => {
                                        e.stopPropagation();
                                        pick(k);
                                      }}
                                      className={`whitespace-nowrap hover:underline ${isBad(t) ? "text-red-600" : ""}`}
                                      title="jump to this state"
                                    >
                                      {t.key} = <span className="font-semibold text-foreground">{answerText(t)}</span>
                                    </button>
                                  );
                                })}
                                {s.uses.length > 8 && <span>+{s.uses.length - 8} more</span>}
                              </span>
                            )}
                          </td>
                          <td className="px-2 py-1 text-muted-foreground">{s.calls}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {rows.length > 3000 && <p className="p-2 text-xs text-muted-foreground">Showing 3000 of {rows.length}; narrow it with the box above.</p>}
                </div>
              </div>
            ) : !graph ? (
              <p className="text-sm text-muted-foreground">
                {group!.order.length} states is too many to draw (limit {MAX_GRAPH_STATES}); use the table.
              </p>
            ) : (
              <div className="flex flex-col gap-1">
                <div className="flex justify-end gap-2">
                  <button onClick={() => setView(fit)} className={btn}>
                    Reset view
                  </button>
                  <button onClick={() => setView(fitAll)} className={btn}>
                    Fit all
                  </button>
                </div>
                <svg
                  ref={svgRef}
                  viewBox={`${view.x} ${view.y} ${view.w} ${view.h}`}
                  preserveAspectRatio="xMinYMin meet"
                  onPointerDown={(e) => {
                    const hit = (e.target as Element).closest("[data-state]");
                    svgRef.current!.setPointerCapture(e.pointerId);
                    drag.current = { sx: e.clientX, sy: e.clientY, view, moved: false, target: hit?.getAttribute("data-state") ?? null };
                  }}
                  onPointerMove={(e) => {
                    const d = drag.current;
                    if (!d) return;
                    const dx = e.clientX - d.sx, dy = e.clientY - d.sy;
                    if (Math.abs(dx) + Math.abs(dy) > 4) d.moved = true;
                    if (!d.moved) return;
                    const r = svgRef.current!.getBoundingClientRect();
                    const s = Math.max(d.view.w / r.width, d.view.h / r.height);
                    setView({ ...d.view, x: d.view.x - dx * s, y: d.view.y - dy * s });
                  }}
                  onPointerUp={() => {
                    const d = drag.current;
                    drag.current = null;
                    if (d && !d.moved) setSelected(d.target);
                  }}
                  onPointerCancel={() => (drag.current = null)}
                  className="h-[66vh] w-full touch-none select-none rounded-md border border-border bg-card"
                  style={{ cursor: "grab" }}
                >
                  <defs>
                    <marker id="tr-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                      <path d="M0,0 L10,5 L0,10 z" fill="hsl(var(--muted-foreground))" />
                    </marker>
                    <marker id="tr-arrow-hl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                      <path d="M0,0 L10,5 L0,10 z" fill="hsl(var(--primary))" />
                    </marker>
                  </defs>
                  {graph.edges.map(([from, to]) => {
                    const a = graph.pos.get(from)!, b = graph.pos.get(to)!;
                    const hl = selected === from || selected === to;
                    const up = b.y < a.y; // an arrow to a state placed above (rare: cycles in calls)
                    const y1 = up ? a.y : a.y + NODE_H, y2 = up ? b.y + NODE_H : b.y;
                    const m = (y1 + y2) / 2;
                    return (
                      <path
                        key={`${from}>${to}`}
                        d={`M${a.x},${y1} C${a.x},${m} ${b.x},${m} ${b.x},${y2}`}
                        fill="none"
                        stroke={hl ? "hsl(var(--primary))" : "hsl(var(--border))"}
                        strokeWidth={hl ? 2 : 1.2}
                        markerEnd={hl ? "url(#tr-arrow-hl)" : "url(#tr-arrow)"}
                      />
                    );
                  })}
                  {group!.order.map((k) => {
                    const s = group!.states.get(k)!;
                    const p = graph.pos.get(k)!;
                    const red = isBad(s);
                    const isSel = selected === k;
                    return (
                      <g key={k} data-state={k} style={{ cursor: "pointer" }}>
                        <title>{`${s.key} = ${answerText(s)}${redWhy(s) ? `\n${redWhy(s)}` : ""}`}</title>
                        <rect
                          x={p.x - p.w / 2}
                          y={p.y}
                          width={p.w}
                          height={NODE_H}
                          rx={6}
                          fill={isSel ? "hsl(var(--primary) / 0.15)" : "hsl(var(--background))"}
                          stroke={isSel ? "hsl(var(--primary))" : red ? "#dc2626" : "hsl(var(--border))"}
                          strokeWidth={isSel ? 2.5 : red ? 2 : 1.2}
                        />
                        <text x={p.x} y={p.y + 16} textAnchor="middle" fontSize={12} className="fill-foreground font-mono">
                          {stateLabel(s)}
                        </text>
                        <text x={p.x} y={p.y + 32} textAnchor="middle" fontSize={12} fontWeight={600} className="font-mono" fill={red ? "#dc2626" : "hsl(var(--primary))"}>
                          {valueLabel(s)}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              </div>
            )}
          </div>
          {sel && group && <Details s={sel} group={group} pick={pick} close={() => setSelected(null)} />}
        </div>
      </div>
    </div>
  );
}

function Details({ s, group, pick, close }: { s: State; group: Group; pick: (k: string) => void; close: () => void }) {
  const item = (k: string) => {
    const t = group.states.get(k)!;
    return (
      <li key={k}>
        <button onClick={() => pick(k)} className={`font-mono hover:underline ${isBad(t) ? "text-red-600" : "text-[hsl(var(--primary))]"}`}>
          {t.key}
        </button>{" "}
        <span className="font-mono text-foreground">= {answerText(t)}</span>
      </li>
    );
  };
  return (
    <div className="w-full shrink-0 self-start rounded-md border border-border bg-card p-3 text-sm xl:w-80">
      <div className="flex items-start gap-2">
        <div className="font-mono">
          {s.key} <span className="text-muted-foreground">=</span>{" "}
          <span className={`font-semibold ${isBad(s) ? "text-red-600" : "text-[hsl(var(--primary))]"}`}>{answerText(s)}</span>
        </div>
        <button onClick={close} className="ml-auto text-muted-foreground hover:text-foreground" title="close">
          ✕
        </button>
      </div>
      <div className="mt-1 text-xs text-muted-foreground">called {s.calls} time{s.calls === 1 ? "" : "s"}</div>
      {s.err && <p className="mt-1 text-xs text-red-600">This call raised an error (see the message on the left).</p>}
      {s.values.length > 1 && (
        <p className="mt-1 text-xs text-red-600">
          Returned {s.values.length} different answers for the same arguments, so the answer depends on something that
          isn&apos;t an argument: a global, a list being changed, or a missing state dimension.
        </p>
      )}
      <div className="mt-2 text-xs text-muted-foreground">{s.uses.length ? "it calls, in order, and what each returned:" : "it calls no traced states (a base case, or it only used untraced helpers)"}</div>
      {s.uses.length > 0 && <ul className="mt-1 grid gap-0.5 text-xs">{s.uses.slice(0, 60).map(item)}</ul>}
      {s.uses.length > 60 && <p className="text-xs text-muted-foreground">… {s.uses.length - 60} more</p>}
      {s.usedBy.length > 0 && (
        <>
          <div className="mt-2 text-xs text-muted-foreground">it is called by:</div>
          <ul className="mt-1 grid gap-0.5 text-xs">{s.usedBy.slice(0, 30).map(item)}</ul>
          {s.usedBy.length > 30 && <p className="text-xs text-muted-foreground">… {s.usedBy.length - 30} more</p>}
        </>
      )}
    </div>
  );
}
