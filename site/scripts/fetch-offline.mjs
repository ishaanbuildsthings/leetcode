// Downloads the DP debugger's two big dependencies into public/vendor (gitignored), so it works with no internet:
//   Pyodide (Python in WebAssembly): only the core files, since the tracer uses nothing past the standard library
//   @yowasp/clang (the C++ compiler in WebAssembly)
// The debugger tries these local copies first and falls back to cdn.jsdelivr.net. Run once (and again after the
// versions in lib/tracer.ts / lib/cpp-tracer.ts change):  npm run fetch:offline
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const siteDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const vendor = path.join(siteDir, "public/vendor");

// the versions the debugger asks for, read from its own source (so the two never disagree)
const read = (file, re) => {
  const m = fs.readFileSync(path.join(siteDir, file), "utf8").match(re);
  if (!m) throw new Error(`fetch-offline: no version found in ${file}`);
  return m[1];
};
const pyodide = read("lib/tracer.ts", /PYODIDE_VERSION = "([^"]+)"/);
const clang = read("lib/cpp-tracer.ts", /CLANG_VERSION = "([^"]+)"/);

const files = [
  ...["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"].map((f) => ({
    url: `https://cdn.jsdelivr.net/pyodide/v${pyodide}/full/${f}`,
    to: `pyodide/${pyodide}/${f}`,
  })),
  ...["bundle.js", "llvm.core.wasm", "llvm.core2.wasm", "llvm.core3.wasm", "llvm.core4.wasm", "llvm-resources.tar"].map((f) => ({
    url: `https://cdn.jsdelivr.net/npm/@yowasp/clang@${clang}/gen/${f}`,
    to: `clang/${clang}/gen/${f}`,
  })),
];

// (uncompressed, so content-length is the file's real size and can be checked)
const plain = { headers: { "accept-encoding": "identity" } };
let total = 0;
for (const { url, to } of files) {
  const dest = path.join(vendor, to);
  const head = await fetch(url, { method: "HEAD", ...plain });
  if (!head.ok) throw new Error(`fetch-offline: ${url} answered ${head.status}`);
  const size = Number(head.headers.get("content-length"));
  if (fs.existsSync(dest) && size && fs.statSync(dest).size === size) {
    console.log(`have  ${to}`);
    total += size;
    continue;
  }
  const res = await fetch(url, plain);
  if (!res.ok) throw new Error(`fetch-offline: ${url} answered ${res.status}`);
  const buf = Buffer.from(await res.arrayBuffer());
  if (size && buf.length !== size) throw new Error(`fetch-offline: ${to} came back ${buf.length} bytes, expected ${size}`);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest + ".part", buf);
  fs.renameSync(dest + ".part", dest); // (a cut-off download never leaves a half file under the real name)
  console.log(`got   ${to} (${(buf.length / 1e6).toFixed(1)} MB)`);
  total += buf.length;
}
// every file the clang bundle loads next to itself must be here (a new version can add one)
const bundle = fs.readFileSync(path.join(vendor, `clang/${clang}/gen/bundle.js`), "utf8");
const wanted = [...bundle.matchAll(/new URL\("\.\/([^"]+)", import\.meta\.url\)/g)].map((m) => m[1]);
const missing = wanted.filter((f) => !files.some(({ to }) => to === `clang/${clang}/gen/${f}`));
if (missing.length) throw new Error(`fetch-offline: the clang bundle also loads ${missing.join(", ")}: add them to the list`);
console.log(`public/vendor: ${files.length} files, ${(total / 1e6).toFixed(0)} MB. The DP debugger now works offline.`);
