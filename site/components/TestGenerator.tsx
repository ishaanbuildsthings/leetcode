"use client";

// Test generator & shrinker tab: list the parts of one test (a number, a list, a string, a tree, ...) and copy a block
// of Python or C++ that makes one random test from them (lib/test-gen.ts), or one that also finds a test a solution
// fails and shrinks it (lib/test-shrinker.ts).

import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import { Sortable } from "@/components/Sortable";
import { CodeArea, useStripOnPaste } from "@/components/StripDebug";
import {
  DEFAULT_INGREDIENTS,
  KINDS,
  PRESETS,
  allNames,
  changeKind,
  cppProgram,
  makeIngredient,
  preview,
  ORDERS,
  parentsNote,
  ordersFor,
  makeSpot,
  spotsAllowed,
  edgeToggles,
  inputs,
  cppType,
  type Spot,
  isStrict,
  pythonProgram,
  totalKind,
  type Ingredient,
  type Kind,
  type Where,
} from "@/lib/test-gen";
import { cppLeetcodeSolve, cppShrinkFile, joinShrinkFile, pythonShrinkFile, runnableShrinkFile, type Judge, type ShrinkFile } from "@/lib/test-shrinker";

type Lang = "py" | "cpp";
const noSubscribe = () => () => {};

export function TestGenerator() {
  const [items, setItems] = useState<Ingredient[]>(DEFAULT_INGREDIENTS);
  const [lang, setLang] = useState<Lang>("py");
  const [shrink, setShrink] = useState(true);
  const [judge, setJudge] = useState<Judge>("brute");
  const [leetcode, setLeetcode] = useState(false); // the solution is a LeetCode class Solution
  const [failures, setFailures] = useState("1"); // how many different smallest failing tests the shrinker looks for
  const [beforeExample, setBeforeExample] = useState<Ingredient[] | null>(null); // the form the example replaced (null: no example)
  // a new language / mode empties the Run it here boxes (the panel starts over), and undoes a loaded example
  const newMode = <T,>(set: (v: T) => void) => (v: T) => {
    if (beforeExample) setItems(beforeExample);
    setBeforeExample(null);
    set(v);
  };
  const [view, setView] = useState<"run" | "code">("run"); // shrink mode on localhost: run it on the page, or the file to copy
  const [seed, setSeed] = useState(0); // bump to re-roll the preview
  const [copied, setCopied] = useState<string | null>(null);

  // every change goes through edit: f gets the field with this id (at any depth) and returns its new version
  const edit = (id: number, f: (it: Ingredient) => Ingredient) => setItems((xs) => mapTree(xs, id, f));
  const ops: Ops = {
    update: (id, patch) => edit(id, (it) => ({ ...it, ...patch })),
    setKind: (id, kind, where) => edit(id, (it) => changeKind(it, kind, where, allNames(items))),
    setParts: (id, parts) => edit(id, (it) => ({ ...it, of: parts })),
    addPart: (id) => edit(id, (it) => ({ ...it, of: [...it.of, makeIngredient("number", allNames(items), "part")] })),
    removePart: (id, partId) => edit(id, (it) => ({ ...it, of: it.of.filter((p) => p.id !== partId) })),
  };
  const remove = (id: number) => setItems((xs) => xs.filter((x) => x.id !== id));
  const move = (i: number, d: number) =>
    setItems((xs) => {
      const j = i + d;
      if (j < 0 || j >= xs.length) return xs;
      const ys = [...xs];
      [ys[i], ys[j]] = [ys[j], ys[i]];
      return ys;
    });
  // the sample is random, so it is only drawn in the browser (a server-drawn one wouldn't match)
  const inBrowser = useSyncExternalStore(noSubscribe, () => true, () => false);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const pv = useMemo(() => (inBrowser ? preview(items) : { lines: [], errors: new Map<number, string>() }), [items, seed, inBrowser]);
  // what gets copied: a function that returns one random test, or a whole file that finds and shrinks a failing one
  const failureCount = Math.min(20, Math.max(1, Math.floor(Number(failures)) || 1)); // (blank or nonsense: 1)
  const file = shrink ? (lang === "py" ? pythonShrinkFile : cppShrinkFile)(items, judge, leetcode, failureCount) : null;
  const block = file ? joinShrinkFile(file) : (lang === "py" ? pythonProgram : cppProgram)(items);
  const runHere = !!file && inBrowser && LOCAL_HOSTS.has(window.location.hostname); // (the tabs: localhost only)

  const copy = (what: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(what);
    setTimeout(() => setCopied(null), 1200);
  };

  return (
    <div className="mt-4 flex flex-col gap-6 lg:flex-row">
      {/* ---- left: the ingredients ---- */}
      <div className="flex w-full flex-col gap-3 lg:w-[560px] lg:shrink-0">
        {shrink && <OwnRules lang={lang} />}
        {shrink && (
          <div className="rounded-md border border-amber-500/50 bg-amber-500/5 p-2.5 text-xs text-amber-700">
            <span className="font-semibold">Order of fields matters for the shrinker; names don&apos;t.</span> The top-level fields
            must be in the same order as the arguments of {leetcode ? "your method" : <span className="font-mono">solve</span>} and{" "}
            <span className="font-mono">{judge}</span>; their names can be anything.
          </div>
        )}
        <Sortable
          items={items}
          id={(it) => it.id}
          onReorder={setItems}
          render={(it, handle, i) => (
            <Card
              it={it}
              where="top"
              shrink={shrink}
              handle={<Handle {...handle} />}
              errors={pv.errors}
              ops={ops}
              remove={() => remove(it.id)}
              up={i > 0 ? () => move(i, -1) : undefined}
              down={i < items.length - 1 ? () => move(i, 1) : undefined}
            />
          )}
        />
        <div className="flex flex-wrap items-center gap-1.5 text-xs">
          <span className="text-muted-foreground">add:</span>
          {PRESETS.map((p) => (
            <button
              key={p.label}
              onClick={() => setItems((xs) => [...xs, p.make(allNames(xs))])}
              className="rounded border border-border px-2 py-0.5 hover:bg-muted"
            >
              + {p.label}
            </button>
          ))}
        </div>
      </div>

      {/* ---- right: code + preview ---- */}
      <div className="flex min-w-0 flex-1 flex-col gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <Toggle value={lang} onChange={newMode(setLang)} options={[["py", "Python"], ["cpp", "C++"]]} />
          <Toggle
            value={shrink ? "shrink" : "gen"}
            onChange={(v) => setShrink(v === "shrink")}
            options={[["gen", "generator"], ["shrink", "generator + shrinker"]]}
          />
          {shrink && (
            <Toggle
              value={judge}
              onChange={newMode(setJudge)}
              options={[["brute", "one right answer: brute force"], ["checker", "many right answers: checker"]]}
            />
          )}
          {shrink && (
            <Toggle
              value={leetcode ? "lc" : "plain"}
              onChange={(v) => newMode(setLeetcode)(v === "lc")}
              options={[["plain", "solve function"], ["lc", "LeetCode class Solution"]]}
            />
          )}
          {shrink && (
            <span className="flex items-center gap-1.5 text-xs text-muted-foreground" title="After the first failing test, it keeps looking for ones that fail in a different way (too high instead of too low, a crash, ...), or else other tests that fail the same way">
              failing tests to find:
              <input
                type="number"
                min={1}
                max={20}
                value={failures}
                onChange={(e) => setFailures(e.target.value)}
                className={`${input} w-14`}
              />
            </span>
          )}
        </div>
        {shrink && leetcode && (
          <p className="text-xs text-muted-foreground">
            LeetCode mode: <span className="font-mono">ListNode</span> and <span className="font-mono">TreeNode</span> are not supported.{" "}
            {lang === "py" ? (
              <>
                <span className="font-mono">sortedcontainers</span> (SortedList, SortedDict, SortedSet) is supported.
              </>
            ) : null}
          </p>
        )}
        {runHere && (
          <div className="flex gap-4 border-b border-border text-sm">
            {([["run", "Run it here"], ["code", "Code"]] as const).map(([v, label]) => (
              <button
                key={v}
                onClick={() => setView(v)}
                className={`-mb-px border-b-2 px-1 pb-1.5 font-semibold ${view === v ? "border-[hsl(var(--primary))] text-foreground" : "border-transparent text-muted-foreground hover:text-foreground"}`}
              >
                {label}
              </button>
            ))}
          </div>
        )}
        {/* (kept mounted when hidden, so the pasted code and output stay) */}
        {runHere && file && (
          <div className={view === "run" ? "" : "hidden"}>
            <RunHere
              key={`${lang} ${leetcode} ${judge}`}
              file={file}
              items={items}
              lang={lang}
              leetcode={leetcode}
              judge={judge}
              exampleOn={!!beforeExample}
              setExample={(on) => {
                if (on) {
                  setBeforeExample(items);
                  setItems(exampleForm());
                } else if (beforeExample) {
                  setItems(beforeExample);
                  setBeforeExample(null);
                }
              }}
            />
          </div>
        )}
        {shrink && (!runHere || view === "code") && (
          <p className="text-xs text-muted-foreground">
            Run from a terminal:{" "}
            {lang === "py" ? (
              <>
                <span className="font-mono text-foreground">python3 fileNameHere.py</span> or{" "}
                <span className="font-mono text-foreground">pypy3 fileNameHere.py</span>
              </>
            ) : (
              <span className="font-mono text-foreground">g++ -std={leetcode ? "c++23" : "c++17"} -O2 fileNameHere.cpp -o shrink && ./shrink</span>
            )}
            .
          </p>
        )}
        {(!runHere || view === "code") && (
          <CodeBox
            code={file ? file.fillIn : block}
            folded={file?.gen}
            hidden={file?.machinery}
            after={file?.run}
            copied={copied === "block"}
            onCopy={() => copy("block", block)}
            tall
          />
        )}

        <div className="rounded-md border border-border bg-card p-3">
          <div className="mb-1 flex items-center gap-2 text-xs text-muted-foreground">
            a sample test
            <button onClick={() => setSeed((s) => s + 1)} className="rounded border border-border px-2 py-0.5 hover:bg-muted">
              another
            </button>
          </div>
          {pv.lines.length === 0 ? (
            <p className="text-xs text-muted-foreground">Nothing to show yet.</p>
          ) : (
            <pre className="max-h-64 overflow-auto whitespace-pre-wrap break-all font-mono text-xs text-foreground">
              {pv.lines
                .map((l) => `${l.name} = ${l.text.length > 3000 ? l.text.slice(0, 3000) + " …" : l.text}${l.helper ? "  # not a top level input" : ""}`)
                .join("\n")}
            </pre>
          )}
          {pv.errors.size > 0 && <p className="mt-1 text-xs text-red-600">Fix the red parts on the left; they are left out above.</p>}
        </div>
      </div>
    </div>
  );
}

