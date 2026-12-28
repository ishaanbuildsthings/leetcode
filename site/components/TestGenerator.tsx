"use client";

// Test generator & shrinker tab: list the parts of one test (a number, a list, a string, a tree, ...) and copy a block
// of Python or C++ that makes one random test from them (lib/test-gen.ts), or one that also finds a test a solution
// fails and shrinks it (lib/test-shrinker.ts).

import { useMemo, useRef, useState, useSyncExternalStore } from "react";
import {
  DEFAULT_INGREDIENTS,
  KINDS,
  cppProgram,
  makeIngredient,
  preview,
  pythonProgram,
  type Ingredient,
  type Kind,
} from "@/lib/test-gen";
import { cppShrinkFile, joinShrinkFile, pythonShrinkFile, type Judge } from "@/lib/test-shrinker";

type Lang = "py" | "cpp";
const noSubscribe = () => () => {};

export function TestGenerator() {
  const [items, setItems] = useState<Ingredient[]>(DEFAULT_INGREDIENTS);
  const [lang, setLang] = useState<Lang>("py");
  const [shrink, setShrink] = useState(false);
  const [judge, setJudge] = useState<Judge>("brute");
  const [seed, setSeed] = useState(0); // bump to re-roll the preview
  const [copied, setCopied] = useState<string | null>(null);

  const update = (id: number, patch: Partial<Ingredient>) => setItems((xs) => xs.map((x) => (x.id === id ? { ...x, ...patch } : x)));
  const remove = (id: number) => setItems((xs) => xs.filter((x) => x.id !== id));
  const move = (i: number, d: number) =>
    setItems((xs) => {
      const j = i + d;
      if (j < 0 || j >= xs.length) return xs;
      const ys = [...xs];
      [ys[i], ys[j]] = [ys[j], ys[i]];
      return ys;
    });
  const add = (kind: Kind) => setItems((xs) => [...xs, makeIngredient(kind, xs.map((x) => x.name))]);
  // drag a card by its handle (pointer events, so mouse, touchpad and touch all work); it lands before or after
  // the card under the pointer
  type Drag = { id: number; over?: number; after?: boolean } | null;
  const [drag, setDragState] = useState<Drag>(null);
  const dragRef = useRef<Drag>(null);
  const setDrag = (d: Drag) => {
    dragRef.current = d;
    setDragState(d);
  };
  const startDrag = (id: number) => {
    setDrag({ id });
    document.body.style.userSelect = "none";
    const onMove = (e: PointerEvent) => {
      const card = document.elementFromPoint(e.clientX, e.clientY)?.closest<HTMLElement>("[data-card]");
      if (!card) return;
      const box = card.getBoundingClientRect();
      setDrag({ id, over: Number(card.dataset.card), after: e.clientY > box.top + box.height / 2 });
    };
    const onUp = () => {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
      document.body.style.userSelect = "";
      const d = dragRef.current;
      if (d?.over !== undefined && d.over !== d.id)
        setItems((xs) => {
          const ys = xs.filter((x) => x.id !== d.id);
          const at = ys.findIndex((x) => x.id === d.over) + (d.after ? 1 : 0);
          return [...ys.slice(0, at), xs.find((x) => x.id === d.id)!, ...ys.slice(at)];
        });
      setDrag(null);
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  };

  // the sample is random, so it is only drawn in the browser (a server-drawn one wouldn't match)
  const inBrowser = useSyncExternalStore(noSubscribe, () => true, () => false);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const pv = useMemo(() => (inBrowser ? preview(items) : { lines: [], errors: new Map<number, string>() }), [items, seed, inBrowser]);
  // what gets copied: a function that returns one random test, or a whole file that finds and shrinks a failing one
  const file = shrink ? (lang === "py" ? pythonShrinkFile : cppShrinkFile)(items, judge) : null;
  const block = file ? joinShrinkFile(file) : (lang === "py" ? pythonProgram : cppProgram)(items);

  const copy = (what: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(what);
    setTimeout(() => setCopied(null), 1200);
  };

  return (
    <div className="mt-4 flex flex-col gap-6 lg:flex-row">
      {/* ---- left: the ingredients ---- */}
      <div className="flex w-full flex-col gap-3 lg:w-[560px] lg:shrink-0">
        <div className="text-sm font-semibold text-foreground">
          What one test is made of
        </div>
        <p className="text-xs text-muted-foreground">
          Sizes and bounds can use numbers defined above them: <span className="font-mono text-foreground">n</span>,{" "}
          <span className="font-mono text-foreground">n - 1</span>, <span className="font-mono text-foreground">2 * n</span>.
        </p>
        {shrink && <OwnRules lang={lang} />}
        {shrink && (
          <div className="rounded-md border border-amber-500/50 bg-amber-500/5 p-2.5 text-xs text-amber-700">
            <span className="font-semibold">Order of fields matters for the shrinker; names don&apos;t.</span> The order of the fields
            must match the order of arguments for both <span className="font-mono">solve</span> and{" "}
            <span className="font-mono">{judge}</span>
            {judge === "checker" && (
              <>
                {" "}(<span className="font-mono">checker</span> gets <span className="font-mono">answerFromSolve</span> last)
              </>
            )} (though the names of the
            fields below can be anything).
          </div>
        )}
        {items.map((it, i) => (
          <div
            key={it.id}
            data-card={it.id}
            className={`-my-[3px] border-y-[3px] border-transparent ${
              drag && drag.over === it.id && drag.id !== it.id ? (drag.after ? "!border-b-[hsl(var(--primary))]" : "!border-t-[hsl(var(--primary))]") : ""
            } ${drag?.id === it.id ? "opacity-40" : ""}`}
          >
          <Card
            it={it}
            handle={
              <span
                onPointerDown={(e) => {
                  e.preventDefault();
                  startDrag(it.id);
                }}
                title="drag to reorder"
                className="cursor-grab touch-none select-none px-0.5 text-muted-foreground hover:text-foreground active:cursor-grabbing"
              >
                ⋮⋮
              </span>
            }
            error={pv.errors.get(it.id)}
            update={(p) => update(it.id, p)}
            remove={() => remove(it.id)}
            up={i > 0 ? () => move(i, -1) : undefined}
            down={i < items.length - 1 ? () => move(i, 1) : undefined}
          />
          </div>
        ))}
        <div className="flex flex-wrap items-center gap-1.5 text-xs">
          <span className="text-muted-foreground">add:</span>
          {KINDS.map((k) => (
            <button key={k.kind} onClick={() => add(k.kind)} className="rounded border border-border px-2 py-0.5 hover:bg-muted">
              + {k.label}
            </button>
          ))}
        </div>
      </div>

      {/* ---- right: code + preview ---- */}
      <div className="flex min-w-0 flex-1 flex-col gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <Toggle value={lang} onChange={setLang} options={[["py", "Python"], ["cpp", "C++"]]} />
          <Toggle
            value={shrink ? "shrink" : "gen"}
            onChange={(v) => setShrink(v === "shrink")}
            options={[["gen", "generator"], ["shrink", "generator + shrinker"]]}
          />
          {shrink && (
            <Toggle
              value={judge}
              onChange={setJudge}
              options={[["brute", "one right answer: brute force"], ["checker", "many right answers: checker"]]}
            />
          )}
        </div>
        {shrink && (
          <p className="text-xs text-muted-foreground">
            Run from a terminal:{" "}
            {lang === "py" ? (
              <>
                <span className="font-mono text-foreground">python3 fileNameHere.py</span> or{" "}
                <span className="font-mono text-foreground">pypy3 fileNameHere.py</span>
              </>
            ) : (
              <span className="font-mono text-foreground">g++ -std=c++17 -O2 fileNameHere.cpp -o shrink && ./shrink</span>
            )}
            .
          </p>
        )}

        <CodeBox
          title={file ? "A whole file" : "Paste this once; each call gives a new random test"}
          code={file ? file.fillIn : block}
          folded={file?.gen}
          hidden={file?.machinery}
          after={file?.run}
          copied={copied === "block"}
          onCopy={() => copy("block", block)}
          tall
        />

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
              {pv.lines.map((l) => `${l.name} = ${l.text.length > 3000 ? l.text.slice(0, 3000) + " …" : l.text}`).join("\n")}
            </pre>
          )}
          {pv.errors.size > 0 && <p className="mt-1 text-xs text-red-600">Fix the red parts on the left; they are left out above.</p>}
        </div>
      </div>
    </div>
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
        You can also{" "}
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
  title,
  code,
  folded,
  hidden,
  after,
  copied,
  onCopy,
  tall,
}: {
  title: string;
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
        <span>{title}</span>
        <button onClick={onCopy} className="ml-auto rounded border border-border px-2 py-0.5 text-foreground hover:bg-muted">
          {copied ? "copied" : hidden ? "copy whole file" : "copy"}
        </button>
      </div>
      <div className={`overflow-auto rounded-md border border-border bg-card p-3 font-mono text-xs text-foreground ${tall ? `${hidden ? "max-h-[70vh]" : "max-h-[50vh]"} min-h-24` : ""}`}>
        <pre>{code || " "}</pre>
        {folded && (
          <details className="my-4 rounded border border-dashed border-foreground/40 px-2 py-1">
            <summary className="cursor-pointer font-semibold text-foreground hover:text-foreground/80">
              the random test generator ({folded.split("\n").length} lines, included when you copy): open it to edit, following the red
              note on the left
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

function Card({
  it,
  handle,
  error,
  update,
  remove,
  up,
  down,
}: {
  it: Ingredient;
  handle: React.ReactNode;
  error?: string;
  update: (p: Partial<Ingredient>) => void;
  remove: () => void;
  up?: () => void;
  down?: () => void;
}) {
  const kindLabel = KINDS.find((k) => k.kind === it.kind)!.label;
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
      <Check label="weighted" checked={it.weighted} onChange={(v) => update({ weighted: v })} title="each edge also gets a random weight: (u, v, w)" />
      {it.weighted && (
        <>
          <Field label="weight from" value={it.lo} onChange={(v) => update({ lo: v })} width="w-12" />
          <Field label="to" value={it.hi} onChange={(v) => update({ hi: v })} width="w-12" />
        </>
      )}
    </>
  );
  return (
    <div className={`rounded-md border bg-card p-2.5 ${error ? "border-red-400" : "border-border"}`}>
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
        {handle}
        <span className="w-[4.75rem] text-xs font-semibold text-foreground">{kindLabel}</span>
        <input value={it.name} onChange={(e) => update({ name: e.target.value })} spellCheck={false} className={`${input} w-20 font-semibold`} title="its name in the code" />
        <span className="text-xs text-muted-foreground">=</span>

        {it.kind === "number" && (
          <>
            <Field label="from" value={it.lo} onChange={(v) => update({ lo: v })} />
            <Field label="to" value={it.hi} onChange={(v) => update({ hi: v })} />
          </>
        )}
        {it.kind === "list" && (
          <>
            <Field label="length" value={it.len} onChange={(v) => update({ len: v })} />
            <Field label="values" value={it.lo} onChange={(v) => update({ lo: v })} width="w-14" />
            <Field label="to" value={it.hi} onChange={(v) => update({ hi: v })} width="w-14" />
            <Check label="distinct" checked={it.distinct} onChange={(v) => update({ distinct: v })} />
            <Check label="sorted" checked={it.sorted} onChange={(v) => update({ sorted: v })} />
          </>
        )}
        {it.kind === "string" && (
          <>
            <Field label="length" value={it.len} onChange={(v) => update({ len: v })} />
            <Field label="characters" value={it.chars} onChange={(v) => update({ chars: v })} width="w-20" placeholder="a-z" />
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
          </>
        )}
        {it.kind === "perm" && (
          <>
            <Field label="of size" value={it.len} onChange={(v) => update({ len: v })} />
            {zero}
          </>
        )}
        {it.kind === "tree" && (
          <>
            <Field label="num nodes" value={it.len} onChange={(v) => update({ len: v })} />
            {zero}
            {weights}
          </>
        )}
        {it.kind === "graph" && (
          <>
            <Field label="num nodes" value={it.len} onChange={(v) => update({ len: v })} />
            <Field label="num edges" value={it.m} onChange={(v) => update({ m: v })} />
            {zero}
            <Check label="connected" checked={it.connected} onChange={(v) => update({ connected: v })} />
            <Check
              label="directed, no cycles (DAG)"
              checked={it.dag}
              onChange={(v) => update({ dag: v })}
              title="each edge is (nodeFrom, nodeTo), and following them never loops back"
            />
            {weights}
          </>
        )}
        {it.kind === "grid" && (
          <>
            <Field label="rows" value={it.len} onChange={(v) => update({ len: v })} />
            <Field label="columns" value={it.m} onChange={(v) => update({ m: v })} />
            <Field label="characters" value={it.chars} onChange={(v) => update({ chars: v })} width="w-20" />
          </>
        )}

        <span className="ml-auto flex gap-1 text-xs text-muted-foreground">
          <button onClick={up} disabled={!up} className="px-1 hover:text-foreground disabled:opacity-30" title="move up">↑</button>
          <button onClick={down} disabled={!down} className="px-1 hover:text-foreground disabled:opacity-30" title="move down">↓</button>
          <button onClick={remove} className="px-1 hover:text-foreground" title="remove">✕</button>
        </span>
      </div>
      {(it.kind === "tree" || it.kind === "graph") && (
        <p className="mt-1 text-[11px] text-muted-foreground">
          a list of{" "}
          <span className="font-mono">
            {it.kind === "graph" && it.dag ? "(nodeFrom, nodeTo" : "(node1, node2"}
            {it.weighted ? ", weight)" : ")"}
          </span>{" "}
          edges
          {it.kind === "graph" && (it.dag ? "; following them never comes back to a node" : "; never a loop or a repeated edge")}
        </p>
      )}
      {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
    </div>
  );
}
