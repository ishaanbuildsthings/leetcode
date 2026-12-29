// C++ mode of the Tracer tab (components/RecursionTracer.tsx). The code is compiled in the browser by clang
// (YoWASP's LLVM build, WebAssembly, from the jsDelivr CDN) and run in a Web Worker with a small WASI runtime.
//
// To see the calls, the source is rewritten before compiling (no line moves, so clang's line numbers match yours):
// each traced function starts with `_TrFrame _trf(k, "name", _tr::args(params...), isVoid);` and each
// `return x;` becomes `return _trf.ret((x));`. public/tracer-cpp/tr.hpp (included with -include) does the
// recording, one line per call start / return on file descriptor 3, which parseTrace() turns into Calls.
// LeetCode code (class Solution) gets a generated main() that builds the arguments from the test cases.

import type { Call, TraceResult } from "@/lib/tracer";

export const CLANG_VERSION = "22.0.0-git20695-13";
export const CLANG_BUNDLE = `https://cdn.jsdelivr.net/npm/@yowasp/clang@${CLANG_VERSION}/gen/bundle.js`;
// this site's own copy (public/vendor, filled by `npm run fetch:offline`): tried first, so the debugger works offline
export const CLANG_LOCAL = `/vendor/clang/${CLANG_VERSION}/gen/bundle.js`;

// ---------------------------------------------------------------- tokens

type Tok = { k: "id" | "num" | "str" | "p"; v: string; s: number; e: number };

const KEYWORDS = new Set([
  "if", "for", "while", "switch", "catch", "return", "sizeof", "alignof", "decltype", "static_assert", "new", "delete",
  "throw", "case", "do", "else", "try", "operator", "requires", "co_return", "co_await", "co_yield",
]);