const LOCAL_HOSTS = new Set(["localhost", "127.0.0.1", "[::1]"]);

// The "example" button: house robber (most money from houses in a row, never two side by side), with a greedy that's
// wrong on purpose, so Run finds a failing test. Its form: n (not an input), then nums, n numbers from 1 to 10
const exampleForm = (): Ingredient[] => {
  const taken = new Set<string>();
  return [
    makeIngredient("number", taken, "top", { name: "n", lo: "1", hi: "8", helper: true }),
    makeIngredient("list", taken, "top", { name: "nums", len: "n", of: [makeIngredient("number", taken, "item", { lo: "1", hi: "10" })] }),
  ];
};
const fitsExample = (items: Ingredient[]) => {
  const ins = inputs(items);
  return ins.length === 1 && ins[0].kind === "list" && ins[0].of[0]?.kind === "number";
};
const EXAMPLE = {
  py: {
    solve: (name: string) => `def solve(${name}):
    # wrong on purpose: takes every other house
    return max(sum(${name}[0::2]), sum(${name}[1::2]))`,
    lc: (name: string) => `class Solution:
    def rob(self, ${name}: List[int]) -> int:
        # wrong on purpose: takes every other house
        return max(sum(${name}[0::2]), sum(${name}[1::2]))`,
    brute: (name: string) => `def brute(${name}):
    best = 0
    for mask in range(1 << len(${name})):  # every set of houses
        if mask & (mask >> 1) == 0:  # no two side by side
            best = max(best, sum(x for i, x in enumerate(${name}) if mask >> i & 1))
    return best`,
    checker: (name: string, lc: boolean) => `def checker(${name}):
    answer = ${lc ? "Solution().rob" : "solve"}(${name})
    best = 0
    for mask in range(1 << len(${name})):  # every set of houses
        if mask & (mask >> 1) == 0:  # no two side by side
            best = max(best, sum(x for i, x in enumerate(${name}) if mask >> i & 1))
    return answer == best`,
  },
  cpp: {
    solve: (name: string) => `long long solve(vector<int> ${name}) {
    // wrong on purpose: takes every other house
    long long even = 0, odd = 0;
    for (int i = 0; i < (int)${name}.size(); i++) (i % 2 ? odd : even) += ${name}[i];
    return max(even, odd);
}`,
    lc: (name: string) => `class Solution {
public:
    int rob(vector<int>& ${name}) {
        // wrong on purpose: takes every other house
        int even = 0, odd = 0;
        for (int i = 0; i < (int)${name}.size(); i++) (i % 2 ? odd : even) += ${name}[i];
        return max(even, odd);
    }
};`,
    brute: (name: string) => `long long brute(vector<int> ${name}) {
    int n = ${name}.size();
    long long best = 0;
    for (int mask = 0; mask < (1 << n); mask++) {  // every set of houses
        if (mask & (mask >> 1)) continue;  // two side by side
        long long sum = 0;
        for (int i = 0; i < n; i++) if (mask >> i & 1) sum += ${name}[i];
        best = max(best, sum);
    }
    return best;
}`,
    checker: (name: string, lc: boolean) => `bool checker(vector<int> ${name}) {
    auto answer = ${lc ? "Solution().rob" : "solve"}(${name});
    int n = ${name}.size();
    long long best = 0;
    for (int mask = 0; mask < (1 << n); mask++) {  // every set of houses
        if (mask & (mask >> 1)) continue;  // two side by side
        long long sum = 0;
        for (int i = 0; i < n; i++) if (mask >> i & 1) sum += ${name}[i];
        best = max(best, sum);
    }
    return answer == best;
}`,
  },
};
const exampleCode = (lang: Lang, leetcode: boolean, judge: Judge, name: string) => {
  const ex = EXAMPLE[lang];
  return {
    solution: leetcode ? ex.lc(name) : ex.solve(name),
    judge: judge === "brute" ? ex.brute(name) : ex.checker(name, leetcode),
  };
};

