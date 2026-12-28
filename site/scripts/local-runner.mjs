// Runs the test generator & shrinker's file on this computer, for the page's "Run it here" panel:
// real pypy3 / python3 / g++, the same as running the file in a terminal. Start it only when you want it:
//   npm run runner
// Nothing runs code until this is started, and it stops with Ctrl-C. It is never part of the website, so it can't be
// deployed. It runs the code you paste as you, with no sandbox, exactly like running the file yourself.
//
// Who can use it:
//   - it listens on 127.0.0.1 only, so nothing else on the network can reach it
//   - every request needs a random token made fresh at each start. The token is written to .local-runner.json
//     (gitignored, readable only by you), and only this site's own dev server hands it to its own pages
//     (app/api/local-runner: dev mode only, localhost only). Other websites can't read it: browsers don't let a page
//     read another site's replies
//   - the request must come from a localhost page (its Origin), and be addressed to 127.0.0.1 or localhost (its
//     Host), so a website that points its own name at 127.0.0.1 (DNS rebinding) is refused
//   - it runs only fixed programs (python, or g++ then the program it built), never a shell, so a request can't pick
//     what runs; it can only send the file's text
// Limits: one run at a time (a new one stops the old), 1 MB of code, 1 MB of output, 3 minutes, after which the run
// and everything it started are killed. Each run gets a new folder in the temp directory, deleted after.
import { spawn, spawnSync } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const siteDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const pairingFile = path.join(siteDir, ".local-runner.json");
const FIRST_PORT = Number(process.env.RUNNER_PORT) || 3917; // if taken, the next free one (the page finds it in pairingFile)
const MAX_CODE = 1 << 20;
const MAX_OUTPUT = 1 << 20;
const MAX_SECONDS = 180; // (looking for 5 different failing tests can take a minute)
const token = crypto.randomBytes(32).toString("hex");

// the programs it may run, found once at start
const has = (cmd) => spawnSync("/bin/sh", ["-c", `command -v ${cmd}`], { encoding: "utf8" }).stdout.trim();
const pythons = ["pypy3", "python3"].filter(has);
// a real g++ (Apple's g++ is clang, which has no bits/stdc++.h)
const gxx = ["g++-15", "g++-14", "g++-13", "g++-12", "g++"].find((c) => {
  const p = has(c);
  if (!p) return false;
  const r = spawnSync(p, ["-x", "c++", "-fsyntax-only", "-"], { input: "#include <bits/stdc++.h>\nint main() {}\n" });
  return r.status === 0;
});
const env = { PATH: process.env.PATH, HOME: os.homedir(), TMPDIR: os.tmpdir(), LANG: "en_US.UTF-8" }; // nothing else from this shell

const LOOPBACK = new Set(["localhost", "127.0.0.1", "[::1]"]);
const hostOf = (value) => {
  try {
    return new URL(value).hostname;
  } catch {
    return null;
  }
};
const sameToken = (given) =>
  typeof given === "string" && given.length === token.length && crypto.timingSafeEqual(Buffer.from(given), Buffer.from(token));

let current = null; // the run going on: { kill }

function killGroup(child) {
  try {
    process.kill(-child.pid, "SIGKILL"); // (spawned detached: its own process group, so its forks go too)
  } catch {}
}

// runs one program, streaming its output to res; resolves with its exit code, or null if it was stopped
function run(cmd, args, cwd, res, budget) {
  return new Promise((resolve) => {
    const child = spawn(cmd, args, { cwd, env, detached: true, stdio: ["ignore", "pipe", "pipe"] });
    let done = false;
    const finish = (code) => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      killGroup(child); // anything it left running
      resolve(code);
    };
    const timer = setTimeout(() => {
      res.write(`\n[stopped: over ${MAX_SECONDS} seconds]\n`);
      finish(null);
    }, budget.msLeft());
    const out = (chunk) => {
      if (budget.output + chunk.length > MAX_OUTPUT) {
        res.write(chunk.subarray(0, Math.max(0, MAX_OUTPUT - budget.output)));
        res.write("\n[stopped: over 1 MB of output]\n");
        budget.output = MAX_OUTPUT;
        return finish(null);
      }
      budget.output += chunk.length;
      res.write(chunk);
    };
    child.stdout.on("data", out);
    child.stderr.on("data", out);
    child.on("error", (err) => {
      res.write(`[couldn't start ${cmd}: ${err.message}]\n`);
      finish(null);
    });
    child.on("close", (code) => finish(code));
    current = { kill: () => finish(null) };
  });
}

