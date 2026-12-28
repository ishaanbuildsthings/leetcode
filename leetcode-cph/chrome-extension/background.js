// Sends a problem to the "LeetCode to CPH" Cursor extension (port 27122), which makes the file in
// problems/Leetcode with the starting code. If that isn't running, sends it to CPH itself (port 27121,
// the Competitive Companion port), which makes the file in the folder's root without the code.
async function post(port, problem) {
  const r = await fetch(`http://localhost:${port}/`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(problem) });
  if (!r.ok) throw new Error(await r.text());
}
chrome.runtime.onMessage.addListener((problem, _sender, reply) => {
  post(27122, problem)
    .then(() => reply({ ok: true, via: "helper" }))
    .catch(() =>
      post(27121, problem)
        .then(() => reply({ ok: true, via: "cph" }))
        .catch((e) => reply({ ok: false, error: String(e) })),
    );
  return true; // reply comes later
});