// Runs the file on this computer through the local runner (scripts/local-runner.mjs, started with npm run runner):
// real pypy3 / g++, with the pasted code in place of the stubs. Only on a localhost page; nothing is saved.
function RunHere({
  file,
  items,
  lang,
  leetcode,
  judge,
  exampleOn,
  setExample,
}: {
  file: ShrinkFile;
  items: Ingredient[];
  lang: Lang;
  leetcode: boolean;
  judge: Judge;
  exampleOn: boolean; // the example is loaded (the button clears it)
  setExample: (on: boolean) => void; // sets the form to the example's, or back to the one before
}) {
  const [runner, setRunner] = useState<{ state: "checking" | "off" | "on"; port?: number; token?: string; pythons?: string[]; gxx?: string | null }>({
    state: "checking",
  });
  const [solution, setSolution] = useState("");
  const [judgeCode, setJudgeCode] = useState("");
  const [python, setPython] = useState("");
  const [output, setOutput] = useState("");
  const [running, setRunning] = useState<AbortController | null>(null);

  const connect = async () => {
    setRunner({ state: "checking" });
    try {
      const { port, token } = await (await fetch("/api/local-runner", { cache: "no-store" })).json();
      if (!port) return setRunner({ state: "off" });
      const info = await (await fetch(`http://127.0.0.1:${port}/info`, { method: "POST", headers: { "x-runner-token": token } })).json();
      setRunner({ state: "on", port, token, ...info });
      setPython((p) => (info.pythons.includes(p) ? p : info.pythons[0] ?? ""));
    } catch {
      setRunner({ state: "off" });
    }
  };
  useEffect(() => {
    connect();
  }, []);
  useEffect(() => () => running?.abort(), [running]); // (a new mode starts the panel over: stop a run in progress)

  const py = lang === "py";
  const solveLine = !py && leetcode ? cppLeetcodeSolve(items, solution) : "";
  // the names the shrinker calls: is each one in what was pasted?
  const defines = (code: string, name: string) =>
    py ? new RegExp(`^\\s*(def\\s+${name}\\s*\\(|${name}\\s*=)`, "m").test(code) : new RegExp(`\\b${name}\\s*(\\(|=)`).test(code);
  const solutionMissing = !!solution.trim() && (leetcode ? !/\bclass\s+Solution\b/.test(solution) : !defines(solution, "solve"));
  const judgeMissing = !!judgeCode.trim() && !defines(judgeCode, judge);
  const problem =
    !solution.trim() || !judgeCode.trim() ? "empty" : // (Run stays off; nothing to say)
    solutionMissing ? (leetcode ? "no class Solution found" : "no function named solve found") :
    judgeMissing ? `no function named ${judge} found` :
    solveLine === null ? "couldn't find your method in class Solution (after public:)" :
    py && !python ? "no Python found" :
    !py && !runner.gxx ? "no g++ found: brew install gcc" : null;

  const run = async () => {
    if (problem || runner.state !== "on") return; // (also when a box is empty)
    const stop = new AbortController();
    setRunning(stop);
    setOutput("");
    try {
      const code = runnableShrinkFile(file, [solution, solveLine, judgeCode].filter(Boolean).join("\n\n"));
      const res = await fetch(`http://127.0.0.1:${runner.port}/run`, {
        method: "POST",
        headers: { "content-type": "application/json", "x-runner-token": runner.token! },
        body: JSON.stringify({ lang, python, std: leetcode ? "c++23" : "c++17", code }),
        signal: stop.signal,
      });
      const reader = res.body!.getReader();
      const text = new TextDecoder();
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        setOutput((o) => o + text.decode(value, { stream: true }));
      }
    } catch (err) {
      setOutput((o) => o + (stop.signal.aborted ? "\n[stopped]\n" : `\n[lost the local runner: ${err}]\n`));
      if (!stop.signal.aborted) connect();
    } finally {
      setRunning(null);
    }
  };

  // the hints follow the form: its top-level fields, in order, are the inputs
  const names = inputs(items).map((it) => it.name);
  const args = names.join(", ");
  const params = inputs(items).map((it) => `${cppType(it)} ${it.name}`).join(", ");
  const example = fitsExample(items) ? exampleCode(lang, leetcode, judge, names[0]) : null; // (shown as the hints when the form fits)
  const toggleExample = () => {
    running?.abort();
    const code = exampleOn ? { solution: "", judge: "" } : exampleCode(lang, leetcode, judge, "nums");
    setExample(!exampleOn);
    setSolution(code.solution);
    setJudgeCode(code.judge);
    setOutput("");
  };
  const solutionHint = example ? example.solution : py
    ? leetcode ? `class Solution:\n    def yourMethod(self${args ? ", " + args : ""}):\n        ...` : `def solve(${args}):\n    ...`
    : leetcode ? `class Solution {\npublic:\n    long long yourMethod(${params}) {\n        ...\n    }\n};` : `long long solve(${params}) {\n    ...\n}`;
  const judgeHint = example
    ? example.judge
    : judge === "brute"
      ? py ? `def brute(${args}):\n    ...  # slow but right` : `long long brute(${params}) {\n    ...  // slow but right\n}`
      : py ? `def checker(${args}):\n    answer = ${leetcode ? "Solution().yourMethod" : "solve"}(${args})\n    return ...  # True if it's right`
        : `bool checker(${params}) {\n    auto answer = ${leetcode ? "Solution().yourMethod" : "solve"}(${args});\n    return ...;  // true if it's right\n}`;
  const box = { size: "h-36", text: "text-xs leading-relaxed", pad: 8 };
  const strip = useStripOnPaste();

  return (
    <div className="flex flex-col gap-2 rounded-md border border-border bg-card p-3 text-xs">
      <div className="flex flex-wrap items-center gap-2">
        <span className="text-muted-foreground">
          {runner.state === "checking"
            ? "looking for the backend…"
            : runner.state === "on"
              ? `runs on the backend (${py ? runner.pythons?.join(", ") || "no Python" : runner.gxx || "no g++"})`
              : null}
        </span>
        {runner.state === "off" && (
          <span className="text-muted-foreground">
            The backend isn&apos;t running: start the site with <span className="font-mono text-foreground">npm run dev</span> (or only the backend
            with <span className="font-mono text-foreground">npm run runner</span>), then{" "}
            <button onClick={connect} className="rounded border border-border px-1.5 hover:bg-muted">
              check again
            </button>
          </span>
        )}
      </div>
      {runner.state === "on" && (
        <>
          <div className="grid gap-2 md:grid-cols-2">
            <label className="flex flex-col gap-1">
              <span className="text-muted-foreground">
                {leetcode ? (
                  <>
                    your LeetCode <span className="font-mono font-bold text-foreground">class Solution</span>, as is. Its method can be called
                    anything: the harness finds it (the first {lang === "cpp" ? "public " : ""}one that takes as many arguments as there are fields).
                    Argument order must match the fields, but names can be different.
                  </>
                ) : (
                  <>
                    solution, named <span className="font-mono font-bold text-foreground">solve</span>. It must return the answer, not print it.
                    Argument order must match the fields, but names can be different.
                  </>
                )}
              </span>
              <CodeArea value={solution} onChange={setSolution} onPaste={(e) => strip.paste(e, solution, setSolution, lang, leetcode)} placeholder={solutionHint} {...box} />
            </label>
            <label className="flex flex-col gap-1">
              <span className="text-muted-foreground">
                {judge === "brute" ? "brute force" : "checker"}, named <span className="font-mono font-bold text-foreground">{judge}</span>.{" "}
                {judge === "brute" ? "It must return the answer, not print it." : `It must return ${py ? "True" : "true"} if the answer is right.`} Argument
                order must match the fields, but names can be different.
              </span>
              <CodeArea value={judgeCode} onChange={setJudgeCode} onPaste={(e) => strip.paste(e, judgeCode, setJudgeCode, lang, leetcode)} placeholder={judgeHint} {...box} />
            </label>
          </div>
          {strip.checks(lang, leetcode, false)}
          <div className="flex flex-wrap items-center gap-2">
            {running ? (
              <>
                <button onClick={() => running.abort()} className="rounded border border-border px-3 py-1 font-semibold hover:bg-muted">
                  Stop
                </button>
                <Elapsed />
              </>
            ) : (
              <button
                onClick={run}
                disabled={!!problem}
                className="rounded bg-[hsl(var(--primary))] px-3 py-1 font-semibold text-white disabled:opacity-40"
              >
                Run
              </button>
            )}
            <button
              onClick={toggleExample}
              className="rounded border border-border px-2 py-1 hover:bg-muted"
              title={
                exampleOn
                  ? "Empties both boxes and puts the form back the way it was before the example"
                  : "Sets the form and both boxes to a small example (house robber, with a greedy that's wrong on purpose). Then press Run."
              }
            >
              {exampleOn ? "clear" : "example"}
            </button>
            {py && (runner.pythons?.length ?? 0) > 1 && (
              <Toggle value={python} onChange={setPython} options={runner.pythons!.map((p) => [p, p] as [string, string])} />
            )}
            {problem && problem !== "empty" && <span className="font-semibold text-red-600">{problem}</span>}
            {!py && leetcode && solveLine && <span className="font-mono text-muted-foreground">{solveLine.replace(/^auto solve\([^)]*\)/, "solve")}</span>}
          </div>
          {(output || running) && <RunOutput text={output || "starting…"} />}
        </>
      )}
    </div>
  );
}

