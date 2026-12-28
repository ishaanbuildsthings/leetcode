// Downloads the DP debugger's two big dependencies into public/vendor (gitignored), so it works with no internet:
//   Pyodide (Python in WebAssembly): the core files, plus sortedcontainers (LeetCode's SortedList)
//   @yowasp/clang (the C++ compiler in WebAssembly)
// The debugger tries these local copies first and falls back to cdn.jsdelivr.net. Run once (and again after the
// versions in lib/tracer.ts / lib/cpp-tracer.ts change):  npm run fetch:offline
//
// Every file must match its SHA-256 in scripts/offline-hashes.json (committed), so a tampered or swapped download is
// refused, and so is a file already on disk that changed. A new version has no hashes yet: check the release, then
// record them with  npm run fetch:offline -- --pin  (that trusts whatever it downloads, so only run it on purpose).
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const siteDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const vendor = path.join(siteDir, "public/vendor");
const hashFile = path.join(siteDir, "scripts/offline-hashes.json");
const pinned = JSON.parse(fs.readFileSync(hashFile, "utf8"));
const pin = process.argv.includes("--pin");

// the versions the debugger asks for, read from its own source (so the two never disagree)
const read = (file, re) => {
  const m = fs.readFileSync(path.join(siteDir, file), "utf8").match(re);
  if (!m) throw new Error(`fetch-offline: no version found in ${file}`);
  return m[1];
};
const pyodide = read("lib/tracer.ts", /PYODIDE_VERSION = "([^"]+)"/);
const clang = read("lib/cpp-tracer.ts", /CLANG_VERSION = "([^"]+)"/);

const files = [
  ...["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json", read("lib/tracer.ts", /SORTED_WHEEL = "([^"]+)"/)].map((f) => ({
    url: `https://cdn.jsdelivr.net/pyodide/v${pyodide}/full/${f}`,
    to: `pyodide/${pyodide}/${f}`,
  })),
  ...["bundle.js", "llvm.core.wasm", "llvm.core2.wasm", "llvm.core3.wasm", "llvm.core4.wasm", "llvm-resources.tar"].map((f) => ({
    url: `https://cdn.jsdelivr.net/npm/@yowasp/clang@${clang}/gen/${f}`,
    to: `clang/${clang}/gen/${f}`,
  })),
];

if (!pin) {
  const unpinned = files.filter(({ to }) => !pinned[to]).map(({ to }) => to);
  if (unpinned.length)
    throw new Error(
      `fetch-offline: no pinned hash for ${unpinned.join(", ")} (a new version?). Check the release is genuine, then run ` +
        "npm run fetch:offline -- --pin to download and record them.",
    );
}

const sha256 = (buf) => crypto.createHash("sha256").update(buf).digest("hex");
let total = 0, newPins = 0;
for (const { url, to } of files) {
  const dest = path.join(vendor, to);
  if (fs.existsSync(dest)) {
    const have = fs.readFileSync(dest);
    if (pinned[to] && sha256(have) === pinned[to]) {
      console.log(`have  ${to}`);
      total += have.length;
      continue;
    }
    console.log(`redo  ${to} (it doesn't match its pinned hash)`);
  }
  // (uncompressed, so the bytes are the file itself)
  const res = await fetch(url, { headers: { "accept-encoding": "identity" } });
  if (!res.ok) throw new Error(`fetch-offline: ${url} answered ${res.status}`);
  const buf = Buffer.from(await res.arrayBuffer());
  const got = sha256(buf);
  if (pinned[to] && got !== pinned[to])
    throw new Error(`fetch-offline: ${to} doesn't match its pinned SHA-256 (got ${got}, expected ${pinned[to]}). Not saved.`);
  if (!pinned[to]) {
    pinned[to] = got;
    newPins++;
  }
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest + ".part", buf);
  fs.renameSync(dest + ".part", dest); // (a cut-off download never leaves a half file under the real name)
  console.log(`got   ${to} (${(buf.length / 1e6).toFixed(1)} MB)`);
  total += buf.length;
}
if (newPins) {
  fs.writeFileSync(hashFile, JSON.stringify(Object.fromEntries(Object.entries(pinned).sort()), null, 2) + "\n");
  console.log(`pinned ${newPins} new hashes in scripts/offline-hashes.json: commit it`);
}
// every file the clang bundle loads next to itself must be here (a new version can add one)
const bundle = fs.readFileSync(path.join(vendor, `clang/${clang}/gen/bundle.js`), "utf8");
const wanted = [...bundle.matchAll(/new URL\("\.\/([^"]+)", import\.meta\.url\)/g)].map((m) => m[1]);
const missing = wanted.filter((f) => !files.some(({ to }) => to === `clang/${clang}/gen/${f}`));
if (missing.length) throw new Error(`fetch-offline: the clang bundle also loads ${missing.join(", ")}: add them to the list`);
console.log(`public/vendor: ${files.length} files, ${(total / 1e6).toFixed(0)} MB, all matching their pinned SHA-256. The DP debugger works offline.`);
