"use client";

// The Strip prints/debugs tab, and the pieces the other tools share: a code box with line numbers, the
// strip-on-paste checkboxes under it, and the hover card that explains what stripping does.

import { useMemo, useRef, useState } from "react";
import { detectCodeLang, lineDiff, pasteDefaults, stripDebug, type StripLang, type StripOpts } from "@/lib/strip-debug";

// ------------------------------------------------------------------------------------------------ code box

// a textarea with line numbers on the left (lines don't wrap, so the numbers stay lined up)
export function CodeArea({
  value,
  onChange,
  onPaste,
  onKeyDown,
  readOnly,
  placeholder,
  size = "h-[46vh] min-h-[260px]",
  text = "text-xs leading-relaxed",
  pad = 12,
  bg = "bg-background",
  marks,
}: {
  value: string;
  onChange?: (v: string) => void;
  onPaste?: React.ClipboardEventHandler<HTMLTextAreaElement>;
  onKeyDown?: React.KeyboardEventHandler<HTMLTextAreaElement>;
  readOnly?: boolean;
  placeholder?: string;
  size?: string; // the box's height classes
  text?: string; // font size and line height (the numbers use the same)
  pad?: number; // padding in px
  bg?: string;
  marks?: Map<number, string>; // lines (0-based) to highlight -> their background class
}) {
  const gutter = useRef<HTMLDivElement>(null);
  const backdrop = useRef<HTMLDivElement>(null);
  const lines = value.split("\n").length;
  const digits = String(lines).length;
  // the numbers sit over the box's left edge (absolute), so they never make the box taller than the textarea
  return (
    <div className={`relative w-full overflow-hidden rounded-md border border-border ${bg}`}>
      <div
        ref={gutter}
        aria-hidden
        className={`pointer-events-none absolute inset-y-0 left-0 z-10 select-none overflow-hidden border-r border-border bg-muted text-right font-mono text-muted-foreground/70 ${text}`}
        style={{ padding: `${pad}px 6px`, width: `calc(${digits}ch + 13px)` }}
      >
        {Array.from({ length: lines }, (_, i) => (
          <div key={i} className={marks?.has(i) ? `${marks.get(i)} text-foreground` : undefined}>
            {i + 1}
          </div>
        ))}
      </div>
      {marks && marks.size > 0 && (
        // a backdrop under the (see-through) textarea: one row per line, the marked ones colored
        <div ref={backdrop} aria-hidden className={`pointer-events-none absolute inset-0 overflow-hidden ${text}`} style={{ paddingTop: pad, paddingBottom: pad }}>
          {Array.from({ length: lines }, (_, i) => (
            <div key={i} className={marks.get(i)}>
              {"\u00a0"}
            </div>
          ))}
        </div>
      )}
      <textarea
        value={value}
        onChange={(e) => onChange?.(e.target.value)}
        onPaste={onPaste}
        onKeyDown={onKeyDown}
        onScroll={(e) => {
          if (gutter.current) gutter.current.scrollTop = e.currentTarget.scrollTop;
          if (backdrop.current) backdrop.current.scrollTop = e.currentTarget.scrollTop;
        }}
        readOnly={readOnly}
        placeholder={placeholder}
        spellCheck={false}
        wrap="off"
        className={`relative block w-full resize-y bg-transparent font-mono text-foreground outline-none placeholder:text-muted-foreground/60 ${size} ${text}`}
        style={{ padding: pad, paddingLeft: `calc(${digits}ch + 13px + ${pad}px)` }}
      />
    </div>
  );
}

// ------------------------------------------------------------------------------------------------ hover card