// The run's output. With several failing tests, each gets its own card (the shrinker prints a "=== failing test 2 of
// 5 ===" line above each, then how it fails); the lines between them ("looking for a different failing test...") are grey
const DIVIDER = /^=+ (failing test \d+ of \d+(?: \(the smallest\))?) =+$/;
function RunOutput({ text }: { text: string }) {
  const lines = text.split("\n");
  if (!lines.some((l) => DIVIDER.test(l))) {
    return <pre className="max-h-[32rem] overflow-auto whitespace-pre-wrap rounded border border-border bg-background p-2 font-mono text-xs">{text}</pre>;
  }
  type Part = { kind: "note"; text: string } | { kind: "test"; title: string; why: string; body: string[] };
  const parts: Part[] = [];
  let card: Extract<Part, { kind: "test" }> | null = null;
  let foundWith: string[] = []; // "(found with an edge case: ...)" lines come just before their test's divider
  for (const line of lines) {
    const m = line.match(DIVIDER);
    if (m) {
      card = { kind: "test", title: m[1], why: "", body: [...foundWith] };
      foundWith = [];
      parts.push(card);
    } else if (!card && line.startsWith("(found with an edge case")) {
      foundWith.push(line);
    } else if (/^=+$/.test(line) || (!line.trim() && !card)) {
      continue;
    } else if (/^(looking for|no other different)/.test(line)) {
      card = null;
      parts.push({ kind: "note", text: line });
    } else if (card && !card.why) card.why = line;
    else if (card) card.body.push(line);
    else parts.push({ kind: "note", text: line });
  }
  return (
    <div className="flex max-h-[32rem] flex-col gap-2 overflow-auto">
      {parts.map((p, i) =>
        p.kind === "note" ? (
          <div key={i} className="font-mono text-xs text-muted-foreground">
            {p.text}
          </div>
        ) : (
          <div key={i} className="overflow-hidden rounded border border-red-300 bg-background">
            <div className="flex flex-wrap items-baseline gap-x-2 border-b border-red-200 bg-red-50 px-2 py-1">
              <span className="font-semibold text-red-700">{p.title[0].toUpperCase() + p.title.slice(1)}</span>
              <span className="text-red-600">{p.why}</span>
            </div>
            <pre className="whitespace-pre-wrap p-2 font-mono text-xs">{p.body.join("\n").trim()}</pre>
          </div>
        ),
      )}
    </div>
  );
}

