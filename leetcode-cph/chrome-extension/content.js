// Adds a "Send to CPH" button to LeetCode problem pages. Clicking it reads the examples from the page
// you have open (so it works in live contests too) and sends them to CPH, one test per example:
// the input is one argument value per line, the expected output is LeetCode's "Output:" line.

// "nums = [2,7,11,15], target = 9" -> ["[2,7,11,15]", "9"]: split at commas outside brackets and quotes
function argumentValues(text) {
  const parts = [];
  let depth = 0, quoted = false, cur = "";
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      cur += c;
      if (c === "\\") cur += text[++i] ?? "";
      else if (c === '"') quoted = false;
      continue;
    }
    if (c === '"') quoted = true;
    if ("[{(".includes(c)) depth++;
    if ("]})".includes(c)) depth--;
    if (c === "," && depth === 0) {
      parts.push(cur);
      cur = "";
    } else cur += c;
  }
  parts.push(cur);
  return parts.map((p) => p.trim()).filter(Boolean).map((p) => p.replace(/^[A-Za-z_]\w*\s*=\s*/, ""));
}

function readProblem() {
  const box =
    document.querySelector('[data-track-load="description_content"]') ||
    document.querySelector(".question-content") ||
    document.querySelector('[class*="question-content"]') ||
    document.body;
  const text = box.innerText.replace(/\u00a0/g, " ");
  const tests = [];
  const re = /Input\s*:?\s*([\s\S]*?)\n\s*Output\s*:?\s*([^\n]*)/g;
  for (let m; (m = re.exec(text)); ) {
    const input = m[1].replace(/\s*\n\s*/g, ", ").trim();
    tests.push({ input: argumentValues(input).join("\n") + "\n", output: m[2].trim() + "\n" });
  }
  const slug = location.pathname.match(/problems\/([^/]+)/)?.[1] ?? "leetcode";
  // the problem's heading ("3964. Minimum Lights ..."); not any link to the problem, since the streak counter links there too
  const heading = document.querySelector(".text-title-large")?.innerText?.trim();
  const name = heading || document.title.replace(/\s*-\s*LeetCode.*$/, "").trim() || slug;
  return {
    name,
    group: "LeetCode",
    url: location.href,
    interactive: false,
    memoryLimit: 256,
    timeLimit: 2000,
    tests,
    testType: "single",
    input: { type: "stdin" },
    output: { type: "stdout" },
    languages: { java: { mainClass: "Main", taskClass: "Solution" } },
    batch: { id: crypto.randomUUID(), size: 1 },
  };
}

// the starting code in LeetCode's editor, read from its visible lines (in screen order)
function editorCode() {
  const lines = [...document.querySelectorAll(".monaco-editor .view-lines .view-line")];
  lines.sort((a, b) => parseFloat(a.style.top) - parseFloat(b.style.top));
  return lines.map((l) => l.innerText.replace(/\u00a0/g, " ")).join("\n").trimEnd();
}

// the language picked in LeetCode's editor ("C++", "Python3", ...), as the Cursor extension names it
function editorLanguage() {
  const names = { "C++": "cpp", Python3: "python", Python: "python", Java: "java", C: "c" };
  // only the code panel's picker: examples have their own "Original | C++" toggle
  for (const b of document.querySelectorAll("button"))
    if (names[b.innerText.trim()] && b.closest(".flexlayout__tab")?.querySelector(".monaco-editor")) return names[b.innerText.trim()];
  // code panel closed: LeetCode remembers the last language picked
  try {
    const saved = JSON.parse(localStorage.getItem("global_lang") || '""');
    return { cpp: "cpp", python3: "python", python: "python", java: "java", c: "c" }[saved] || "python";
  } catch {
    return "python";
  }
}

// LeetCode's starting code in every language we use, from its own problem data, so Cursor can ask which one
async function snippets() {
  const slug = location.pathname.match(/problems\/([^/]+)/)?.[1];
  if (!slug) return {};
  try {
    const r = await fetch("/graphql/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: "query($s:String!){question(titleSlug:$s){codeSnippets{langSlug code}}}", variables: { s: slug } }),
    });
    const list = (await r.json())?.data?.question?.codeSnippets || [];
    const out = {};
    for (const [ours, theirs] of [["python", "python3"], ["cpp", "cpp"], ["java", "java"], ["c", "c"]]) {
      const hit = list.find((x) => x.langSlug === theirs);
      if (hit) out[ours] = hit.code;
    }
    return out;
  } catch {
    return {};
  }
}

function addButton() {
  document.getElementById("lc-to-cph")?.remove(); // a button left by an older copy of this extension
  const b = document.createElement("button");
  b.id = "lc-to-cph";
  b.textContent = "Send to CPH";
  Object.assign(b.style, {
    position: "fixed", right: "16px", bottom: "16px", zIndex: 99999, padding: "8px 12px", borderRadius: "8px",
    border: "1px solid #888", background: "#2b2b2b", color: "#fff", font: "13px sans-serif", cursor: "pointer", opacity: "0.85",
  });
  // a short message in the button itself, same size; green text for done, red for a problem
  const say = (text, ok = true) => {
    b.textContent = text;
    b.style.color = ok ? "#7ee787" : "#ff7b72";
    setTimeout(() => {
      b.textContent = "Send to CPH";
      b.style.color = "#fff";
    }, 4000);
  };
  b.onclick = () => send().catch((e) => {
    // after the extension is reloaded, a tab opened before it can't reach it any more
    say(/context invalidated/i.test(String(e)) ? "Reload this page" : "Error: " + String(e.message || e).slice(0, 40), false);
  });
  const send = async () => {
    b.textContent = "Sending\u2026"; // so a click always shows something
    const problem = readProblem();
    if (!problem.tests.length) return say("No examples found", false);
    problem.language = editorLanguage();
    problem.snippets = await snippets();
    // the editor's code if it shows any (in the editor's language), else LeetCode's stub in that language
    problem.code = editorCode() || problem.snippets[problem.language] || "";
    // copied now, while the click still counts (the clipboard refuses later); used only if the Cursor extension is off
    if (problem.code) navigator.clipboard.writeText(problem.code + "\n").catch(() => {});
    chrome.runtime.sendMessage(problem, (r) => {
      if (!r?.ok) return say("Cursor isn\u2019t open", false);
      if (r.via === "helper") return say("\u2713 Sent \u00b7 pick the file type in Cursor");
      // the Cursor extension isn't running, so CPH made an empty file: copy the code for pasting
      say(problem.code ? "\u2713 Sent \u00b7 code copied, paste it" : "\u2713 Sent");
    });
  };
  document.body.appendChild(b);
}

addButton();
