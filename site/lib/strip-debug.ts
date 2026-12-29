// Strips debug output calls from Python / C++ code: the Strip prints/debugs tab, and the strip-on-paste checkboxes
// under the code boxes of the DP debugger, Test generator and Generic seg tree visualizer.
//
// Python: removes whole statements print(...) / debug(...) (a call used as a value, x = print(...), stays).
// C++: removes whole statements cerr << ... ; / cout << ... ; (std:: or not).
// A statement that does more than print (debug(h.pop()), cerr << x, y++) stays. Nothing else is removed: a block
// left with nothing in it keeps an empty body (pass in Python, {} in C++).

export type StripLang = "py" | "cpp";
export type StripOpts = { print: boolean; debug: boolean; cerr: boolean; cout: boolean };

// the defaults under a tool's code box: what isn't the program's output. Plain code reads input and prints its
// answer (print / cout are the output); LeetCode code returns it, so nothing printed is needed.
export const pasteDefaults = (lc: boolean): StripOpts => ({ print: lc, debug: true, cerr: true, cout: lc });

// what a pasted program looks like: C++ or Python
export const detectCodeLang = (code: string): StripLang =>
  /^\s*#\s*include\b|\bint\s+main\s*\(|\bsigned\s+main\s*\(|\busing\s+namespace\b|\bstd::|\bcout\s*<<|\bcin\s*>>|^\s*(public|private)\s*:|\bvector\s*<|\bfunction\s*</m.test(code)
    ? "cpp"
    : "py";

export const stripDebug = (code: string, lang: StripLang, o: StripOpts): string =>
  lang === "py" ? stripPython(code, o.print, o.debug) : stripCpp(code, o.cerr, o.cout);

// ---------------------------------------------------------------------------------------------------- Python

type PyLine = {
  start: number; // offset of the line's first character (its indentation included)
  code: number; // first non-blank character (-1: blank line)
  end: number; // offset just past the logical line (past its newline, if it has one)
  codeEnd: number; // end of the code part: before a trailing comment / the newline
  indent: number;
  trivia: boolean; // blank or comment only
  semis: number[]; // top-level ; offsets
  colon: number; // first top-level : (-1: none)
};

const PY_PREFIX = /^(r|u|f|b|br|rb|fr|rf)$/i;

// past the string literal whose opening quote is at i
function skipPyString(s: string, i: number): number {
  const q = s[i];
  const triple = s.startsWith(q + q + q, i);
  let j = i + (triple ? 3 : 1);
  while (j < s.length) {
    if (s[j] === "\\") j += 2;
    else if (triple ? s.startsWith(q + q + q, j) : s[j] === q) return j + (triple ? 3 : 1);
    else if (!triple && s[j] === "\n") return j; // (unterminated)
    else j++;
  }
  return s.length;
}

function pyLines(s: string): PyLine[] {
  const lines: PyLine[] = [];
  let i = 0;
  while (i < s.length) {
    const start = i;
    let depth = 0, code = -1, comment = -1, colon = -1;
    const semis: number[] = [];
    let end = s.length, nl = s.length;
    while (i < s.length) {
      const c = s[i];
      if (c === "\n") {
        if (depth <= 0) { nl = i; end = i + 1; i++; break; }
        i++;
        continue;
      }
      if (c === "\\" && s[i + 1] === "\n") { i += 2; continue; }
      if (c === " " || c === "\t" || c === "\r" || c === "\f") { i++; continue; }
      if (code < 0) code = i;
      if (c === "#") {
        if (comment < 0 && depth <= 0) comment = i;
        while (i < s.length && s[i] !== "\n") i++;
        continue;
      }
      if (c === '"' || c === "'") { i = skipPyString(s, i); continue; }
      if (/[A-Za-z_]/.test(c)) {
        let j = i;
        while (j < s.length && /\w/.test(s[j])) j++;
        if ((s[j] === '"' || s[j] === "'") && PY_PREFIX.test(s.slice(i, j))) { i = skipPyString(s, j); continue; }
        i = j;
        continue;
      }
      if ("([{".includes(c)) depth++;
      else if (")]}".includes(c)) depth--;
      else if (depth <= 0 && c === ";") semis.push(i);
      else if (depth <= 0 && c === ":" && s[i + 1] !== "=" && colon < 0) colon = i;
      i++;
    }
    let codeEnd = comment >= 0 ? comment : nl;
    while (codeEnd > start && /\s/.test(s[codeEnd - 1])) codeEnd--;
    const trivia = code < 0 || s[code] === "#";
    lines.push({ start, code, end, codeEnd, indent: trivia ? -1 : code - start, trivia, semis, colon });
  }
  return lines;
}