// a spinner and the seconds since it appeared (while a run is going)
function Elapsed() {
  const [start] = useState(() => Date.now());
  const [now, setNow] = useState(start);
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 250);
    return () => clearInterval(timer);
  }, []);
  return (
    <span className="flex items-center gap-1.5 text-muted-foreground">
      <span className="inline-block h-3 w-3 animate-spin rounded-full border-2 border-current border-t-transparent" />
      running {Math.floor((now - start) / 1000)}s
    </span>
  );
}

function Toggle<T extends string>({ value, onChange, options }: { value: T; onChange: (v: T) => void; options: [T, string][] }) {
  return (
    <div className="flex overflow-hidden rounded-md border border-border text-xs">
      {options.map(([v, label]) => (
        <button
          key={v}
          onClick={() => onChange(v)}
          aria-pressed={value === v}
          className={`px-2.5 py-1 ${value === v ? "bg-[hsl(var(--primary))] text-white" : "hover:bg-muted"}`}
        >
          {label}
        </button>
      ))}
    </div>
  );
}

// shrinker only: the test generator can be edited, and a test can be skipped
function OwnRules({ lang }: { lang: Lang }) {
  const py = lang === "py";
  const snippet = py
    ? "def gen_test(rand):\n    # your own logic, e.g. r = rand.number(l, n)\n    # skip an invalid test: if sum(A) > 25: raise ValueError"
    : 'auto genTest = [](auto& rand) {\n    // your own logic, e.g. auto r = rand.number(l, n);\n    // skip an invalid test: if (sum > 25) throw invalid_argument("skip");';
  return (
    <div className="flex flex-col gap-1.5 rounded-md border border-red-600/40 p-2.5 text-xs text-red-600">
      <p>
        <span className="font-semibold">You can edit the generated tests.</span> Edit the test generator with your own logic if needed.
        Every random choice must come from <span className="font-mono">rand</span> (like{" "}
        <span className="font-mono">rand.number</span>, <span className="font-mono">rand.numbers</span>,{" "}
        <span className="font-mono">rand.tree</span>), never from {py ? <span className="font-mono">random</span> : <span className="font-mono">rng</span>}, or
        the shrinker can&apos;t shrink it. You can also{" "}
        {py ? (
          <>
            raise a <span className="font-mono">ValueError</span>
          </>
        ) : (
          <>
            throw <span className="font-mono">invalid_argument</span>
          </>
        )}{" "}
        to skip a test, and the shrinker will just make a new one, though you probably won&apos;t need this, since you can edit the
        logic to make a valid test yourself.
      </p>
      <pre className="rounded bg-red-600/5 px-2 py-1 font-mono">{snippet}</pre>
    </div>
  );
}

