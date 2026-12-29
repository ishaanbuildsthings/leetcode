"use client";

// Tracer tab: runs the user's Python in the browser (Pyodide, in a Web Worker), wraps the recursive functions, and
// shows every distinct state once with its answer and the states it called: as a table or a dependency graph. Meant for finding the first wrong DP state quickly.
// Nothing is uploaded: the code runs in this tab. Data + layout helpers: lib/tracer.ts; Python side:
// public/tracer-harness.py.

import { CodeArea, useStripOnPaste } from "@/components/StripDebug";
import { useEffect, useMemo, useRef, useState } from "react";
import {
  NODE_H,
  PYODIDE_BASE,
  PYODIDE_LOCAL,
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
import { COMPILE_WORKER_SOURCE, RUN_WORKER_SOURCE, crashText, instrument, lcMain, parseTrace } from "@/lib/cpp-tracer";

const MAX_CALLS = 5000; // calls recorded; the code keeps running past it
const MAX_GRAPH_STATES = 1500;
const TIMEOUT_S = 10;

const SAMPLE_CODE = `from functools import cache

def solve():
    n, k = map(int, input().split())
    a = list(map(int, input().split()))

    @cache
    def dp(i, left):
        # number of ways to pick items from a[i:] that sum to left
        if left == 0:
            return 1
        if i == n or left < 0:
            return 0
        return dp(i + 1, left - a[i]) + dp(i + 1, left)

    print(dp(0, k))

for _ in range(int(input())):  # the first line is the number of tests
    solve()
`;
const SAMPLE_INPUT = "2\n4 5\n1 2 3 2\n3 4\n1 3 2\n";
const SAMPLE_CPP = `#include <bits/stdc++.h>
using namespace std;

void solve() {
    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (auto& x : a) cin >> x;

    map<pair<int, int>, long long> memo;
    // number of ways to pick items from a[i..] that sum to left
    function<long long(int, int)> dp = [&](int i, int left) -> long long {
        if (left == 0) return 1;
        if (i == n || left < 0) return 0;
        if (memo.count({i, left})) return memo[{i, left}];
        return memo[{i, left}] = dp(i + 1, left - a[i]) + dp(i + 1, left);
    };
    cout << dp(0, k) << "\\n";
}

int main() {
    int t;
    cin >> t;  // the first line is the number of tests
    while (t--) solve();
}
`;
// LeetCode-style examples: the method isn't recursive; the dp inside it is what gets traced
const LC_SAMPLE_CODE = `class Solution:
    def rob(self, nums: List[int]) -> int:
        @cache
        def dp(i):  # the most money from houses i, i + 1, ... (never two houses next to each other)
            if i >= len(nums):
                return 0
            return max(dp(i + 1), nums[i] + dp(i + 2))

        return dp(0)
`;
const LC_SAMPLE_CPP = `class Solution {
public:
    int rob(vector<int>& nums) {
        int n = nums.size();
        vector<int> memo(n, -1);
        // the most money from houses i, i + 1, ... (never two houses next to each other)
        auto dp = [&](this auto&& dp, int i) -> int {
            if (i >= n) return 0;
            if (memo[i] != -1) return memo[i];
            return memo[i] = max(dp(i + 1), nums[i] + dp(i + 2));
        };
        return dp(0);
    }
};
`;
const LC_SAMPLE_TESTS = "nums = [1,2,3,1]\n\nnums = [2,7,9,3,1]\n";
type Lang = "py" | "cpp";
// pasting code sets the language toggle from what it looks like (the toggle can still be changed by hand)
const detectLang = (code: string): Lang =>
  /^\s*#\s*include\b|\bint\s+main\s*\(|\bsigned\s+main\s*\(|\busing\s+namespace\b|\bstd::|\bcout\s*<<|\bcin\s*>>|^\s*(public|private)\s*:|\bvector\s*<|\bfunction\s*</m.test(code)
    ? "cpp"
    : "py";
const blobUrl = (src: string) => URL.createObjectURL(new Blob([src], { type: "text/javascript" }));
// clang's messages, with the file name replaced by "line" and a cap on length
const tidyClang = (s: string) => {
  const t = s.replace(/a\.cpp:(\d+):(\d+):/g, "line $1:$2:").replace(/\.\/_tr\.hpp/g, "(tracer header)").trim();
  return t.length > 6000 ? t.slice(0, 6000) + "\n…" : t;
};

type View = { x: number; y: number; w: number; h: number };
type Status = "idle" | "loading" | "running" | "done";
type Tab = "table" | "graph";
type Sort = "deps" | "start" | "args";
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

  const [status, setStatus] = useState<Status>("idle");
  const [result, setResult] = useState<TraceResult | null>(null);
  const [fatal, setFatal] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("table");
  const [groupIdx, setGroupIdx] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  // states the user marked while hunting the bug, keyed "group id|state"; cleared on each run
  const [marks, setMarks] = useState<Map<string, Mark>>(new Map());
  const [sort, setSort] = useState<Sort>("start"); // call order
  const [showCalls, setShowCalls] = useState(true);
  const [lang, setLang] = useState<Lang>("py");
  const [phase, setPhase] = useState(""); // C++: loading the compiler / compiling / running

  const lcMode = /^class\s+Solution\b/m.test(code);
  const strip = useStripOnPaste();
  // LeetCode code has its own test-case box, empty at first, so the stdin input isn't left in it
  const [tests, setTests] = useState("");
  const input = lcMode ? tests : stdin;
  const setInput = lcMode ? setTests : setStdin;

  // nothing is saved: a fresh load always starts with the example; drop what older versions stored
  useEffect(() => {
    try {
      localStorage.removeItem("recursion-tracer-v2");
    } catch {}
  }, []);

  // ---- running (a Web Worker, so an infinite loop can be killed) ----
  const latest = useRef({ code, stdin: input, fns, lang });
  const workerRef = useRef<Worker | null>(null);
  const runId = useRef(0);
  const timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const statusRef = useRef(status);

  const killWorker = () => {
    workerRef.current?.terminate();
    workerRef.current = null;
    clearTimeout(timer.current);
  };
  // C++: the compiler worker stays loaded between runs; each run gets its own worker, killed at the time limit
  const cppCompile = useRef<Worker | null>(null);
  const cppRun = useRef<Worker | null>(null);
  const compileId = useRef(0);
  const compilerReady = useRef(false);
  useEffect(
    () => () => {
      killWorker();
      cppCompile.current?.terminate();
      cppRun.current?.terminate();
    },
    [],
  );

  // the language buttons: an example in the new language (LeetCode style if the code is), and nothing left on the right
  // the example for a language and mode (LeetCode: class Solution + test cases; plain: reads its input), the right side cleared
  const loadSample = (l: Lang, lc: boolean) => {
    if (lc) {
      setCode(l === "cpp" ? LC_SAMPLE_CPP : LC_SAMPLE_CODE);
      setTests(LC_SAMPLE_TESTS);
    } else {
      setCode(l === "cpp" ? SAMPLE_CPP : SAMPLE_CODE);
      setStdin(SAMPLE_INPUT);
    }
    setFns("");
    killWorker(); // (a run still going would fill the right side back in)
    cppRun.current?.terminate();
    cppRun.current = null;
    setResult(null);
    setFatal(null);
    setMarks(new Map());
    setSelected(null);
    setStatus("idle");
    setPhase("");
  };
  const switchLang = (l: Lang) => {
    if (l === lang) return;
    setLang(l);
    loadSample(l, lcMode);
  };
  // the mode toggle: it follows the code (a class Solution is LeetCode mode); picking the other one loads its example
  const switchMode = (lc: boolean) => {
    if (lc !== lcMode) loadSample(lang, lc);
  };

  const fail = (msg: string) => {
    killWorker();
    if (/Maximum call stack size exceeded/i.test(msg))
      msg =
        "The browser ran out of stack: the recursion went too deep. Plain recursion can go about 1500 levels here, " +
        "but calls that pass through C code (an untraced @cache, map, sorted(key=...)) use up the stack much sooner. " +
        "Try a smaller input.";
    setFatal(msg);
    setResult(null);
    setStatus("done");
  };

  const failCpp = (msg: string) => {
    setFatal(msg);
    setResult(null);
    setStatus("done");
    setPhase("");
  };

  const compileCpp = (src: string, lc: boolean) =>
    new Promise<{ wasm?: Uint8Array; stderr: string; fatal?: string }>((resolve) => {
      if (!cppCompile.current) cppCompile.current = new Worker(blobUrl(COMPILE_WORKER_SOURCE), { type: "module" });
      const w = cppCompile.current;
      const cid = ++compileId.current;
      const drop = () => {
        w.terminate();
        if (cppCompile.current === w) cppCompile.current = null;
      };
      w.onmessage = (e) => {
        const m = e.data;
        if (m.id !== cid) return;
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
        resolve({ stderr: "", fatal: e.message || "The C++ compiler didn't load (from this site's copy, or else cdn.jsdelivr.net)." });
      };
      w.postMessage({ id: cid, origin: window.location.origin, code: src, lc });
    });

  const runCpp = () => {
    const id = ++runId.current;
    const l = latest.current;
    cppRun.current?.terminate();
    cppRun.current = null;
    clearTimeout(timer.current);
    let ins: ReturnType<typeof instrument>;
    let main = "";
    try {
      ins = instrument(l.code, l.fns);
      if (ins.lc) main = lcMain(ins.lc, l.stdin);
    } catch (e) {
      failCpp(String((e as Error).message ?? e));
      return;
    }
    setFatal(null);
    setStatus(compilerReady.current ? "running" : "loading");
    setPhase(compilerReady.current ? "Compiling…" : "Loading the C++ compiler…");
    (async () => {
      const c = await compileCpp(ins.code + main, !!ins.lc);
      if (id !== runId.current) return;
      if (c.fatal) return failCpp(c.fatal);
      compilerReady.current = true;
      if (!c.wasm) {
        // your code's error, or the tracer's rewrite? compiling the code as written tells them apart
        setPhase("Compiling…");
        const orig = await compileCpp(l.code + main, !!ins.lc);
        if (id !== runId.current) return;
        return failCpp(
          orig.wasm
            ? "Your code compiles, but the tracer's rewrite of it doesn't (a tracer bug: try naming fewer functions to trace).\n\n" + tidyClang(c.stderr)
            : tidyClang(orig.stderr || c.stderr),
        );
      }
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
        const p = parseTrace(tr, stopped ? "stopped" : crash ? "crash" : null);
        setResult({
          calls: p.calls,
          total: p.total,
          stdout: (() => {
            const e = err.replace(/^.*libc\+\+ Hardening assertion.*\n?/gm, ""); // already in the error box
            return out + (e ? (out && !out.endsWith("\n") ? "\n" : "") + e : "");
          })(),
          error: stopped ?? (crash ? crashText(crash, err) : null),
          lc: ins.lc?.method ?? null,
          cases: p.cases,
          traced: ins.traced,
          globals: ins.globals,
          missing: ins.missing,
          ms,
        });
        setFatal(null);
        setSelected(null);
        setGroupIdx(0);
        setMarks(new Map());
        setStatus("done");
        setPhase("");
      };
      w.onmessage = (e) => {
        const m = e.data;
        if (m.type === "chunk") {
          out += m.out;
          err += m.err;
          tr += m.trace;
        } else if (m.type === "started")
          timer.current = setTimeout(
            () => finish(null, `Stopped after ${TIMEOUT_S} s: an infinite loop, or too slow. The calls so far are shown.`, TIMEOUT_S * 1000),
            TIMEOUT_S * 1000,
          );
        else if (m.type === "done") finish(m.crash, null, m.ms);
      };
      w.onerror = (e) => finish(e.message || "the program's worker crashed", null, 0);
      w.postMessage({ id, wasm: c.wasm, stdin: ins.lc ? "" : l.stdin, maxOut: 200000 });
    })();
  };

  const run = () => {
    if (latest.current.lang === "cpp") return runCpp();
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
          setMarks(new Map());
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
      local: `${window.location.origin}${PYODIDE_LOCAL}`,
      harnessUrl: `${window.location.origin}/tracer-harness.py`,
      code: l.code,
      stdin: l.stdin,
      fns: l.fns,
      maxCalls: MAX_CALLS,
    });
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
  const markOf = (k: string): Mark | undefined => (group ? marks.get(`${group.id}|${k}`) : undefined);
  const setMark = (k: string, m: Mark | null) =>
    setMarks((old) => {
      const next = new Map(old);
      const id = `${group!.id}|${k}`;
      if (m) next.set(id, m);
      else next.delete(id);
      return next;
    });
  // shift-click: unmarked -> wrong -> right -> unmarked
  const cycleMark = (k: string) => {
    const m = markOf(k);
    setMark(k, !m ? "wrong" : m === "wrong" ? "right" : null);
  };
  const markCount = group ? [...marks.keys()].filter((id) => id.startsWith(`${group.id}|`)).length : 0;
  // marked wrong, and everything it calls is marked right: the bug is in this state's own line
  const culprit = useMemo(() => {
    if (!group) return null;
    for (const k of group.order) {
      if (marks.get(`${group.id}|${k}`) !== "wrong") continue;
      const st = group.states.get(k)!;
      if (st.uses.every((u) => marks.get(`${group.id}|${u}`) === "right")) return st;
    }
    return null;
  }, [group, marks]);
  // emergent note: a global DP called again per test merges the tests, which shows up as "different answers"
  const mergedTests = useMemo(() => {
    if (!result || result.lc || !group || groups.length > 1 || bad.mixed === 0) return null;
    for (const fn of result.globals ?? []) {
      const tops = result.calls.filter((c) => c.fn === fn && c.p === -1).length;
      if (tops >= 2) return fn;
    }
    return null;
  }, [result, group, groups.length, bad.mixed]);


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
    latest.current = { code, stdin: input, fns, lang };
    statusRef.current = status;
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
  // rows next to the selected one get a word tag (not a colour): background colour is only for the user's marks
  const callees = new Set(sel ? sel.uses : []);
  const callers = new Set(sel ? sel.usedBy : []);

  return (
    <div className="mt-4 flex flex-col gap-4 lg:flex-row">
      {/* ---- left: code + input ---- */}
      <div className="flex w-full shrink-0 flex-col gap-3 lg:w-[420px]">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold text-foreground">{lang === "cpp" ? "C++ code" : "Python code"}</span>
          <div
            className="ml-auto flex overflow-hidden rounded-md border border-border text-xs"
            title="Pasting code sets this from what the code looks like"
          >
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
          <button
            onClick={() => loadSample(lang, lcMode)}
            className="text-xs text-muted-foreground underline hover:text-foreground"
            title="Replace the code box with an example, in the selected language and mode"
          >
            load example
          </button>
        </div>
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <span>Mode</span>
          <div className="flex overflow-hidden rounded-md border border-border" title="Set by your code: a line starting with class Solution means LeetCode mode">
            {([false, true] as const).map((lc) => (
              <button
                key={String(lc)}
                onClick={() => switchMode(lc)}
                className={`px-2.5 py-1 ${lcMode === lc ? "bg-[hsl(var(--primary))] text-white" : "text-foreground hover:bg-muted"}`}
              >
                {lc ? "LeetCode (class Solution)" : "Plain (reads input)"}
              </button>
            ))}
          </div>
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
            if (e.key !== "Tab" || e.shiftKey) return;
            e.preventDefault();
            const ta = e.currentTarget;
            const { selectionStart: a, selectionEnd: b } = ta;
            setCode(code.slice(0, a) + "    " + code.slice(b));
            requestAnimationFrame(() => ta.setSelectionRange(a + 4, a + 4));
          }}
          size="h-[372px]"
          text="text-[13px] leading-5"
          pad={8}
          bg="bg-card"
        />
        {strip.checks(lang, lcMode)}
        <label className="text-sm font-semibold text-foreground">
          {lcMode ? "Test cases" : "Input"}{" "}
          {!lcMode && (
            <span className="font-normal text-muted-foreground">(can use multiple tests too)</span>
          )}
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            spellCheck={false}
            rows={4}
            placeholder={lcMode ? "for example:\nnums = [2,7,11,15], target = 9\n\nnums = [3,2,4], target = 6" : ""}
            className="mt-1 w-full rounded-md border border-border bg-card p-2 font-mono text-[13px] text-foreground"
          />
        </label>
        {lcMode && (
          <p className="-mt-2 text-xs text-muted-foreground">
            Paste an example from the problem, like <span className="font-mono">nums = [2,7,11,15], target = 9</span>{" "}
            (Output / Explanation lines are skipped; put a full empty line between test cases). Each test case calls{" "}
            <span className="font-mono">Solution()</span>&apos;s method with those arguments. <FormatHelp />
          </p>
        )}
        {lcMode && (
          <p className="-mt-2 text-xs text-muted-foreground">
            Supported: <span className="font-mono">TreeNode</span> and <span className="font-mono">ListNode</span> arguments
            {lang === "py" ? (
              <>
                , and <span className="font-mono">sortedcontainers</span> (SortedList, SortedDict, SortedSet).
              </>
            ) : (
              <>, and arguments that are numbers, bool, char, string or vectors of them.</>
            )}{" "}
            Not supported: design problems (a class other than Solution, its methods called in order)
            {lang === "cpp" ? (
              <>
                , other argument types (pair, a struct, ...), and <span className="font-mono">try</span> /{" "}
                <span className="font-mono">catch</span> / <span className="font-mono">throw</span> (the browser compiler has no exceptions).
              </>
            ) : (
              "."
            )}
          </p>
        )}
        <label className="text-sm font-semibold text-foreground">
          Functions to trace <span className="font-normal text-muted-foreground">(by default traces any function that calls itself, {lcMode ? "even in Solution" : "works out of the box"})</span>
          <input
            value={fns}
            onChange={(e) => setFns(e.target.value)}
            spellCheck={false}
            placeholder="traces every function that calls itself when this is left empty"
            className="mt-1 w-full rounded-md border border-border bg-card p-2 font-mono text-[13px] text-foreground placeholder:font-sans placeholder:text-xs"
          />
        </label>
        <p className="-mt-2 text-xs text-muted-foreground">
          Type names separated by commas, like <span className="font-mono">dp1, dp2</span>, if needed.
        </p>
        <div className="flex items-center gap-3">
          <button
            onClick={run}
            disabled={status === "loading"}
            className="rounded-md bg-[hsl(var(--primary))] px-5 py-1.5 text-sm font-semibold text-white hover:opacity-90 disabled:opacity-60"
          >
            {lang === "cpp" && phase ? phase : status === "loading" ? "Loading Python…" : status === "running" ? "Running…" : "Run"}
          </button>
          {result && !busy && <span className="text-xs text-muted-foreground">ran in {result.ms} ms</span>}
        </div>
        <p className="text-xs text-muted-foreground">
          Runs in this browser tab; your code isn&apos;t uploaded.{" "}
          {lang === "cpp"
            ? "The first run loads the C++ compiler (clang, ~20 MB) from this site's own copy, or from the internet if that copy is missing. C++ exceptions aren't supported."
            : "The first run loads Python (~10 MB) from this site's own copy, or from the internet if that copy is missing. It takes a few seconds."}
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
        {group && (
          <p className="text-xs text-muted-foreground">
            {tab === "graph" ? "Click" : "Shift-click"} a state to mark it{" "}
            <span className="font-semibold text-red-600">wrong</span>, again for{" "}
            <span className="font-semibold text-green-700">right</span>, again to clear.
            {markCount > 0 && (
              <button onClick={() => setMarks(new Map())} className="ml-2 underline hover:text-foreground">
                clear {markCount} mark{markCount === 1 ? "" : "s"}
              </button>
            )}
          </p>
        )}
        {culprit && (
          <p className="rounded-md border border-red-300 bg-red-50 p-2 text-xs text-red-900">
            <button onClick={() => pick(culprit.key)} className="font-mono font-semibold underline">
              {culprit.key}
            </button>{" "}
            {culprit.uses.length
              ? "is marked wrong, but every state it calls is marked right, so the bug is in how it combines them: its own transition line."
              : "is marked wrong and calls no other state, so its base case returns the wrong value."}
          </p>
        )}
        {mergedTests && (
          <p className="rounded-md border border-amber-300 bg-amber-50 p-2 text-xs text-amber-900">
            If your input has more than one test, some red states may not be a bug:{" "}
            <span className="font-mono">{mergedTests}</span> is defined once, at the top level, so the states of every test are
            mixed together here, and a state whose answer differs between tests shows as red even when the code is right. To
            see one test at a time, define <span className="font-mono">{mergedTests}</span> inside the function that handles a
            test (like solve()), or put a single test in the Input box.
          </p>
        )}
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
                          onClick={(e) => (e.shiftKey ? cycleMark(s.key) : pick(s.key))}
                          className={`cursor-pointer border-t border-border ${markOf(s.key) === "wrong" ? "bg-red-100" : markOf(s.key) === "right" ? "bg-green-100" : "hover:bg-muted"} ${selected === s.key ? "outline outline-2 -outline-offset-2 outline-[hsl(var(--primary))]" : ""} ${isBad(s) ? "text-red-600" : "text-foreground"}`}
                        >
                          <td className="whitespace-nowrap px-2 py-1">
                            {markOf(s.key) && <MarkIcon m={markOf(s.key)!} />}
                            {s.key}
                            {selected === s.key ? (
                              <span className="ml-2 font-sans text-[10.5px] font-semibold text-[hsl(var(--primary))]">selected</span>
                            ) : callees.has(s.key) ? (
                              <span className="ml-2 font-sans text-[10.5px] text-muted-foreground" title="the selected state calls this one">
                                ↓ it calls
                              </span>
                            ) : callers.has(s.key) ? (
                              <span className="ml-2 font-sans text-[10.5px] text-muted-foreground" title="this one calls the selected state">
                                ↑ calls it
                              </span>
                            ) : null}
                          </td>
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
                    if (!d || d.moved) return;
                    if (d.target) cycleMark(d.target); // in the graph a click only marks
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
                    const hl = false; // no selection in the graph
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
                    const isSel = false; // the graph doesn't select: clicks mark
                    const mk = markOf(k);
                    return (
                      <g key={k} data-state={k} style={{ cursor: "pointer" }}>
                        <title>{`${s.key} = ${answerText(s)}${redWhy(s) ? `\n${redWhy(s)}` : ""}`}</title>
                        <rect
                          x={p.x - p.w / 2}
                          y={p.y}
                          width={p.w}
                          height={NODE_H}
                          rx={6}
                          fill={mk ? MARK[mk].fill : isSel ? "hsl(var(--primary) / 0.15)" : "hsl(var(--background))"}
                          stroke={isSel ? "hsl(var(--primary))" : mk ? MARK[mk].ink : red ? "#dc2626" : "hsl(var(--border))"}
                          strokeWidth={isSel ? 2.5 : mk || red ? 2 : 1.2}
                        />
                        <text x={p.x} y={p.y + 16} textAnchor="middle" fontSize={12} className="fill-foreground font-mono">
                          {stateLabel(s)}
                        </text>
                        <text x={p.x} y={p.y + 32} textAnchor="middle" fontSize={12} fontWeight={600} className="font-mono" fill={mk ? MARK[mk].ink : red ? "#dc2626" : "hsl(var(--primary))"}>
                          {valueLabel(s)}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              </div>
            )}
          </div>
          {sel && group && tab === "table" && (
            <Details
              s={sel}
              group={group}
              pick={pick}
              close={() => setSelected(null)}
              mark={markOf(sel.key)}
              setMark={(m) => setMark(sel.key, m)}
              markOf={markOf}
            />
          )}
        </div>
      </div>
    </div>
  );
}