async function handleRun(body, res) {
  const { lang, python, std, code } = body;
  if (typeof code !== "string" || !code.length) return res.end("[no code]\n");
  if (lang === "py" && !pythons.includes(python)) return res.end(`[${python} isn't installed]\n`);
  if (lang === "cpp" && !gxx) return res.end("[no g++ found: brew install gcc]\n");
  if (lang === "cpp" && std !== "c++17" && std !== "c++23") return res.end("[bad C++ standard]\n");
  if (lang !== "py" && lang !== "cpp") return res.end("[bad language]\n");

  current?.kill(); // one at a time
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "shrink-"));
  const started = Date.now();
  const budget = { output: 0, msLeft: () => Math.max(1, MAX_SECONDS * 1000 - (Date.now() - started)) };
  let stopped = false;
  res.on("close", () => {
    stopped = true;
    current?.kill(); // the page pressed Stop or went away
  });
  console.log(`${new Date().toLocaleTimeString()}  run ${lang === "py" ? python : gxx} (${(code.length / 1024).toFixed(1)} KB)`);
  try {
    if (lang === "py") {
      fs.writeFileSync(path.join(dir, "shrink.py"), code, { mode: 0o600 });
      await run(has(python), ["-u", "shrink.py"], dir, res, budget);
    } else {
      fs.writeFileSync(path.join(dir, "shrink.cpp"), code, { mode: 0o600 });
      res.write(`[compiling with ${gxx} -std=${std} -O2]\n`);
      const built = await run(has(gxx), [`-std=${std}`, "-O2", "shrink.cpp", "-o", "shrink"], dir, res, budget);
      if (built === 0 && !stopped) await run(path.join(dir, "shrink"), [], dir, res, budget);
    }
  } finally {
    current = null;
    fs.rmSync(dir, { recursive: true, force: true });
    res.end();
  }
}

const server = http.createServer((req, res) => {
  const origin = req.headers.origin;
  const refuse = (status, why) => {
    console.log(`${new Date().toLocaleTimeString()}  refused ${req.method} ${req.url}: ${why}`);
    res.writeHead(status, { "content-type": "text/plain" }).end(why + "\n");
  };
  // addressed to this computer by name, not by some website's name that points here
  if (!LOOPBACK.has(hostOf(`http://${req.headers.host}`))) return refuse(403, "wrong Host");
  // from a page on this computer
  if (!origin || !LOOPBACK.has(hostOf(origin))) return refuse(403, "not from a localhost page");
  const cors = { "access-control-allow-origin": origin, vary: "Origin" };
  if (req.method === "OPTIONS") {
    // the browser asking first (a JSON request always does)
    return res
      .writeHead(204, { ...cors, "access-control-allow-methods": "POST", "access-control-allow-headers": "content-type, x-runner-token", "access-control-max-age": "600" })
      .end();
  }
  if (!sameToken(req.headers["x-runner-token"])) return refuse(403, "wrong token");
  if (req.method === "POST" && req.url === "/info") {
    return res.writeHead(200, { ...cors, "content-type": "application/json" }).end(JSON.stringify({ pythons, gxx: gxx || null }));
  }
  if (req.method !== "POST" || req.url !== "/run") return refuse(404, "no such thing");
  if (req.headers["content-type"] !== "application/json") return refuse(415, "JSON only");

  let size = 0;
  const chunks = [];
  req.on("data", (c) => {
    size += c.length;
    if (size > MAX_CODE + 4096) {
      refuse(413, "over 1 MB of code");
      req.destroy();
    } else chunks.push(c);
  });
  req.on("end", () => {
    if (res.writableEnded) return;
    let body;
    try {
      body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
    } catch {
      return refuse(400, "bad JSON");
    }
    res.writeHead(200, { ...cors, "content-type": "text/plain; charset=utf-8", "cache-control": "no-store", "x-content-type-options": "nosniff" });
    handleRun(body, res).catch((err) => res.end(`[runner error: ${err.message}]\n`));
  });
});

function listen(port) {
  server.once("error", (err) => {
    if (err.code === "EADDRINUSE" && port < FIRST_PORT + 20) listen(port + 1);
    else throw err;
  });
  server.listen(port, "127.0.0.1", () => {
    fs.writeFileSync(pairingFile, JSON.stringify({ port, token }), { mode: 0o600 });
    fs.chmodSync(pairingFile, 0o600);
    console.log(`local runner on 127.0.0.1:${port} (Ctrl-C stops it)`);
    console.log(`  python: ${pythons.join(", ") || "none found"}    C++: ${gxx || "no g++ found (brew install gcc)"}`);
  });
}
const cleanUp = () => {
  current?.kill();
  try {
    if (JSON.parse(fs.readFileSync(pairingFile, "utf8")).token === token) fs.rmSync(pairingFile);
  } catch {}
  process.exit(0);
};
process.on("SIGINT", cleanUp);
process.on("SIGTERM", cleanUp);
listen(FIRST_PORT);