// folded: code you may want to edit, folded until opened; hidden: code in the middle you never touch, folded too;
// after: code shown below it. All of it is copied
function CodeBox({
  code,
  folded,
  hidden,
  after,
  copied,
  onCopy,
  tall,
}: {
  code: string;
  folded?: string;
  hidden?: string;
  after?: string;
  copied: boolean;
  onCopy: () => void;
  tall?: boolean;
}) {
  return (
    <div>
      <div className="mb-1 flex items-center gap-2 text-xs text-muted-foreground">
        <button onClick={onCopy} className="ml-auto rounded border border-border px-2 py-0.5 text-foreground hover:bg-muted">
          {copied ? "copied" : hidden ? "copy whole file" : "copy"}
        </button>
      </div>
      <div className={`overflow-auto rounded-md border border-border bg-card p-3 font-mono text-xs text-foreground ${tall ? `${hidden ? "max-h-[70vh]" : "max-h-[50vh]"} min-h-24` : ""}`}>
        <pre>{code || " "}</pre>
        {folded && (
          <details open className="my-4 rounded border border-dashed border-foreground/40 px-2 py-1">
            <summary className="cursor-pointer font-semibold text-foreground hover:text-foreground/80">
              the random test generator (included when you copy): edit it following the red note on the left
            </summary>
            <pre className="mt-2">{folded}</pre>
          </details>
        )}
        {hidden && (
          <details className="my-4 rounded border border-dashed border-border px-2 py-1">
            <summary className="cursor-pointer text-muted-foreground hover:text-foreground">
              the shrinker itself, {hidden.split("\n").length} lines you never touch (included when you copy)
            </summary>
            <pre className="mt-2">{hidden}</pre>
          </details>
        )}
        {after && <pre>{after}</pre>}
      </div>
    </div>
  );
}

const input = "rounded border border-border bg-background px-1.5 py-0.5 font-mono text-xs text-foreground";

function Field({ label, value, onChange, width = "w-16", placeholder }: { label: string; value: string; onChange: (v: string) => void; width?: string; placeholder?: string }) {
  return (
    <label className="flex items-center gap-1 text-xs text-muted-foreground">
      {label}
      <input value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} spellCheck={false} className={`${input} ${width}`} />
    </label>
  );
}

function Check({ label, checked, onChange, title }: { label: string; checked: boolean; onChange: (v: boolean) => void; title?: string }) {
  return (
    <label className="flex items-center gap-1 text-xs text-muted-foreground" title={title}>
      <input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      {label}
    </label>
  );
}

type Ops = {
  update: (id: number, patch: Partial<Ingredient>) => void;
  setKind: (id: number, kind: Kind, where: Where) => void;
  setParts: (id: number, parts: Ingredient[]) => void;
  addPart: (id: number) => void;
  removePart: (id: number, partId: number) => void;
};

// the fields with the one with this id (at any depth) replaced by f(it)
function mapTree(items: Ingredient[], id: number, f: (it: Ingredient) => Ingredient): Ingredient[] {
  return items.map((it) => (it.id === id ? f(it) : it.of.length ? { ...it, of: mapTree(it.of, id, f) } : it));
}

function Handle(props: { "data-drag-handle": true }) {
  return (
    <span
      {...props}
      title="drag to reorder"
      className="cursor-grab touch-none select-none px-0.5 text-muted-foreground hover:text-foreground active:cursor-grabbing"
    >
      ⋮⋮
    </span>
  );
}

function Choice<T extends string>({ value, onChange, options, title }: { value: T; onChange: (v: T) => void; options: [T, string][]; title?: string }) {
  return (
    <select value={value} onChange={(e) => onChange(e.target.value as T)} title={title} className={`${input} font-sans`}>
      {options.map(([v, label]) => (
        <option key={v} value={v}>
          {label}
        </option>
      ))}
    </select>
  );
}

// a field can be distinct when its items can be told apart simply: numbers, strings, tuples of those
const canBeDistinct = (item?: Ingredient) =>
  !!item && (item.kind === "number" || item.kind === "string" || (item.kind === "tuple" && item.of.every((p) => p.kind === "number" || p.kind === "string")));

// one field; a list shows its item inside it, a tuple its parts (both are cards too)
// shrink mode: the edge cases this field can lean to. Folded to one line ("all on"); open it to turn some off
function EdgeCases({ it, parent, update }: { it: Ingredient; parent?: Ingredient; update: (p: Partial<Ingredient>) => void }) {
  const [open, setOpen] = useState(false);
  const toggles = edgeToggles(it, parent);
  if (!toggles.length) return null;
  const off = (it.edgeOff ?? []).filter((id) => toggles.some((t) => t.id === id));
  return (
    <div className="mt-1.5 flex flex-wrap items-center gap-1 text-[11px]">
      <button
        onClick={() => setOpen(!open)}
        className="text-muted-foreground hover:text-foreground"
        title="About 1 in 4 tests, one or two fields lean to one of their edge cases. Open to turn some off for this field."
      >
        {open ? "▾" : "▸"} edge cases: {off.length ? `${toggles.length - off.length} of ${toggles.length} on` : "all on"}
      </button>
      {open &&
        toggles.map((t) => {
          const on = !off.includes(t.id);
          return (
            <button
              key={t.id}
              onClick={() => update({ edgeOff: on ? [...off, t.id] : off.filter((x) => x !== t.id) })}
              className={`rounded border px-1.5 leading-5 ${on ? "border-[hsl(var(--primary))] bg-[hsl(var(--primary))] text-white" : "border-border text-muted-foreground line-through hover:bg-muted"}`}
              title={on ? "on: click to turn it off" : "off: click to turn it back on"}
            >
              {t.label}
            </button>
          );
        })}
    </div>
  );
}