// the word(s), dotted-underlined; hovering shows what stripping does in this language
// defaults: also explain the tools' defaults and when the paste is stripped ("auto": the tool sets its mode from the code)
// (none: the Strip tab, which strips live)
export function StripHelp({ lang, children, defaults }: { lang: StripLang; children: React.ReactNode; defaults?: "auto" | "toggle" }) {
  const py = lang === "py";
  const c = "rounded bg-muted px-1 font-mono text-[11px] text-foreground";
  return (
    <span className="group relative cursor-help underline decoration-dotted underline-offset-2">
      {children}
      <span className="pointer-events-none invisible absolute left-0 top-full z-50 mt-1 w-[26rem] rounded-md border border-border bg-card p-3 text-left text-xs font-normal leading-relaxed text-muted-foreground no-underline opacity-0 shadow-lg transition-opacity group-hover:visible group-hover:opacity-100">
        {!defaults && (
          <>
            <b className="text-foreground">After paste:</b> Paste → language determined from pasted code and switched → stripped with
            that language&apos;s checkboxes
            <br />
          </>
        )}
        {defaults && (
          <>
            <b className="text-foreground">After paste:</b>{" "}
            {defaults === "auto" ? (
              <>Paste → mode determined from pasted code and switched → stripped with that mode&apos;s checkboxes</>
            ) : (
              <>Paste → stripped with the checkboxes of the mode the solve function / LeetCode toggle is on (pasting doesn&apos;t switch it)</>
            )}
            <br />
          </>
        )}
        {py ? (
          <>
            <b className="text-foreground">Removed:</b> each statement that is just a <code className={c}>print(...)</code> or{" "}
            <code className={c}>debug(...)</code> call, even one split over several lines.
            <br />
            <b className="text-foreground">Left alone:</b> the words in strings or comments, a call used as a value (
            <code className={c}>x = print(...)</code>), <code className={c}>self.debug(...)</code>.
            <br />
            <b className="text-foreground">Kept:</b> a call that changes something, like <code className={c}>debug(h.pop())</code> or{" "}
            <code className={c}>debug(next(it))</code>.
            <br />
            <b className="text-foreground">Blocks:</b> nothing else is removed. A block left empty (a <code className={c}>for</code>{" "}
            whose only line was a debug) stays, with <code className={c}>pass</code> as its body.
          </>
        ) : (
          <>
            <b className="text-foreground">Removed:</b> each statement <code className={c}>cerr &lt;&lt; ... ;</code> or{" "}
            <code className={c}>cout &lt;&lt; ... ;</code> (with <code className={c}>std::</code> or not), even across lines.
            <br />
            <b className="text-foreground">Left alone:</b> strings, comments, <code className={c}>#define</code> lines.
            <br />
            <b className="text-foreground">Kept:</b> a statement that does more than print: <code className={c}>cerr &lt;&lt; x, y++</code>,{" "}
            <code className={c}>++</code> or <code className={c}>=</code>, or a call that changes something (
            <code className={c}>pop()</code>, <code className={c}>push_back</code>, …).
            <br />
            <b className="text-foreground">Blocks:</b> nothing else is removed. The body of an <code className={c}>if</code> /{" "}
            <code className={c}>for</code> / <code className={c}>while</code> / <code className={c}>else</code> without braces becomes{" "}
            <code className={c}>{"{}"}</code>.
          </>
        )}
      </span>
    </span>
  );
}

// ------------------------------------------------------------------------------------------------ checkboxes

const KEYS: Record<StripLang, (keyof StripOpts)[]> = { py: ["print", "debug"], cpp: ["cerr", "cout"] };

function StripChecks({ lang, opts, onChange, label, defaults }: { lang: StripLang; opts: StripOpts; onChange: (o: StripOpts) => void; label: string; defaults?: "auto" | "toggle" }) {
  return (
    <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
      <StripHelp lang={lang} defaults={defaults}>
        {label}
      </StripHelp>
      {KEYS[lang].map((k) => (
        <label key={k} className="flex cursor-pointer items-center gap-1">
          <input type="checkbox" checked={opts[k]} onChange={(e) => onChange({ ...opts, [k]: e.target.checked })} />
          <span className="font-mono text-foreground">{k}</span>
        </label>
      ))}
    </div>
  );
}

// the strip-on-paste checkboxes of a tool: their state per language and mode (each starts at the mode's defaults)
export function useStripOnPaste() {
  const [over, setOver] = useState<Record<string, StripOpts>>({});
  const optsFor = (lang: StripLang, lc: boolean) => over[`${lang} ${lc}`] ?? pasteDefaults(lc);
  // the paste, stripped: call from the code box's onPaste (lang / lc: what the code is after the paste)
  const paste = (e: React.ClipboardEvent<HTMLTextAreaElement>, code: string, setCode: (c: string) => void, lang: StripLang, lc: boolean) => {
    const ta = e.currentTarget;
    const { selectionStart: a, selectionEnd: b } = ta;
    const pasted = e.clipboardData.getData("text");
    const clean = stripDebug(pasted, lang, optsFor(lang, lc));
    if (clean === pasted) return;
    e.preventDefault();
    setCode(code.slice(0, a) + clean + code.slice(b));
    requestAnimationFrame(() => ta.setSelectionRange(a + clean.length, a + clean.length));
  };
  // autoMode: the tool sets its mode from the code on paste (DP debugger, seg tree visualizer); else a toggle sets it
  const checks = (lang: StripLang, lc: boolean, autoMode = true) => (
    <StripChecks lang={lang} opts={optsFor(lang, lc)} onChange={(o) => setOver((m) => ({ ...m, [`${lang} ${lc}`]: o }))} label="Strip after paste:" defaults={autoMode ? "auto" : "toggle"} />
  );
  return { paste, checks };
}

// ------------------------------------------------------------------------------------------------ the tab