type PyNode =
  | { k: "trivia"; L: PyLine }
  | { k: "simple"; L: PyLine }
  | { k: "comp"; L: PyLine; kw: string; inline: boolean; body: PyNode[]; end: number };

const PY_HEADER = /^(if|elif|else|for|while|with|try|except|finally|def|class|async|match|case)\b/;

function pyTree(s: string, lines: PyLine[]): PyNode[] {
  let pos = 0;
  const block = (parentIndent: number): PyNode[] => {
    const out: PyNode[] = [];
    while (pos < lines.length) {
      const L = lines[pos];
      if (L.trivia) {
        // a comment / blank line belongs to this block only if more of the block follows it
        let j = pos;
        while (j < lines.length && lines[j].trivia) j++;
        if (j === lines.length || lines[j].indent <= parentIndent) break;
        out.push({ k: "trivia", L });
        pos++;
        continue;
      }
      if (L.indent <= parentIndent) break;
      pos++;
      const m = PY_HEADER.exec(s.slice(L.code, L.codeEnd));
      if (m && L.colon >= 0) {
        const inline = s.slice(L.colon + 1, L.codeEnd).trim() !== "";
        const body = inline ? [] : block(L.indent);
        const end = body.length ? lastEnd(body) : L.end;
        out.push({ k: "comp", L, kw: m[1], inline, body, end });
      } else out.push({ k: "simple", L });
    }
    return out;
  };
  return block(-1);
}

const lastEnd = (nodes: PyNode[]): number => {
  const n = nodes[nodes.length - 1];
  return n.k === "comp" ? n.end : n.L.end;
};

// the ;-separated simple statements in s[a, b), trimmed
function pyStatements(s: string, a: number, b: number, semis: number[]): [number, number][] {
  const cuts = [a, ...semis.filter((x) => x >= a && x < b).map((x) => x + 1), b + 1];
  const out: [number, number][] = [];
  for (let k = 0; k + 1 < cuts.length; k++) {
    let x = cuts[k], y = cuts[k + 1] - 1;
    while (x < y && /\s/.test(s[x])) x++;
    while (y > x && /\s/.test(s[y - 1])) y--;
    if (y > x) out.push([x, y]);
  }
  return out;
}

// past the ) matching the ( at i (strings skipped); -1 if none
function matchParen(s: string, i: number, py: boolean): number {
  let depth = 0;
  for (let j = i; j < s.length; j++) {
    const c = s[j];
    if (c === '"' || c === "'") { j = (py ? skipPyString(s, j) : skipCppQuoted(s, j)) - 1; continue; }
    if (c === "(" || c === "[" || c === "{") depth++;
    else if (c === ")" || c === "]" || c === "}") { if (--depth === 0) return j + 1; }
  }
  return -1;
}

type Edit = [number, number, string];

