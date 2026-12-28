// npm run dev: the site (next dev) plus the local runner for the test generator's "Run it here" tab
// (scripts/local-runner.mjs: localhost only, token protected). Ctrl-C stops both. If the runner can't start, the site
// keeps running without it. Extra arguments go to next dev:  npm run dev -- -p 3005
// npm run dev:site starts only the site.
import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const runner = spawn(process.execPath, [path.join(here, "local-runner.mjs")], { stdio: ["ignore", "pipe", "pipe"] });
const prefixed = (from, to) => {
  let rest = "";
  from.on("data", (chunk) => {
    const lines = (rest + chunk).split("\n");
    rest = lines.pop();
    for (const line of lines) to.write(`[runner] ${line}\n`);
  });
};
prefixed(runner.stdout, process.stdout);
prefixed(runner.stderr, process.stderr);
runner.on("exit", (code, signal) => {
  if (code) console.error(`[runner] stopped (exit ${code}); the site keeps running without it`);
  else if (signal && signal !== "SIGINT" && signal !== "SIGTERM") console.error(`[runner] stopped (${signal})`);
});

const next = spawn("next", ["dev", ...process.argv.slice(2)], { stdio: "inherit" });
next.on("exit", (code) => {
  // waits for the runner to clean up (it deletes its token file), at most 3 seconds
  const done = () => process.exit(code ?? 0);
  if (runner.exitCode !== null || runner.signalCode !== null) return done();
  runner.once("exit", done);
  runner.kill("SIGTERM");
  setTimeout(done, 3000).unref();
});
// Ctrl-C reaches all three; this one just waits for next to finish. A plain kill of this one stops both
process.on("SIGINT", () => {});
process.on("SIGTERM", () => {
  next.kill("SIGTERM");
  runner.kill("SIGTERM");
});
