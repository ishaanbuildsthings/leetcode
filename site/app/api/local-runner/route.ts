// Gives this site's own pages the local runner's port and token (scripts/local-runner.mjs writes them when it starts),
// so the test generator's "Run it here" panel can use it whatever port the site is on.
// Dev mode only (404 on the deployed site), localhost only, and only to this site's own pages.
import { readFile } from "node:fs/promises";
import path from "node:path";

export const dynamic = "force-dynamic";

const LOOPBACK = new Set(["localhost", "127.0.0.1", "[::1]"]);

export async function GET(req: Request) {
  const nothing = new Response(null, { status: 404 });
  if (process.env.NODE_ENV !== "development") return nothing;
  // addressed to this computer by name (refuses a website's own name pointed at 127.0.0.1: DNS rebinding)
  let host = "";
  try {
    host = new URL(`http://${req.headers.get("host")}`).hostname;
  } catch {}
  if (!LOOPBACK.has(host)) return nothing;
  // asked by this site's own page (browsers set this header; other websites can't read the reply anyway)
  const site = req.headers.get("sec-fetch-site");
  if (site && site !== "same-origin") return nothing;
  try {
    const { port, token } = JSON.parse(await readFile(path.join(process.cwd(), ".local-runner.json"), "utf8"));
    return Response.json({ port, token }, { headers: { "cache-control": "no-store" } });
  } catch {
    return Response.json({ port: null }, { headers: { "cache-control": "no-store" } }); // not started
  }
}