// calls that change something: a debug line passing one of these (debug(h.pop())) is kept, since removing it would
// change what the program does
const PY_CHANGES = new Set([
  "pop", "popleft", "popitem", "append", "appendleft", "add", "remove", "discard", "insert", "extend", "update",
  "clear", "setdefault", "sort", "reverse", "heappop", "heappush", "heappushpop", "heapreplace", "heapify", "next",
  "input", "readline", "read", "write", "send", "shuffle", "randint", "random", "choice", "seed",
]);
const pyArgsChange = (t: string) => /:=/.test(t) || [...t.matchAll(/([A-Za-z_]\w*)\s*\(/g)].some((m) => PY_CHANGES.has(m[1]));

export function stripPython(s: string, print: boolean, debug: boolean): string {
  const names = [print && "print", debug && "debug"].filter(Boolean);
  if (!names.length) return s;
  const call = new RegExp(`^(?:${names.join("|")})\\s*\\(`);
  const isCall = (a: number, b: number) => {
    const m = call.exec(s.slice(a, b));
    return !!m && matchParen(s, a + m[0].length - 1, true) === b && !pyArgsChange(s.slice(a, b));
  };
  // the simple statements in [a, b): null if none is stripped; [] if all are; else the edit keeping the rest
  const simple = (a: number, b: number, semis: number[]): Edit | null | [] => {
    const st = pyStatements(s, a, b, semis);
    const keep = st.filter(([x, y]) => !isCall(x, y));
    if (keep.length === st.length) return null;
    if (!keep.length) return [];
    return [st[0][0], st[st.length - 1][1], keep.map(([x, y]) => s.slice(x, y)).join("; ")];
  };

  // the nodes' edits, and whether every statement among them is gone
  const walk = (nodes: PyNode[]): { edits: Edit[]; empty: boolean } => {
    const edits: Edit[] = [];
    let empty = true;
    for (const n of nodes) {
      if (n.k === "trivia") continue;
      if (n.k === "simple") {
        const r = simple(n.L.code, n.L.codeEnd, n.L.semis);
        if (Array.isArray(r) && r.length === 0) { edits.push([n.L.start, n.L.end, ""]); continue; }
        if (r) edits.push(r as Edit);
        empty = false;
        continue;
      }
      // a compound statement (if / for / def / ...) always stays; a body left empty becomes pass
      empty = false;
      if (n.inline) {
        const r = simple(n.L.colon + 1, n.L.codeEnd, n.L.semis);
        if (Array.isArray(r) && r.length === 0) edits.push([n.L.colon + 1, n.L.codeEnd, " pass"]);
        else if (r) edits.push(r as Edit);
        continue;
      }
      const r = walk(n.body);
      if (!r.empty) { edits.push(...r.edits); continue; }
      const first = n.body.find((b) => b.k !== "trivia")!;
      const ind = s.slice(first.L.start, first.L.code);
      const a = n.body[0].L.start, b = n.end;
      edits.push([a, b, ind + "pass" + (s[b - 1] === "\n" ? "\n" : "")]);
    }
    return { edits, empty };
  };
  return applyEdits(s, walk(pyTree(s, pyLines(s))).edits);
}

function applyEdits(s: string, edits: Edit[]): string {
  let out = s;
  for (const [a, b, t] of [...edits].sort((x, y) => y[0] - x[0])) out = out.slice(0, a) + t + out.slice(b);
  return out;
}

// ---------------------------------------------------------------------------------------------------- C++

type Tok = { t: string; s: number; e: number; kind: "id" | "num" | "str" | "p" };

// past the "..." or '...' literal starting at i
function skipCppQuoted(s: string, i: number): number {
  const q = s[i];
  let j = i + 1;
  while (j < s.length && s[j] !== q && s[j] !== "\n") j += s[j] === "\\" ? 2 : 1;
  return Math.min(s.length, j + 1);
}

const PUNCT3 = ["<<=", ">>=", "<=>", "...", "->*"];
const PUNCT2 = ["::", "<<", ">>", "->", "++", "--", "==", "!=", "<=", ">=", "&&", "||", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", ".*"];

function cppTokens(s: string): Tok[] {
  const out: Tok[] = [];
  let i = 0;
  let lineStart = true; // only blanks so far on this line (a # here starts a preprocessor line)
  while (i < s.length) {
    const c = s[i];
    if (c === "\n") { lineStart = true; i++; continue; }
    if (/\s/.test(c)) { i++; continue; }
    if (c === "#" && lineStart) {
      while (i < s.length && s[i] !== "\n") i += s[i] === "\\" && s[i + 1] === "\n" ? 2 : 1;
      continue;
    }
    lineStart = false;
    if (s.startsWith("//", i)) { while (i < s.length && s[i] !== "\n") i++; continue; }
    if (s.startsWith("/*", i)) { const j = s.indexOf("*/", i + 2); i = j < 0 ? s.length : j + 2; continue; }
    if (/[A-Za-z_]/.test(c)) {
      let j = i;
      while (j < s.length && /\w/.test(s[j])) j++;
      const w = s.slice(i, j);
      if (s[j] === '"' && /^(u8|u|U|L)?R$/.test(w)) {
        // raw string R"delim( ... )delim"
        const open = s.indexOf("(", j);
        const delim = s.slice(j + 1, open);
        const close = s.indexOf(")" + delim + '"', open);
        const e = close < 0 ? s.length : close + delim.length + 2;
        out.push({ t: s.slice(i, e), s: i, e, kind: "str" });
        i = e;
        continue;
      }
      if ((s[j] === '"' || s[j] === "'") && /^(u8|u|U|L)$/.test(w)) {
        const e = skipCppQuoted(s, j);
        out.push({ t: s.slice(i, e), s: i, e, kind: "str" });
        i = e;
        continue;
      }
      out.push({ t: w, s: i, e: j, kind: "id" });
      i = j;
      continue;
    }
    if (/[0-9]/.test(c) || (c === "." && /[0-9]/.test(s[i + 1] ?? ""))) {
      let j = i + 1;
      while (j < s.length && (/[\w.']/.test(s[j]) || (/[+-]/.test(s[j]) && /[eEpP]/.test(s[j - 1])))) j++;
      out.push({ t: s.slice(i, j), s: i, e: j, kind: "num" });
      i = j;
      continue;
    }
    if (c === '"' || c === "'") {
      const e = skipCppQuoted(s, i);
      out.push({ t: s.slice(i, e), s: i, e, kind: "str" });
      i = e;
      continue;
    }
    const p = PUNCT3.find((x) => s.startsWith(x, i)) ?? PUNCT2.find((x) => s.startsWith(x, i)) ?? c;
    out.push({ t: p, s: i, e: i + p.length, kind: "p" });
    i += p.length;
  }
  return out;
}

// the index of the token matching the ) at k, scanning back
function matchBack(T: Tok[], k: number): number {
  for (let j = k, depth = 0; j >= 0; j--) {
    if (")]}".includes(T[j].t)) depth++;
    else if ("([{".includes(T[j].t)) depth--;
    if (depth === 0) return j;
  }
  return -1;
}

const ASSIGN = new Set(["=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>=", "++", "--"]);
// calls that change something: an output statement passing one (cerr << pq.top(), pq.pop(); cerr << pop()) stays
const CPP_CHANGES = new Set([
  "pop", "pop_back", "pop_front", "push", "push_back", "push_front", "emplace", "emplace_back", "emplace_front",
  "insert", "erase", "clear", "sort", "reverse", "next_permutation", "prev_permutation", "rand", "getline", "scanf",
  "swap", "resize", "assign", "fill", "iota", "shuffle",
]);

// deletes s[a, b); a line left blank (or with only a comment that followed the deleted code) goes too
function cut(s: string, a: number, b: number, insert = ""): string {
  const out = s.slice(0, a) + insert + s.slice(b);
  if (insert) return out;
  const ls = out.lastIndexOf("\n", a - 1) + 1;
  let le = out.indexOf("\n", a);
  if (le < 0) le = out.length;
  const before = out.slice(ls, a), after = out.slice(a, le);
  if (before.trim() === "" && (after.trim() === "" || after.trim().startsWith("//"))) {
    return out.slice(0, ls) + out.slice(Math.min(out.length, le + 1));
  }
  // (mid-line: one space left between what was on either side)
  if (/[ \t]$/.test(before) && /^[ \t]/.test(after)) return out.slice(0, a) + out.slice(a).replace(/^[ \t]+/, "");
  return out;
}

export function stripCpp(s: string, cerr: boolean, cout: boolean): string {
  const names = new Set([cerr && "cerr", cout && "cout"].filter(Boolean) as string[]);
  if (!names.size) return s;
  // each output statement: deleted, or {} when it's the whole body of an if / for / while / else (no braces)
  for (let guard = 0; guard < 5000; guard++) {
    const T = cppTokens(s);
    let done = true;
    for (let k = 0; k < T.length; k++) {
      if (!names.has(T[k].t) || T[k + 1]?.t !== "<<") continue;
      const st = T[k - 1]?.t === "::" && T[k - 2]?.t === "std" ? k - 2 : k;
      const prev = T[st - 1]?.t;
      if (prev !== undefined && !["{", "}", ";", ":", ")", "else", "do"].includes(prev)) continue;
      if (prev === ":" && T[st - 2]?.t === "?") continue;
      let end = -1;
      for (let j = st, d = 0; j < T.length; j++) {
        if ("([{".includes(T[j].t)) d++;
        else if (")]}".includes(T[j].t)) { if (--d < 0) break; }
        else if (d === 0 && T[j].t === ";") { end = j; break; }
      }
      if (end < 0) continue;
      // keep it if it does more than print: a top-level comma (cerr << x, y++), ++ / -- / =, or a call that changes something
      let more = false;
      for (let j = st, d = 0; j < end; j++) {
        if ("([{".includes(T[j].t)) d++;
        else if (")]}".includes(T[j].t)) d--;
        if ((d === 0 && T[j].t === ",") || ASSIGN.has(T[j].t) || T[j].t === "cin" || (T[j].kind === "id" && T[j + 1]?.t === "(" && CPP_CHANGES.has(T[j].t))) more = true;
      }
      if (more) continue;
      // after ) it's the body of an if / for / while (or a macro loop): a ( that follows ; { } is a cast, (void)cerr
      if (prev === ")") {
        const open = matchBack(T, st - 1);
        if (open < 1 || T[open - 1].kind !== "id") continue;
      }
      // after a label right before } (default: cerr << ...; }), a label needs a statement after it
      const labelLast = prev === ":" && T[end + 1]?.t === "}";
      const braceless = prev === ")" || prev === "else" || prev === "do" || labelLast;
      s = braceless ? cut(s, T[st].s, T[end].e, "{}") : cut(s, T[st].s, T[end].e);
      done = false;
      break;
    }
    if (done) break;
  }
  return s;
}

// ---------------------------------------------------------------------------------------------------- diff

// which lines of a are gone and which lines of b are new (0-based), by a longest common subsequence of lines
export function lineDiff(a: string, b: string): { del: Set<number>; add: Set<number> } {
  const A = a.split("\n"), B = b.split("\n");
  const del = new Set<number>(), add = new Set<number>();
  // (the same start and end skipped; only the middle is compared)
  let lo = 0;
  while (lo < A.length && lo < B.length && A[lo] === B[lo]) lo++;
  let ea = A.length, eb = B.length;
  while (ea > lo && eb > lo && A[ea - 1] === B[eb - 1]) { ea--; eb--; }
  const n = ea - lo, m = eb - lo;
  if (n * m > 4_000_000) {
    for (let i = lo; i < ea; i++) del.add(i);
    for (let j = lo; j < eb; j++) add.add(j);
    return { del, add };
  }
  // L[i][j]: the longest common subsequence of A[lo+i..ea) and B[lo+j..eb)
  const L = Array.from({ length: n + 1 }, () => new Int32Array(m + 1));
  for (let i = n - 1; i >= 0; i--)
    for (let j = m - 1; j >= 0; j--)
      L[i][j] = A[lo + i] === B[lo + j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
  let i = 0, j = 0;
  while (i < n && j < m) {
    if (A[lo + i] === B[lo + j]) { i++; j++; }
    else if (L[i + 1][j] >= L[i][j + 1]) del.add(lo + i++);
    else add.add(lo + j++);
  }
  while (i < n) del.add(lo + i++);
  while (j < m) add.add(lo + j++);
  return { del, add };
}