type Mark = "right" | "wrong";
const MARK = {
  wrong: { fill: "#fee2e2", ink: "#dc2626" },
  right: { fill: "#dcfce7", ink: "#15803d" },
} as const;
const MarkIcon = ({ m }: { m: Mark }) => (
  <span className="mr-1 font-bold" style={{ color: MARK[m].ink }} title={`you marked this ${m}`}>
    {m === "right" ? "✓" : "✗"}
  </span>
);

function Details({
  s,
  group,
  pick,
  close,
  mark,
  setMark,
  markOf,
}: {
  s: State;
  group: Group;
  pick: (k: string) => void;
  close: () => void;
  mark: Mark | undefined;
  setMark: (m: Mark | null) => void;
  markOf: (k: string) => Mark | undefined;
}) {
  const item = (k: string) => {
    const t = group.states.get(k)!;
    return (
      <li key={k}>
        {markOf(k) && <MarkIcon m={markOf(k)!} />}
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
      <div className="mt-2 flex gap-1.5 text-xs">
        {(["wrong", "right"] as const).map((m) => (
          <button
            key={m}
            onClick={() => setMark(mark === m ? null : m)}
            className="rounded border px-2 py-0.5 font-semibold"
            style={mark === m ? { background: MARK[m].ink, borderColor: MARK[m].ink, color: "white" } : { borderColor: MARK[m].ink, color: MARK[m].ink }}
          >
            {mark === m ? `marked ${m}` : `mark ${m}`}
          </button>
        ))}
      </div>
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

// a hoverable (or focusable) link with examples of every test-case layout and value type the parser accepts
const FORMAT_EXAMPLES: [string, string][] = [
  ["a number", "5   -3   2.5"],
  ["a string", '"hello"'],
  ["one character (char)", '"a"'],
  ["true / false", "true"],
  ["a list", "[1,2,3]   (empty: [])"],
  ["a list of strings", '["ab","cd"]'],
  ["a grid (list of lists)", "[[1,2],[3,4]]"],
  ["a grid of characters", '[["a","b"],["c","d"]]'],
];

// tree examples for the popup: the list as typed, and what it shows
const TREE_EXAMPLES: [string, string][] = [
  ["[1,2,3]", "1's children come right after it: 2 left, 3 right"],
  ["[1,null,2,3]", "1 has no left child; then 2's children: 3 left, none written for the right"],
  ["[1,2,3,null,4,5]", "a null in the middle: 2 has no left child, 4 is its right"],
  ["[1,2,3,4,null,null,5]", "two nulls in the middle of a row: 2 has no right child and 3 has no left child"],
  ["[5,4,8,11,null,13,4,7,2]", "4's missing right child takes no values, so 13 and 4 belong to 8"],
];

// draws a LeetCode level-order list as a tree, built the same way the debugger builds it;
// nulls that are written in the list show as faint "null" slots
function TreeDiagram({ vals }: { vals: (number | null)[] }) {
  type N = { v: number | null; l: N | null; r: N | null; x: number; d: number };
  const nodes: N[] = vals.map((v) => ({ v, l: null, r: null, x: 0, d: 0 }));
  if (!nodes.length || nodes[0].v === null) return null;
  const queue = [nodes[0]];
  let k = 1;
  for (let q = 0; q < queue.length && k < nodes.length; q++) {
    const cur = queue[q];
    for (const side of ["l", "r"] as const) {
      if (k >= nodes.length) break;
      const child = nodes[k++];
      cur[side] = child;
      if (child.v !== null) queue.push(child);
    }
  }
  // x = in-order position, d = depth
  let pos = 0;
  let depth = 0;
  const place = (n: N | null, d: number) => {
    if (!n) return;
    place(n.l, d + 1);
    n.x = pos++;
    n.d = d;
    depth = Math.max(depth, d);
    place(n.r, d + 1);
  };
  place(nodes[0], 0);
  const gx = 20, gy = 26, pad = 11;
  const cx = (n: N) => pad + n.x * gx;
  const cy = (n: N) => pad + n.d * gy;
  const shown = nodes.filter((n, i) => i === 0 || nodes.some((p) => p.l === n || p.r === n));
  return (
    <svg width={pad * 2 + (pos - 1) * gx} height={pad * 2 + depth * gy} className="my-1 block" role="img" aria-label={`tree ${JSON.stringify(vals)}`}>
      {shown.flatMap((n) =>
        [n.l, n.r].filter((c): c is N => !!c).map((c, j) => (
          <line key={`${n.x}-${j}`} x1={cx(n)} y1={cy(n)} x2={cx(c)} y2={cy(c)} stroke="currentColor"
            strokeOpacity={c.v === null ? 0.25 : 0.6} strokeDasharray={c.v === null ? "2 2" : undefined} />
        )),
      )}
      {shown.map((n) =>
        n.v === null ? (
          <text key={n.x} x={cx(n)} y={cy(n) + 3} textAnchor="middle" fontSize={8} fill="currentColor" fillOpacity={0.45} className="font-mono">null</text>
        ) : (
          <g key={n.x}>
            <circle cx={cx(n)} cy={cy(n)} r={9} fill="hsl(var(--card))" stroke="currentColor" strokeOpacity={0.7} />
            <text x={cx(n)} y={cy(n) + 3.5} textAnchor="middle" fontSize={10} fill="currentColor" className="font-mono">{n.v}</text>
          </g>
        ),
      )}
    </svg>
  );
}

function FormatHelp() {
  const row = (kind: string, ex: string, note?: string) => (
    <span key={kind} className="contents">
      <span className="text-muted-foreground">{kind}</span>
      <span>
        <span className="font-mono">{ex}</span>
        {note && <span className="block text-muted-foreground">{note}</span>}
      </span>
    </span>
  );
  return (
    <span className="group relative inline-block">
      <span tabIndex={0} className="cursor-help font-semibold text-foreground underline decoration-dotted underline-offset-2 outline-none">
        formats and value types
      </span>
      {/* fixed in the middle of the screen, so it never runs off the bottom; it stays open while the pointer is on it */}
      <span className="pointer-events-none invisible fixed left-1/2 top-1/2 z-50 grid max-h-[90vh] w-[64rem] max-w-[95vw] -translate-x-1/2 -translate-y-1/2 grid-cols-1 gap-x-6 gap-y-3 overflow-auto rounded-md border border-border bg-card p-4 text-xs text-foreground opacity-0 shadow-xl transition-opacity group-focus-within:visible group-focus-within:opacity-100 group-hover:pointer-events-auto group-hover:visible group-hover:opacity-100 md:grid-cols-2">
        <span className="block">
          <span className="block font-semibold">Two ways to write test cases</span>
          <span className="mt-1 block text-muted-foreground">1. The problem&apos;s example, as is (a full empty line between test cases):</span>
          <span className="mt-1 block whitespace-pre rounded bg-muted px-2 py-1 font-mono">
            {"Input: nums = [2,7,11,15], target = 9\nOutput: [0,1]\n\nInput: nums = [3,2,4], target = 6\nOutput: [1,2]"}
          </span>
          <span className="mt-2 block text-muted-foreground">2. One value per line, in the order the method takes them (no empty line needed):</span>
          <span className="mt-1 block whitespace-pre rounded bg-muted px-2 py-1 font-mono">{"[2,7,11,15]\n9\n[3,2,4]\n6"}</span>
        </span>
        <span className="block">
          <span className="block font-semibold">How to write each kind of value</span>
          <span className="mt-1 grid grid-cols-[auto_1fr] gap-x-4 gap-y-0.5">
            {FORMAT_EXAMPLES.map(([kind, ex]) => row(kind, ex))}
          </span>
          <span className="mt-3 block font-semibold">Binary trees and linked lists work too</span>
          <span className="mt-1 block text-muted-foreground">
            Write them as lists, the way LeetCode shows them. The real nodes are built for you and passed to your method whenever the
            argument&apos;s type says TreeNode or ListNode (in Python, its type hint, like{" "}
            <span className="font-mono">root: Optional[TreeNode]</span>). A tree or list your method returns is shown as a list again.
          </span>
          <span className="mt-1 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1">
            {row("a linked list (ListNode)", "head = [1,2,3]", "this is 1 → 2 → 3")}
            {row("a list of linked lists", "lists = [[1,4],[2,3]]")}
            {row("an empty tree or list", "root = []")}
          </span>
        </span>
        <span className="block md:col-span-2">
          <span className="block font-semibold">How a binary tree (TreeNode) is written</span>
          <span className="mt-0.5 block text-muted-foreground">
            Read the list left to right. Each real node takes the next two values as its left and right child;{" "}
            <span className="font-mono">null</span> means that child is missing, and a missing child takes no values of its own.
            Nulls at the very end are left off.
          </span>
          <span className="mt-2 flex flex-wrap gap-2">
            {TREE_EXAMPLES.map(([vals, note]) => (
              <span key={vals} className={`block ${JSON.parse(vals).length > 7 ? "w-[12.5rem]" : "w-[9rem]"} grow rounded bg-muted px-2 py-1.5`}>
                <span className="block font-mono">root = {vals}</span>
                <TreeDiagram vals={JSON.parse(vals)} />
                <span className="block text-muted-foreground">{note}</span>
              </span>
            ))}
          </span>
        </span>
      </span>
    </span>
  );
}