export function tokenize(src: string): Tok[] {
  const out: Tok[] = [];
  let i = 0;
  let lineStart = true;
  const n = src.length;
  while (i < n) {
    const c = src[i];
    if (c === "\n") {
      lineStart = true;
      i++;
      continue;
    }
    if (c === " " || c === "\t" || c === "\r" || c === "\f" || c === "\v") {
      i++;
      continue;
    }
    if (c === "#" && lineStart) {
      // preprocessor line (with \ continuations): skipped
      while (i < n && src[i] !== "\n") {
        if (src[i] === "\\" && src[i + 1] === "\n") i += 2;
        else if (src[i] === "/" && src[i + 1] === "*") {
          const j = src.indexOf("*/", i + 2);
          i = j < 0 ? n : j + 2;
        } else i++;
      }
      continue;
    }
    lineStart = false;
    if (c === "/" && src[i + 1] === "/") {
      while (i < n && src[i] !== "\n") i++;
      continue;
    }
    if (c === "/" && src[i + 1] === "*") {
      const j = src.indexOf("*/", i + 2);
      i = j < 0 ? n : j + 2;
      continue;
    }
    // raw string: R"delim( ... )delim" with an optional u8 / u / U / L prefix
    const raw = /^(?:u8|u|U|L)?R"([^()\\\s]{0,16})\(/.exec(src.slice(i, i + 24));
    if (raw) {
      const close = ")" + raw[1] + '"';
      const j = src.indexOf(close, i + raw[0].length);
      const e = j < 0 ? n : j + close.length;
      out.push({ k: "str", v: src.slice(i, e), s: i, e });
      i = e;
      continue;
    }
    if (c === '"' || c === "'" || (/[uUL]/.test(c) && /^(?:u8|u|U|L)["']/.test(src.slice(i, i + 3)))) {
      let j = i;
      while (src[j] !== '"' && src[j] !== "'") j++;
      const q = src[j];
      j++;
      while (j < n && src[j] !== q && src[j] !== "\n") j += src[j] === "\\" ? 2 : 1;
      const e = Math.min(j + 1, n);
      out.push({ k: "str", v: src.slice(i, e), s: i, e });
      i = e;
      continue;
    }
    if (/[0-9]/.test(c) || (c === "." && /[0-9]/.test(src[i + 1] ?? ""))) {
      let j = i + 1;
      while (j < n && (/[0-9A-Za-z_.']/.test(src[j]) || ((src[j] === "+" || src[j] === "-") && /[eEpP]/.test(src[j - 1])))) j++;
      out.push({ k: "num", v: src.slice(i, j), s: i, e: j });
      i = j;
      continue;
    }
    if (/[A-Za-z_$]/.test(c)) {
      let j = i + 1;
      while (j < n && /[A-Za-z0-9_$]/.test(src[j])) j++;
      out.push({ k: "id", v: src.slice(i, j), s: i, e: j });
      i = j;
      continue;
    }
    const two = src.slice(i, i + 2);
    const three = src.slice(i, i + 3);
    const p = three === "..." ? three : two === "::" || two === "->" || two === "&&" ? two : c;
    out.push({ k: "p", v: p, s: i, e: i + p.length });
    i += p.length;
  }
  return out;
}

function matchBrackets(t: Tok[]): number[] {
  const m = new Array<number>(t.length).fill(-1);
  const st: number[] = [];
  const open: Record<string, string> = { ")": "(", "]": "[", "}": "{" };
  for (let i = 0; i < t.length; i++) {
    const v = t[i].v;
    if (t[i].k !== "p") continue;
    if (v === "(" || v === "[" || v === "{") st.push(i);
    else if (v === ")" || v === "]" || v === "}") {
      // pop to the matching kind (tolerates a stray bracket)
      let k = st.length - 1;
      while (k >= 0 && t[st[k]].v !== open[v]) k--;
      if (k < 0) continue;
      const j = st[k];
      st.length = k;
      m[i] = j;
      m[j] = i;
    }
  }
  return m;
}

// ---------------------------------------------------------------- functions

export type CppFn = {
  name: string;
  kind: "func" | "lambda";
  bodyOpen: number; // token index of {
  bodyClose: number;
  params: string[]; // parameter names, without a lambda's self parameter
  paramTypes: string[];
  self: string | null; // `auto&& self` / `this auto&& self`: the name a lambda calls itself by
  ret: string | null; // return type text when known ("void", "long long", ...)
  stmtStart: number | null; // token index of the statement defining a lambda inside a function body
  cls: string | null; // enclosing class / struct
  isPublic: boolean;
  recursive: boolean;
};

const SPECIFIERS = new Set(["static", "inline", "constexpr", "consteval", "virtual", "explicit", "friend", "extern", "mutable"]);

function text(src: string, t: Tok[], a: number, b: number): string {
  // tokens a..b inclusive, as written
  return a > b ? "" : src.slice(t[a].s, t[b].e);
}

function splitTop(t: Tok[], a: number, b: number): [number, number][] {
  // a..b inclusive, split at commas outside () [] {} <>
  const parts: [number, number][] = [];
  let depth = 0, angle = 0, start = a;
  for (let i = a; i <= b; i++) {
    const v = t[i].v;
    if (t[i].k !== "p") continue;
    if (v === "(" || v === "[" || v === "{") depth++;
    else if (v === ")" || v === "]" || v === "}") depth--;
    else if (v === "<" && depth === 0) angle++;
    else if (v === ">" && depth === 0 && angle > 0) angle--;
    else if (v === "," && depth === 0 && angle === 0) {
      parts.push([start, i - 1]);
      start = i + 1;
    }
  }
  if (start <= b) parts.push([start, b]);
  return parts;
}

function parseParam(src: string, t: Tok[], a: number, b: number): { name: string | null; type: string; isThis: boolean } {
  let isThis = false;
  if (t[a]?.v === "this") {
    isThis = true;
    a++;
  }
  // drop a default value
  let depth = 0;
  for (let i = a; i <= b; i++) {
    const v = t[i].v;
    if (v === "(" || v === "[" || v === "{" || v === "<") depth++;
    else if (v === ")" || v === "]" || v === "}" || v === ">") depth--;
    else if (v === "=" && depth === 0) {
      b = i - 1;
      break;
    }
  }
  // drop trailing [N] (array parameters)
  while (b > a && t[b].v === "]") {
    let j = b;
    while (j > a && t[j].v !== "[") j--;
    b = j - 1;
  }
  const last = t[b];
  const named = b > a && last?.k === "id" && t[b - 1].v !== "::" && !["int", "long", "short", "char", "double", "float", "bool", "unsigned", "signed", "auto", "const"].includes(last.v);
  return named ? { name: last.v, type: text(src, t, a, b - 1), isThis } : { name: null, type: text(src, t, a, b), isThis };
}

function statementStart(t: Tok[], m: number[], from: number): number {
  // first token of the statement containing token `from` (scanning back to ; { } at this level)
  let i = from;
  while (i > 0) {
    const v = t[i - 1].v;
    if (t[i - 1].k === "p" && (v === ";" || v === "{" || v === "}")) {
      if (v === "}" && m[i - 1] >= 0 && i - 1 !== from) {
        // a } closing a braced initializer inside this statement would be unusual; treat } as a boundary
      }
      break;
    }
    if (t[i - 1].k === "p" && (v === ")" || v === "]") && m[i - 1] >= 0) i = m[i - 1];
    else i--;
  }
  return i;
}

export function findFunctions(src: string): { fns: CppFn[]; toks: Tok[]; match: number[] } {
  const t = tokenize(src);
  const m = matchBrackets(t);
  const fns: CppFn[] = [];
  // block stack: kind of each open {, plus class name and access for class bodies
  type Block = { kind: "ns" | "code" | "init"; cls: string | null; pub: boolean; close: number };
  const stack: Block[] = [{ kind: "ns", cls: null, pub: true, close: t.length }];

  for (let i = 0; i < t.length; i++) {
    while (stack.length > 1 && i > stack[stack.length - 1].close) stack.pop();
    const top = stack[stack.length - 1];
    const tok = t[i];
    if (top.cls && tok.k === "id" && (tok.v === "public" || tok.v === "private" || tok.v === "protected") && t[i + 1]?.v === ":")
      top.pub = tok.v === "public";
    if (!(tok.k === "p" && tok.v === "{") || m[i] < 0) continue;
    const close = m[i];

    // ---- function / lambda / control header: ... ) [qualifiers] [-> type] {
    let j = i - 1;
    let trailing: [number, number] | null = null;
    {
      let k = j;
      let arrow = -1;
      while (k >= 0) {
        const v = t[k].v;
        if (t[k].k === "p" && v === ")") break;
        if (v === "->") {
          arrow = k;
          k--;
          continue;
        }
        if (t[k].k === "id" || v === "::" || v === "<" || v === ">" || v === "," || v === "*" || v === "&" || v === "&&") {
          k--;
          continue;
        }
        break;
      }
      if (k >= 0 && t[k].v === ")") {
        // between ) and {: only qualifiers, or a trailing return type
        const qual = t.slice(k + 1, arrow >= 0 ? arrow : i).every((x) => ["const", "noexcept", "override", "final", "mutable", "constexpr", "volatile", "&", "&&"].includes(x.v));
        if (qual) {
          j = k;
          if (arrow >= 0) trailing = [arrow + 1, i - 1];
        }
      }
    }
    let kind: Block["kind"] | null = null;
    if (j >= 0 && t[j].v === ")" && m[j] >= 0) {
      const po = m[j];
      const before = po - 1;
      if (before >= 0 && t[before].v === "]" && m[before] >= 0) {
        // lambda: [captures](params) ... {
        kind = "code";
        const cap = m[before];
        let name: string | null = null;
        let nameTok = -1;
        let k = cap - 1;
        if (t[k]?.v === "(" && t[k - 1]?.k === "id") {
          // wrapper(lambda) as in y_combinator([&](auto self, ...) {...}), or function<...> f([&](...) {...})
          if (t[k - 2]?.v === "=") k -= 2;
          else if (t[k - 2] && (t[k - 2].v === ">" || t[k - 2].k === "id")) {
            name = t[k - 1].v;
            nameTok = k - 1;
          }
        }
        if (!name && t[k]?.v === "=" && t[k - 1]?.k === "id") {
          name = t[k - 1].v;
          nameTok = k - 1;
        }
        fns.push(makeFn(src, t, m, "lambda", name, po, j, i, close, trailing, nameTok, top, stack));
      } else if (before >= 0 && t[before].k === "id" && !KEYWORDS.has(t[before].v)) {
        if (top.kind === "ns") {
          kind = "code";
          fns.push(makeFn(src, t, m, "func", t[before].v, po, j, i, close, trailing, before, top, stack));
        } else kind = "code"; // a macro loop like rep(i, 0, n) { ... }
      } else if (before >= 0 && t[before].k === "id") kind = "code"; // if / for / while / switch / catch
      else kind = "code";
    }
    if (!kind) {
      const prev = t[i - 1];
      if (!prev || (prev.k === "p" && (prev.v === ";" || prev.v === "{" || prev.v === "}"))) kind = top.kind === "code" ? "code" : "ns";
      else if (prev.k === "id" && (prev.v === "else" || prev.v === "do" || prev.v === "try")) kind = "code";
      else if (prev.v === ":" && top.kind === "code") kind = "code";
      else {
        // class / struct / union / enum / namespace header?
        let k = i - 1;
        let header: string | null = null;
        let clsName: string | null = null;
        while (k >= 0) {
          const v = t[k].v;
          if (t[k].k === "p" && (v === ";" || v === "{" || v === "}" || v === "=" || v === "(")) break;
          if (t[k].k === "p" && (v === ")" || v === "]") && m[k] >= 0) {
            k = m[k] - 1;
            continue;
          }
          if (t[k].k === "id" && ["class", "struct", "union", "enum", "namespace"].includes(v)) {
            header = v;
            clsName = t[k + 1]?.k === "id" && t[k + 1].v !== "class" ? t[k + 1].v : null;
            if (v === "enum" && t[k + 1]?.v === "class") clsName = t[k + 2]?.v ?? null;
            break;
          }
          k--;
        }
        if (header) {
          stack.push({ kind: "ns", cls: header === "namespace" ? null : clsName, pub: header !== "class", close });
          continue;
        }
        kind = "init";
      }
    }
    stack.push({ kind, cls: null, pub: true, close });
  }

  // recursion: the body calls its own name (or its self parameter)
  for (const f of fns) {
    const callee = f.self ?? f.name;
    if (!callee) continue;
    for (let i = f.bodyOpen + 1; i < f.bodyClose; i++)
      if (t[i].k === "id" && t[i].v === callee && t[i + 1]?.v === "(" && t[i - 1]?.v !== ".") {
        f.recursive = true;
        break;
      }
  }
  return { fns, toks: t, match: m };
}

function makeFn(
  src: string, t: Tok[], m: number[], kind: "func" | "lambda", name: string | null, po: number, pc: number,
  open: number, close: number, trailing: [number, number] | null, nameTok: number,
  top: { kind: string; cls: string | null; pub: boolean }, stack: { kind: string; cls: string | null }[],
): CppFn {
  const params: string[] = [];
  const paramTypes: string[] = [];
  let self: string | null = null;
  const parts = po + 1 <= pc - 1 ? splitTop(t, po + 1, pc - 1) : [];
  parts.forEach(([a, b], idx) => {
    const p = parseParam(src, t, a, b);
    if (p.type === "void" && !p.name) return;
    const autoType = /^(const\s*)?auto\s*(&&|&)?$/.test(p.type.replace(/\s+/g, " ").trim());
    if (idx === 0 && kind === "lambda" && p.name && (p.isThis || autoType)) {
      // a lambda that takes itself first: recursive through that name (checked again below for plain auto)
      const calls = t.slice(open + 1, close).some((x, k) => x.v === p.name && t[open + 2 + k]?.v === "(");
      if (p.isThis || calls) {
        self = p.name;
        if (!name) name = p.name;
        return;
      }
    }
    if (p.name && !p.type.includes("...")) {
      params.push(p.name);
      paramTypes.push(p.type);
    }
  });

  let ret: string | null = null;
  if (trailing) ret = text(src, t, trailing[0], trailing[1]);
  else if (kind === "func" && nameTok >= 0) {
    // the tokens before the name, back to the start of the declaration
    let a = nameTok - 1;
    while (a >= 0 && t[a].v === "::") a -= 2; // Class::name
    let k = a;
    while (k >= 0) {
      const v = t[k].v;
      if (t[k].k === "p" && (v === ";" || v === "{" || v === "}" || v === ":" )) break;
      if (v === ">" ) {
        // template<...> before the type: stop at it
        let d = 0, q = k;
        for (; q >= 0; q--) {
          if (t[q].v === ">") d++;
          else if (t[q].v === "<") d--;
          if (d === 0) break;
        }
        if (q > 0 && t[q - 1].v === "template") break;
        k = q - 1;
        continue;
      }
      if (t[k].k === "p" && v === "]" && t[k - 1]?.v === "]") break; // [[attribute]]
      k--;
    }
    const toks = t.slice(k + 1, a + 1).filter((x) => !SPECIFIERS.has(x.v));
    ret = toks.length ? src.slice(toks[0].s, toks[toks.length - 1].e) : null;
  } else if (kind === "lambda" && nameTok >= 0) {
    // function<R(Args...)> name = [...] or function<R(Args...)> name([...])
    const st = statementStart(t, m, nameTok);
    const decl = text(src, t, st, nameTok - 1).replace(/\s+/g, " ");
    const fm = /function\s*<\s*(.+?)\s*\(/.exec(decl);
    if (fm) ret = fm[1];
  }
  if (ret && /^(auto|decltype\s*\(\s*auto\s*\))$/.test(ret.trim())) ret = null;

  let stmtStart: number | null = null;
  if (kind === "lambda" && nameTok >= 0 && top.kind === "code") stmtStart = statementStart(t, m, nameTok);
  let cls: string | null = null;
  for (let k = stack.length - 1; k >= 0; k--)
    if (stack[k].cls) {
      cls = stack[k].cls;
      break;
    }
  return {
    name: name ?? "lambda", kind, bodyOpen: open, bodyClose: close, params, paramTypes, self, ret, stmtStart,
    cls, isPublic: top.pub, recursive: false,
  };
}

// ---------------------------------------------------------------- rewriting

export type Instrumented = {
  code: string;
  traced: string[];
  missing: string[];
  globals: string[]; // traced functions defined once, outside any function and class
  lc: { method: string; ret: string; params: { name: string; type: string }[] } | null;
};

export function instrument(src: string, fnsField: string): Instrumented {
  const { fns, toks: t, match: m } = findFunctions(src);
  const names = fnsField.split(/[\s,]+/).filter(Boolean);
  const all = new Set(fns.map((f) => f.name));
  const chosen = names.length ? fns.filter((f) => names.includes(f.name)) : fns.filter((f) => f.recursive);
  const traced = [...new Set(chosen.map((f) => f.name))];
  const missing = names.filter((n) => !all.has(n));

  // where each function body starts, so a return inside a nested lambda / local class is left to it
  const bodies = new Map<number, number>();
  for (const f of fns) bodies.set(f.bodyOpen, f.bodyClose);

  const edits: { at: number; end: number; text: string }[] = [];
  chosen.forEach((f, k) => {
    // returns of this body (not of nested lambdas / functions)
    const rets: { a: number; b: number }[] = [];
    for (let i = f.bodyOpen + 1; i < f.bodyClose; i++) {
      if (t[i].v === "{" && bodies.has(i)) {
        i = bodies.get(i)!;
        continue;
      }
      if (t[i].k === "id" && (t[i].v === "struct" || t[i].v === "class")) {
        // a local class: skip its body
        let q = i;
        while (q < f.bodyClose && t[q].v !== "{" && t[q].v !== ";") q++;
        if (t[q]?.v === "{") i = m[q];
        continue;
      }
      if (t[i].k === "id" && t[i].v === "return") {
        let q = i + 1, depth = 0;
        for (; q < f.bodyClose; q++) {
          const v = t[q].v;
          if (v === "(" || v === "[" || v === "{") depth++;
          else if (v === ")" || v === "]" || v === "}") depth--;
          else if (v === ";" && depth === 0) break;
        }
        if (q > i + 1) rets.push({ a: i + 1, b: q - 1 });
        i = q;
      }
    }
    const isVoid = f.ret ? /^void$/.test(f.ret.trim()) : rets.length === 0;
    const label = JSON.stringify(f.name);
    edits.push({
      at: t[f.bodyOpen].e,
      end: t[f.bodyOpen].e,
      text: ` _TrFrame _trf(${k}, ${label}, _tr::args(${f.params.join(", ")}), ${isVoid});`,
    });
    if (!isVoid) {
      const plainRet = f.ret ? f.ret.replace(/\bconst\b/g, "").replace(/&+\s*$/, "").trim() : null;
      for (const r of rets) {
        const braced = t[r.a].v === "{" && m[r.a] === r.b;
        if (braced && !plainRet) continue; // `return {a, b};` with an unknown type: left as is (shown as ?)
        edits.push({ at: t[r.a].s, end: t[r.a].s, text: braced ? `_trf.ret((${plainRet}` : "_trf.ret((" });
        edits.push({ at: t[r.b].e, end: t[r.b].e, text: "))" });
      }
    }
    if (f.stmtStart != null) edits.push({ at: t[f.stmtStart].s, end: t[f.stmtStart].s, text: `++_tr::gen[${k}]; ` });
  });

  // apply from the end, so earlier positions stay valid (inserts at the same spot keep their order)
  edits.sort((x, y) => y.at - x.at);
  let code = src;
  for (const e of edits) code = code.slice(0, e.at) + e.text + code.slice(e.end);

  // LeetCode: the public Solution method that no other Solution method calls
  let lc: Instrumented["lc"] = null;
  if (/^\s*class\s+Solution\b/m.test(src)) {
    const methods = fns.filter((f) => f.kind === "func" && f.cls === "Solution" && f.isPublic && f.name !== "Solution");
    const calledBySibling = (f: CppFn) =>
      methods.some((g) => g !== f && t.slice(g.bodyOpen, g.bodyClose).some((x, i) => x.v === f.name && t[g.bodyOpen + i + 1]?.v === "("));
    const pick = methods.find((f) => !calledBySibling(f)) ?? methods[0];
    if (pick)
      lc = {
        method: pick.name,
        ret: pick.ret ?? "auto",
        params: pick.params.map((name, i) => ({ name, type: pick.paramTypes[i] })),
      };
  }
  const globals = [...new Set(chosen.filter((f) => !f.cls && (f.kind === "func" || f.stmtStart == null)).map((f) => f.name))];
  return { code, traced, missing, globals, lc };
}

// ---------------------------------------------------------------- LeetCode test cases -> main()

type LcVal = { raw: string; v: null | boolean | string | LcVal[] | { num: string } };

function parseLcValue(s: string, pos: { i: number }): LcVal {
  const ws = () => {
    while (pos.i < s.length && /\s/.test(s[pos.i])) pos.i++;
  };
  ws();
  const start = pos.i;
  const c = s[pos.i];
  let v: LcVal["v"];
  if (c === "[") {
    pos.i++;
    const items: LcVal[] = [];
    ws();
    if (s[pos.i] === "]") pos.i++;
    else
      for (;;) {
        items.push(parseLcValue(s, pos));
        ws();
        if (s[pos.i] === ",") pos.i++;
        else if (s[pos.i] === "]") {
          pos.i++;
          break;
        } else throw new Error(`expected , or ] at "${s.slice(pos.i, pos.i + 12)}"`);
      }
    v = items;
  } else if (c === '"') {
    let j = pos.i + 1;
    while (j < s.length && s[j] !== '"') j += s[j] === "\\" ? 2 : 1;
    v = JSON.parse(s.slice(pos.i, j + 1)) as string;
    pos.i = j + 1;
  } else {
    const mm = /^(true|false|null|-?\d+(\.\d+)?([eE][-+]?\d+)?)/.exec(s.slice(pos.i));
    if (!mm) throw new Error(`can't read a value at "${s.slice(pos.i, pos.i + 12)}"`);
    pos.i += mm[0].length;
    v = mm[0] === "true" ? true : mm[0] === "false" ? false : mm[0] === "null" ? null : { num: mm[0] };
  }
  return { raw: s.slice(start, pos.i).trim(), v };
}

/** LeetCode example text or console format -> one list of argument values per test case. */
export function lcCases(text: string, params: string[]): LcVal[][] {
  const lines = text
    .split("\n")
    .map((l) => l.trim())
    .map((l) => (/^(Output|Explanation|Example|Constraints)\b/.test(l) ? "" : l.replace(/^Input\s*:\s*/, "")));
  const body = lines.join("\n").trim();
  if (!body) {
    if (params.length) throw new Error(`Add a test case: it takes ${params.join(", ")}`);
    return [[]];
  }
  if (/^[A-Za-z_]\w*\s*=/.test(body)) {
    return body
      .split(/\n\s*\n/)
      .filter((b) => b.trim())
      .map((block) => {
        const s = block.split("\n").map((l) => l.trim().replace(/,$/, "")).filter(Boolean).join(", ");
        const pos = { i: 0 };
        const got: Record<string, LcVal> = {};
        const order: LcVal[] = [];
        while (pos.i < s.length) {
          const nm = /^\s*,?\s*([A-Za-z_]\w*)\s*=\s*/.exec(s.slice(pos.i));
          if (!nm) throw new Error(`expected "name = value" at "${s.slice(pos.i, pos.i + 16)}"`);
          pos.i += nm[0].length;
          const val = parseLcValue(s, pos);
          got[nm[1]] = val;
          order.push(val);
        }
        const byName = params.every((p) => p in got);
        return byName ? params.map((p) => got[p]) : order;
      });
  }
  const vals = body
    .split("\n")
    .filter((l) => l.trim())
    .map((l) => parseLcValue(l, { i: 0 }));
  const k = Math.max(params.length, 1);
  if (vals.length % k) throw new Error(`${vals.length} values, but the method takes ${params.length} argument(s) per test case`);
  const out: LcVal[][] = [];
  for (let i = 0; i < vals.length; i += k) out.push(vals.slice(i, i + k));
  return out;
}

const norm = (type: string) => type.replace(/\bstd::/g, "").replace(/\bconst\b/g, "").replace(/&/g, "").replace(/\s+/g, "");

function lcLiteral(val: LcVal, type: string, where: string): string {
  const ty = norm(type);
  const v = val.v;
  const vec = /^vector<(.+)>$/.exec(ty);
  if (vec) {
    if (!Array.isArray(v)) throw new Error(`${where}: expected a list for ${type}`);
    return "{" + v.map((x, i) => lcLiteral(x, vec[1], `${where}[${i}]`)).join(", ") + "}";
  }
  if (ty === "TreeNode*") {
    if (v === null) return "nullptr";
    if (!Array.isArray(v)) throw new Error(`${where}: expected a list like [3,9,20,null,null,15,7]`);
    return "_lc::tree({" + v.map((x) => (x.v === null ? "std::nullopt" : x.raw)).join(", ") + "})";
  }
  if (ty === "ListNode*") {
    if (v === null) return "nullptr";
    if (!Array.isArray(v)) throw new Error(`${where}: expected a list like [1,2,3]`);
    return "_lc::list({" + v.map((x) => x.raw).join(", ") + "})";
  }
  if (ty === "string") {
    if (typeof v !== "string") throw new Error(`${where}: expected a "string"`);
    return JSON.stringify(v);
  }
  if (ty === "char") {
    if (typeof v !== "string" || v.length !== 1) throw new Error(`${where}: expected one character like "a"`);
    return "'" + (v === "'" || v === "\\" ? "\\" + v : v) + "'";
  }
  if (ty === "bool") {
    if (typeof v !== "boolean") throw new Error(`${where}: expected true or false`);
    return String(v);
  }
  if (/^(int|long|longlong|unsignedint|unsigned|unsignedlonglong|longint|short|double|float|int64_t|int32_t|uint64_t|uint32_t|size_t)$/.test(ty)) {
    if (!v || typeof v !== "object" || Array.isArray(v)) throw new Error(`${where}: expected a number`);
    return (v as { num: string }).num;
  }
  throw new Error(`${where}: the tracer can't build a ${type} argument yet`);
}

/** main() for LeetCode code: builds each test case's arguments, calls the method, reports the result. */
export function lcMain(lc: NonNullable<Instrumented["lc"]>, casesText: string): string {
  const names = lc.params.map((p) => p.name);
  const cases = lcCases(casesText, names);
  const lines: string[] = ["", "int main() {"];
  cases.forEach((args, c) => {
    if (args.length !== lc.params.length)
      throw new Error(`test case ${c + 1} has ${args.length} value(s); ${lc.method}() takes ${lc.params.length}: ${names.join(", ")}`);
    const decl = lc.params.map((p, i) => {
      const type = p.type.replace(/\bconst\b/g, "").replace(/&+\s*$/, "").replace(/&/g, "").trim();
      return `${type} _a${i} = ${lcLiteral(args[i], p.type, `test case ${c + 1}, ${p.name}`)};`;
    });
    const call = `${lc.method}(${args.map((a) => a.raw).join(", ")})`;
    const invoke = `_s.${lc.method}(${lc.params.map((_, i) => `_a${i}`).join(", ")})`;
    const shown = /^\s*void\s*$/.test(lc.ret) ? `${invoke}; std::string _r = ${lc.params.length ? "_lc::show(_a0)" : '"void"'};` : `std::string _r = _lc::show(${invoke});`;
    lines.push(
      `  { _tr::curCase = ${c}; ${decl.join(" ")} Solution _s; ${shown} _tr::emit("C\\t${c}\\t" + _tr::clean(${JSON.stringify(call)}, 2000) + "\\t" + _tr::clean(_r, 4000) + "\\n"); }`,
    );
  });
  lines.push("}", "");
  return lines.join("\n");
}

// ---------------------------------------------------------------- reading the trace

export function parseTrace(traceText: string, ended: "crash" | "stopped" | null): { calls: Call[]; total: number; cases: TraceResult["cases"] } {
  const calls: Call[] = [];
  const cases: TraceResult["cases"] = [];
  let total = -1;
  for (const line of traceText.split("\n")) {
    if (!line) continue;
    const f = line.split("\t");
    if (f[0] === "B" && f.length >= 8) {
      calls.push({ id: +f[1], p: +f[2], fn: f[3], a: f[4], r: null, s: +f[5], e: -1, c: +f[6], g: +f[7] });
    } else if (f[0] === "E" && f.length >= 4) {
      const c = calls[+f[1]];
      if (c) {
        c.e = +f[2];
        c.r = f.slice(3).join("\t");
      }
    } else if (f[0] === "C" && f.length >= 4) cases[+f[1]] = { call: f[2], result: f.slice(3).join("\t") };
    else if (f[0] === "T") total = +f[1];
  }
  for (const c of calls)
    if (c.e < 0) {
      // never returned: the program crashed, or was stopped by the time limit, inside it
      c.err = ended !== null;
      c.r = ended === "crash" ? "crashed" : ended === "stopped" ? "still running when stopped" : null;
    }
  return { calls, total: total < 0 ? calls.length : total, cases: cases.filter(Boolean) };
}

// ---------------------------------------------------------------- workers

// Compiles in a module worker (the clang bundle is an ES module). Kept alive between runs: loading clang is the slow part.
// segviz: for the Generic seg tree visualizer tab (defines SEG_VIZ and includes public/tracer-cpp/segviz.hpp).
export const COMPILE_WORKER_SOURCE = `
let runClang = null, headers = null;
self.onmessage = async (e) => {
  const m = e.data;
  try {
    if (!runClang) {
      try { ({ runClang } = await import(m.origin + "${CLANG_LOCAL}")); }
      catch { ({ runClang } = await import("${CLANG_BUNDLE}")); }
    }
    if (!headers) {
      const get = async (p) => (await fetch(m.origin + "/tracer-cpp/" + p)).text();
      headers = { "_tr.hpp": await get("tr.hpp"), "_lc.hpp": await get("lc.hpp"), "_segviz.hpp": await get("segviz.hpp"),
                  bits: { "stdc++.h": await get("bits/stdc++.h") } };
    }
    let stderr = "";
    const dec = new TextDecoder();
    const files = { ...headers, "a.cpp": m.code };
    const args = ["clang++", "-std=c++23", "-O1", "-fno-exceptions", "-fno-caret-diagnostics",
      "-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_DEBUG", "-Wl,-z,stack-size=8388608", "-I", ".",
      "-include", "_tr.hpp", ...(m.segviz ? ["-DSEG_VIZ", "-include", "_segviz.hpp"] : []), ...(m.lc ? ["-include", "_lc.hpp"] : []),
      "a.cpp", "-o", "a.wasm"];
    let last = 0;
    const out = await runClang(args, files, {
      stderr: (b) => { if (b) stderr += dec.decode(b); },
      fetchProgress: ({ totalLength, doneLength }) => {
        const pct = totalLength ? Math.floor((100 * doneLength) / totalLength) : 0;
        if (pct !== last) { last = pct; self.postMessage({ id: m.id, type: "progress", pct }); }
      },
    }).catch((err) => { if (err && err.code !== undefined) return null; throw err; });
    if (!out || !out["a.wasm"]) self.postMessage({ id: m.id, type: "compileError", stderr });
    else self.postMessage({ id: m.id, type: "compiled", wasm: out["a.wasm"], stderr });
  } catch (err) {
    self.postMessage({ id: m.id, type: "fatal", message: String((err && err.message) || err) });
  }
};
`;

// Runs the compiled program with a minimal WASI (stdin from the Input box; fd 1 / 2 / 3 back to the page).
// Output is sent as it is written, so a run stopped by the time limit still shows what it did.
export const RUN_WORKER_SOURCE = `
self.onmessage = async (e) => {
  const m = e.data;
  const stdin = new TextEncoder().encode(m.stdin);
  let mem = null, pos = 0, outBytes = 0;
  const chunks = { 1: [], 2: [], 3: [] };
  let pending = 0;
  const dec = new TextDecoder();
  const flush = () => {
    if (!pending) return;
    self.postMessage({ id: m.id, type: "chunk", out: dec.decode(concat(chunks[1])), err: dec.decode(concat(chunks[2])), trace: dec.decode(concat(chunks[3])) });
    chunks[1] = []; chunks[2] = []; chunks[3] = []; pending = 0;
  };
  const concat = (list) => { let n = 0; for (const c of list) n += c.length; const o = new Uint8Array(n); let k = 0; for (const c of list) { o.set(c, k); k += c.length; } return o; };
  class Exit { constructor(code) { this.code = code; } }
  const view = () => new DataView(mem.buffer);
  const ENOSYS = 52, EBADF = 8, ESPIPE = 70;
  const imp = {
    args_sizes_get: (c, s) => { view().setUint32(c, 0, true); view().setUint32(s, 0, true); return 0; },
    args_get: () => 0,
    environ_sizes_get: (c, s) => { view().setUint32(c, 0, true); view().setUint32(s, 0, true); return 0; },
    environ_get: () => 0,
    fd_write: (fd, iovs, n, nw) => {
      const v = view(); let total = 0;
      for (let i = 0; i < n; i++) {
        const p = v.getUint32(iovs + i * 8, true), l = v.getUint32(iovs + i * 8 + 4, true);
        total += l;
        if (fd < 1 || fd > 3) continue;
        if (fd !== 3) { if (outBytes > m.maxOut) continue; outBytes += l; }
        chunks[fd].push(new Uint8Array(mem.buffer, p, l).slice());
        pending += l;
      }
      // sent right away: if the time limit kills this worker, the page still has every call so far
      flush();
      v.setUint32(nw, total, true);
      return fd >= 1 && fd <= 3 ? 0 : EBADF;
    },
    fd_read: (fd, iovs, n, nr) => {
      if (fd !== 0) return EBADF;
      const v = view(); let total = 0;
      for (let i = 0; i < n; i++) {
        const p = v.getUint32(iovs + i * 8, true), l = v.getUint32(iovs + i * 8 + 4, true);
        const k = Math.min(l, stdin.length - pos);
        new Uint8Array(mem.buffer, p, k).set(stdin.subarray(pos, pos + k));
        pos += k; total += k;
        if (k < l) break;
      }
      v.setUint32(nr, total, true);
      return 0;
    },
    fd_fdstat_get: (fd, p) => {
      if (fd > 3) return EBADF;
      const v = view(); v.setUint8(p, 2); v.setUint16(p + 2, 0, true);
      v.setBigUint64(p + 8, 0xffffffffn, true); v.setBigUint64(p + 16, 0xffffffffn, true); return 0;
    },
    fd_fdstat_set_flags: () => 0,
    fd_prestat_get: () => EBADF,
    fd_prestat_dir_name: () => EBADF,
    fd_seek: () => ESPIPE,
    fd_close: () => 0,
    fd_sync: () => 0,
    proc_exit: (code) => { throw new Exit(code); },
    sched_yield: () => 0,
    clock_time_get: (id, prec, p) => { view().setBigUint64(p, BigInt(Math.round((id === 0 ? Date.now() : performance.now()) * 1e6)), true); return 0; },
    clock_res_get: (id, p) => { view().setBigUint64(p, 1000n, true); return 0; },
    random_get: (p, l) => { crypto.getRandomValues(new Uint8Array(mem.buffer, p, l)); return 0; },
    poll_oneoff: () => ENOSYS,
  };
  const wasi = new Proxy(imp, { get: (t, k) => t[k] ?? (() => ENOSYS) });
  const t0 = performance.now();
  let crash = null, code = 0;
  try {
    const inst = await WebAssembly.instantiate(await WebAssembly.compile(m.wasm), { wasi_snapshot_preview1: wasi });
    mem = inst.exports.memory;
    self.postMessage({ id: m.id, type: "started" });
    inst.exports._start();
  } catch (err) {
    if (err instanceof Exit) code = err.code;
    else crash = String((err && err.message) || err);
  }
  flush();
  self.postMessage({ id: m.id, type: "done", crash, code, ms: Math.round(performance.now() - t0) });
};
`;

/** Plain-words version of a WebAssembly trap. */
export function crashText(trap: string, stderr: string): string {
  const lib = /libc\+\+ Hardening assertion (.*)/.exec(stderr);
  if (lib) return `Crashed: ${lib[1].trim()} (a standard-library check failed)`;
  if (/Maximum call stack|call stack exhausted|stack overflow/i.test(trap))
    return "Crashed: stack overflow. The recursion went too deep, or it never reaches a base case.";
  if (/memory access out of bounds/i.test(trap))
    return "Crashed: memory access out of bounds (a bad index into a plain array, or a null / dangling pointer).";
  if (/divide by zero|integer overflow/i.test(trap)) return `Crashed: ${trap.replace(/^RuntimeError:\s*/, "")}.`;
  if (/unreachable/i.test(trap)) return "Crashed: the program aborted (a failed assert(), abort(), or a check in the standard library).";
  return `Crashed: ${trap}`;
}