function Card({
  it,
  where,
  parent,
  shrink,
  handle,
  errors,
  ops,
  remove,
  up,
  down,
}: {
  it: Ingredient;
  where: Where;
  parent?: Ingredient; // the list or tuple it's inside
  shrink: boolean;
  handle?: React.ReactNode;
  errors: Map<number, string>;
  ops: Ops;
  remove?: () => void;
  up?: () => void;
  down?: () => void;
}) {
  const update = (p: Partial<Ingredient>) => ops.update(it.id, p);
  const error = errors.get(it.id);
  const zero = (
    <div className="flex overflow-hidden rounded border border-border text-xs">
      {([true, false] as const).map((z) => (
        <button
          key={String(z)}
          onClick={() => update({ zero: z })}
          className={`px-2 py-0.5 ${it.zero === z ? "bg-[hsl(var(--primary))] text-white" : "text-muted-foreground hover:bg-muted"}`}
        >
          {z ? "0-indexed" : "1-indexed"}
        </button>
      ))}
    </div>
  );
  const weights = (
    <>
      <Choice
        value={it.edgeAs}
        onChange={(v) => update({ edgeAs: v })}
        options={[["list", "each edge a list"], ["tuple", "each edge a tuple"]]}
        title="how one edge is written"
      />
      <Check label="weighted" checked={it.weighted} onChange={(v) => update({ weighted: v })} title="each edge also gets a random weight" />
      {it.weighted && (
        <>
          <Field label="weight from" value={it.lo} onChange={(v) => update({ lo: v })} width="w-12" />
          <Field label="to" value={it.hi} onChange={(v) => update({ hi: v })} width="w-12" />
        </>
      )}
    </>
  );
  const wrap = (inside: string) => (it.edgeAs === "tuple" ? `(${inside})` : `[${inside}]`);
  const note =
    it.kind === "string" && it.text === "brackets"
      ? `each open bracket followed by its close: "()" gives strings like (()()), "()[]" mixes both kinds, like ([])()`
      : it.kind === "tree"
      ? it.parents
        ? parentsNote(it)
        : `a list of ${wrap(`node1, node2${it.weighted ? ", weight" : ""}`)} edges`
      : it.kind === "graph"
        ? `a list of ${wrap(`${it.direction === "undirected" ? "node1, node2" : "nodeFrom, nodeTo"}${it.weighted ? ", weight" : ""}`)} edges; ${[
            it.direction === "dag" ? "following them never comes back to a node" : it.direction === "directed" ? "there can be cycles" : "",
            it.direction === "dag" ? "" : it.loops ? "an edge can go from a node to itself" : "no edge from a node to itself",
            it.repeats ? "the same edge can come up twice" : it.direction === "directed" ? "never the same pair twice (either way round)" : "never the same edge twice",
          ]
            .filter(Boolean)
            .join(", ")}`
        : null;

  return (
    <div className={`rounded-md border p-2.5 ${where === "top" ? "bg-card" : "bg-background"} ${error ? "border-red-400" : "border-border"}`}>
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
        {handle}
        {where !== "item" && (
          <>
            <input
              value={it.name}
              onChange={(e) => update({ name: e.target.value })}
              spellCheck={false}
              className={`${input} w-20 font-semibold`}
              title="its name in the code"
            />
            <span className="text-xs text-muted-foreground">=</span>
          </>
        )}
        <select
          value={it.kind}
          onChange={(e) => ops.setKind(it.id, e.target.value as Kind, where)}
          title="what this field is"
          className={`${input} font-sans font-semibold`}
        >
          {KINDS.filter((k) => k.where.includes(where)).map((k) => (
            <option key={k.kind} value={k.kind}>
              {k.label}
            </option>
          ))}
        </select>

        {it.kind === "number" && (
          <>
            <Field label="from" value={it.lo} onChange={(v) => update({ lo: v })} />
            <Field label="to" value={it.hi} onChange={(v) => update({ hi: v })} />
          </>
        )}
        {it.kind === "list" && (
          <>
            <Field label="length" value={it.len} onChange={(v) => update({ len: v })} />
            {totalKind(it) && (
              <>
                <Field
                  label={totalKind(it) === "sum" ? "sum at least" : "total length at least"}
                  value={it.totalMin}
                  onChange={(v) => update({ totalMin: v })}
                  width="w-20"
                  placeholder="no limit"
                />
                <Field label={totalKind(it) === "sum" ? "sum at most" : "total length at most"} value={it.total} onChange={(v) => update({ total: v })} width="w-20" placeholder="no limit" />
              </>
            )}
            <Choice
              value={it.order}
              onChange={(v) => update(isStrict(v) ? { order: v, distinct: true } : { order: v })}
              options={
                // (an order that no longer fits, after the item changed, stays visible so it can be changed)
                ordersFor(it.of[0]).some(([o]) => o === it.order) ? ordersFor(it.of[0]) : [...ordersFor(it.of[0]), ORDERS.find(([o]) => o === it.order)!]
              }
              title="the order of the items"
            />
            {canBeDistinct(it.of[0]) && !isStrict(it.order) && (
              <Check label="distinct" checked={it.distinct} onChange={(v) => update({ distinct: v })} title="no item twice" />
            )}
          </>
        )}
        {it.kind === "string" && (
          <>
            <Field label="length" value={it.len} onChange={(v) => update({ len: v })} />
            <Choice
              value={it.text}
              onChange={(v) => update({ text: v, chars: v === "brackets" ? "()" : it.text === "brackets" ? "ab" : it.chars })}
              options={[["any", "any"], ["palindrome", "palindrome"], ["brackets", "balanced brackets"]]}
              title="what kind of string"
            />
            <Field
              label={it.text === "brackets" ? "which brackets" : "characters"}
              value={it.chars}
              onChange={(v) => update({ chars: v })}
              width="w-20"
              placeholder={it.text === "brackets" ? "()[]" : "a-z"}
            />
            {it.text !== "brackets" && (
              <span className="flex gap-1 text-xs">
                <button
                  onClick={() => update({ chars: /[A-Z]/.test(it.chars) && !/[a-z]/.test(it.chars) ? "A-Z" : "a-z" })}
                  className="rounded border border-border px-1.5 py-0.5 hover:bg-muted"
                  title="every letter"
                >
                  all letters
                </button>
                <button
                  onClick={() => update({ chars: /[a-z]/.test(it.chars) ? it.chars.toUpperCase() : it.chars.toLowerCase() })}
                  className={`rounded border px-1.5 py-0.5 hover:bg-muted ${/[A-Z]/.test(it.chars) && !/[a-z]/.test(it.chars) ? "border-[hsl(var(--primary))] font-semibold text-[hsl(var(--primary))]" : "border-border"}`}
                  title="switch the letters between lowercase and capitals"
                >
                  capitals
                </button>
              </span>
            )}
          </>
        )}
        {it.kind === "tree" && (
          <>
            <Field label="num nodes" value={it.len} onChange={(v) => update({ len: v })} />
            {zero}
            <Choice
              value={it.parents ? "parents" : "edges"}
              onChange={(v) => update({ parents: v === "parents" })}
              options={[["edges", "as edges"], ["parents", "as a parent array"]]}
            />
            {it.parents && (
              <>
                <Choice
                  value={it.rootOut ? "out" : "in"}
                  onChange={(v) => update({ rootOut: v === "out" })}
                  options={[["in", "root included"], ["out", "root left out"]]}
                  title="whether the root gets an item of its own"
                />
                {!it.rootOut && <Field label="root's parent" value={it.rootParent} onChange={(v) => update({ rootParent: v })} width="w-14" />}
              </>
            )}
            {!it.parents && weights}
          </>
        )}
        {it.kind === "graph" && (
          <>
            <Field label="num nodes" value={it.len} onChange={(v) => update({ len: v })} />
            <Field label="num edges" value={it.m} onChange={(v) => update({ m: v })} />
            {zero}
            <Choice
              value={it.direction}
              onChange={(v) => update(v === "dag" ? { direction: v, loops: false } : { direction: v })}
              options={[["undirected", "undirected"], ["directed", "directed"], ["dag", "directed, no cycles (DAG)"]]}
            />
            <Check label="connected" checked={it.connected} onChange={(v) => update({ connected: v })} />
            {it.direction !== "dag" && (
              <Check label="self loops" checked={it.loops} onChange={(v) => update({ loops: v })} title="edges from a node to itself, like [2, 2]" />
            )}
            <Check label="repeated edges" checked={it.repeats} onChange={(v) => update({ repeats: v })} title="the same edge more than once" />
            {weights}
          </>
        )}
        {where === "top" && it.kind === "number" && (
          <Check
            label="not a top level input"
            checked={it.helper}
            onChange={(v) => update({ helper: v })}
            title="only used by the fields below it (a length, say); not passed to solve"
          />
        )}

        {(remove || up || down) && (
          <span className="ml-auto flex gap-1 text-xs text-muted-foreground">
            {(up || down) && (
              <>
                <button onClick={up} disabled={!up} className="px-1 hover:text-foreground disabled:opacity-30" title="move up">
                  ↑
                </button>
                <button onClick={down} disabled={!down} className="px-1 hover:text-foreground disabled:opacity-30" title="move down">
                  ↓
                </button>
              </>
            )}
            {remove && (
              <button onClick={remove} className="px-1 hover:text-foreground" title="remove">
                ✕
              </button>
            )}
          </span>
        )}
      </div>

      {note && <p className="mt-1 text-[11px] text-muted-foreground">{note}</p>}
      {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
      {shrink && <EdgeCases it={it} parent={parent} update={update} />}

      {it.kind === "list" && it.of[0] && (
        <div className="mt-2 border-l-2 border-border pl-3">
          <div className="mb-1 text-[11px] text-muted-foreground">each item is a</div>
          <Card it={it.of[0]} where="item" parent={it} shrink={shrink} errors={errors} ops={ops} />
        </div>
      )}
      {where === "top" && it.kind === "list" && (it.spots.length > 0 || spotsAllowed(it)) && (
        <div className="mt-2 flex flex-col gap-1.5 border-l-2 border-border pl-3">
          {it.spots.map((sp) => {
            const set = (patch: Partial<Spot>) => update({ spots: it.spots.map((x) => (x.id === sp.id ? { ...x, ...patch } : x)) });
            return (
              <div key={sp.id} className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
                <Field label="the item at index" value={sp.at} onChange={(v) => set({ at: v })} width="w-14" />
                <Field label="is from" value={sp.lo} onChange={(v) => set({ lo: v })} width="w-14" />
                <Field label="to" value={sp.hi} onChange={(v) => set({ hi: v })} width="w-14" />
                <button
                  onClick={() => update({ spots: it.spots.filter((x) => x.id !== sp.id) })}
                  className="text-muted-foreground hover:text-foreground"
                  title="remove this rule"
                >
                  ✕
                </button>
              </div>
            );
          })}
          {spotsAllowed(it) && (
            <div className="flex items-center gap-3 text-xs">
              <button onClick={() => update({ spots: [...it.spots, makeSpot()] })} className="shrink-0 whitespace-nowrap rounded border border-border px-2 py-0.5 hover:bg-muted">
                + rule for one spot
              </button>
              {it.spots.length > 0 && (
                <span className="text-[11px] text-muted-foreground">(can use variables here too, like n - 1)</span>
              )}
            </div>
          )}
        </div>
      )}
      {it.kind === "tuple" && (
        <div className="mt-2 border-l-2 border-border pl-3">
          <div className="mb-1 text-[11px] text-muted-foreground">its parts, in order (a part can use the parts above it: r from l to n)</div>
          <Sortable
            items={it.of}
            id={(p) => p.id}
            onReorder={(parts) => ops.setParts(it.id, parts)}
            gap={6}
            render={(p, h) => (
              <Card
                it={p}
                where="part"
                parent={it}
                shrink={shrink}
                handle={<Handle {...h} />}
                errors={errors}
                ops={ops}
                remove={it.of.length > 2 ? () => ops.removePart(it.id, p.id) : undefined}
              />
            )}
          />
          <button onClick={() => ops.addPart(it.id)} className="mt-1.5 rounded border border-border px-2 py-0.5 text-xs hover:bg-muted">
            + part
          </button>
        </div>
      )}
    </div>
  );
}