// the "load example" code: every case the stripper handles, in each language
const EXAMPLES: Record<StripLang, string> = {
  py: `def solve():
    n = int(input())
    debug("start")
    total = 0; debug(total); total += 1
    for i in range(n):
        debug(i)
    for i in range(n):
        for j in range(i):
            debug(i, j,
                  i + j)
    if total > 3: debug("big")
    if n > 1:
        debug("many")
    else:
        print("one")
    x = 1; print(x)
    h = [3, 1, 2]
    debug(h.pop())
    s = "debug(x)"
    # debug(commented out)
    print(total)
`,
  cpp: `#include <bits/stdc++.h>
using namespace std;

int main() {
    int n; cin >> n;
    cerr << "start" << endl;
    long long total = 0; cerr << total; total += 1;
    for (int i = 0; i < n; i++)
        cerr << i << ' ';
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < i; j++) std::cerr << i << ' ' << j
                                              << '\\n';
    }
    if (total > 3) cerr << "big";
    else cout << "small" << endl;
    priority_queue<int> pq; pq.push(2);
    cerr << pq.top(), pq.pop();
    string s = "cerr << x;";
    // cerr << "commented out";
    cout << total << '\\n';
}
`,
};

export function StripTab() {
  const [lang, setLang] = useState<StripLang>("py");
  const [code, setCode] = useState("");
  const [opts, setOpts] = useState<StripOpts>({ print: true, debug: true, cerr: true, cout: false });
  const [copied, setCopied] = useState(false);
  const out = useMemo(() => stripDebug(code, lang, opts), [code, lang, opts]);
  // left: removed / edited lines red; right: edited lines green, and an empty body put in (pass / {}) amber
  const [delMarks, addMarks] = useMemo(() => {
    const d = lineDiff(code, out);
    const outLines = out.split("\n");
    const filler = (t: string) => (lang === "py" ? t.trim() === "pass" || /:\s*pass$/.test(t) : t.includes("{}"));
    return [
      new Map([...d.del].map((i) => [i, "bg-red-100"])),
      new Map([...d.add].map((i) => [i, filler(outLines[i]) ? "bg-amber-200" : "bg-green-100"])),
    ];
  }, [code, out, lang]);
  const btn = (on: boolean) => `px-2.5 py-1 ${on ? "bg-[hsl(var(--primary))] text-white" : "text-foreground hover:bg-muted"}`;
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-4">
        <div className="flex overflow-hidden rounded-md border border-border text-xs">
          {(["py", "cpp"] as const).map((l) => (
            <button
              key={l}
              onClick={() => {
                // (picking the other language by hand starts over; a paste sets the language without clearing)
                if (l !== lang) setCode("");
                setLang(l);
              }}
              className={btn(lang === l)}
            >
              {l === "py" ? "Python" : "C++"}
            </button>
          ))}
        </div>
        <StripChecks lang={lang} opts={opts} onChange={setOpts} label="Strip after paste:" />
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="flex flex-col gap-1">
          <p className="text-sm font-semibold text-foreground">
            Your code{" "}
            <button onClick={() => setCode(EXAMPLES[lang])} className="ml-1 text-xs font-normal text-muted-foreground underline hover:text-foreground">
              load example
            </button>
          </p>
          <CodeArea
            value={code}
            onChange={setCode}
            onPaste={(e) => {
              const pasted = e.clipboardData.getData("text");
              const ta = e.currentTarget;
              const next = code.slice(0, ta.selectionStart) + pasted + code.slice(ta.selectionEnd);
              if (pasted.trim()) setLang(detectCodeLang(next));
            }}
            placeholder="Paste code here"
            size="h-[70vh] min-h-[300px]"
            marks={delMarks}
          />
        </div>
        <div className="flex flex-col gap-1">
          <div className="flex items-center justify-between">
            <p className="text-sm font-semibold text-foreground">
              Without the {lang === "py" ? "prints / debugs" : "cerrs / couts"}{" "}
              <span className="ml-1 text-xs font-normal text-muted-foreground">
                <span className="rounded bg-green-100 px-1">changed</span>{" "}
                <span className="rounded bg-amber-200 px-1 font-mono">{lang === "py" ? "pass" : "{}"}</span> added
              </span>
            </p>
            <button
              onClick={() => {
                navigator.clipboard.writeText(out);
                setCopied(true);
                setTimeout(() => setCopied(false), 1200);
              }}
              disabled={!code}
              className="rounded-md border border-border px-2.5 py-0.5 text-xs text-foreground hover:bg-muted disabled:opacity-40"
            >
              {copied ? "Copied" : "Copy"}
            </button>
          </div>
          <CodeArea value={out} readOnly size="h-[70vh] min-h-[300px]" bg="bg-muted/30" marks={addMarks} />
        </div>
      </div>
    </div>
  );
}
