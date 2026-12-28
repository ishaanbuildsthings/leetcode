// Listens on localhost:27122 for problems from the "LeetCode to CPH" Chrome extension. For each one it:
//  1. makes "<folder>/<title>.<ext>" with LeetCode's starting code (only if the file is new or still empty),
//  2. saves the examples in CPH's own file (.cph/.<file>_<md5 of path>.prob), so CPH's panel shows them,
//  3. opens the file and CPH's panel.
const vscode = require("vscode");
const http = require("http");
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const PORT = 27122;
const EXT = { cpp: "cpp", python: "py", java: "java", c: "c" };

// asks which file type to make (like CPH does), LeetCode's editor language first; Escape cancels
async function pickLanguage(problem) {
  const names = { python: "Python", cpp: "C++", java: "Java", c: "C" };
  const order = [problem.language, "python", "cpp"].filter((l, i, all) => names[l] && all.indexOf(l) === i);
  const choice = await vscode.window.showQuickPick(order.map((l) => ({ label: names[l], language: l })), {
    placeHolder: `File type for ${problem.name}`,
  });
  if (!choice) return false;
  if (choice.language !== problem.language) problem.code = problem.snippets?.[choice.language] || "";
  problem.language = choice.language;
  return true;
}

function receive(problem) {
  const root = vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
  if (!root) throw new Error("open a folder in Cursor first");
  const folder = path.join(root, vscode.workspace.getConfiguration("leetcodeToCph").get("folder") || "");
  fs.mkdirSync(folder, { recursive: true });
  const name = problem.name.replace(/[\/\\:*?"<>|]/g, "").trim() || "leetcode";
  const file = path.join(folder, `${name}.${EXT[problem.language] || "py"}`);
  // a new file, or one still empty from an earlier send, gets the starting code; your own code is never overwritten
  const empty = !fs.existsSync(file) || !fs.readFileSync(file, "utf8").trim();
  let cursor = null;
  if (empty) {
    const lines = (problem.code || "").replace(/\s+$/, "").split("\n");
    while (lines.length && !lines[0].trim()) lines.shift();
    // the line inside the method, where you start typing: LeetCode's empty body line, or a new one after the
    // signature (Python's stub ends there); indented one step past the signature
    const sig = lines.findIndex((l) => /\(.*\)/.test(l));
    if (sig >= 0) {
      const indent = lines[sig].match(/^\s*/)[0] + "    ";
      let at = sig + 1;
      if (at < lines.length && !lines[at].trim()) lines[at] = indent;
      else lines.splice(at, 0, indent);
      cursor = { line: at, character: indent.length };
    }
    fs.writeFileSync(file, lines.length ? lines.join("\n") + "\n" : "");
  }

  // CPH's saved examples for this file (the same format CPH writes for Competitive Companion)
  const { code, language, snippets, ...prob } = problem;
  prob.srcPath = file;
  prob.tests = prob.tests.map((t, i) => ({ ...t, id: Date.now() * 100 + i }));
  // where CPH reads it: its "save location" setting if set, else a .cph folder next to the file
  const dir = vscode.workspace.getConfiguration("cph.general").get("saveLocation") || path.join(folder, ".cph");
  fs.mkdirSync(dir, { recursive: true });
  const md5 = crypto.createHash("md5").update(file).digest("hex");
  fs.writeFileSync(path.join(dir, `.${path.basename(file)}_${md5}.prob`), JSON.stringify(prob));
  return { file, cursor };
}

// where to start typing: the blank line right after the method's signature, indented one step past it.
// Worked out from the file each time it opens, so it also works on a file made by an earlier send.
function startSpot(doc) {
  for (let i = 0; i < doc.lineCount; i++) {
    const line = doc.lineAt(i).text;
    if (!/^\s+.*\(.*\).*[:{]\s*$/.test(line)) continue; // an indented signature: "def f(...):" or "int f(...) {"
    const indent = line.match(/^\s*/)[0] + "    ";
    if (i + 1 < doc.lineCount && !doc.lineAt(i + 1).text.trim()) return { line: i + 1, indent };
    return null; // the method already has code
  }
  return null;
}

async function show({ file }) {
  const doc = await vscode.workspace.openTextDocument(file);
  await vscode.commands.executeCommand("cph.judgeView.focus").then(undefined, () => {});
  const editor = await vscode.window.showTextDocument(doc); // after CPH's panel, so the editor keeps focus
  const spot = startSpot(doc);
  if (!spot) return;
  const line = doc.lineAt(spot.line);
  if (line.text !== spot.indent) await editor.edit((e) => e.replace(line.range, spot.indent));
  const at = new vscode.Position(spot.line, spot.indent.length);
  editor.selection = new vscode.Selection(at, at);
  editor.revealRange(new vscode.Range(at, at));
}

// A grey line above "class Solution" in LeetCode files (drawn by the editor, not part of the file), saying that
// CPH's run goes through the hidden LeetCode harness. Clicking it opens the README that explains it.
const lens = {
  provideCodeLenses(doc) {
    const text = doc.getText();
    const at = text.search(/^class\s+Solution\b/m);
    if (at < 0 || /\bint\s+main\s*\(/.test(text)) return [];
    const method = text.slice(at).match(/^\s+(?:def\s+(\w+)\s*\(|[\w:<>,\s\*&]+?\s+(\w+)\s*\([^)]*\)\s*\{)/m);
    const name = method ? method[1] || method[2] : "your method";
    const range = new vscode.Range(doc.positionAt(at), doc.positionAt(at));
    // three notes on one line (the editor puts " | " between them); each opens the README
    const open = { command: "markdown.showPreview", arguments: [vscode.Uri.file(path.join(__dirname, "..", "README.md"))] };
    return [
      "LeetCode harness added: 1) Run All \u25b7 button automatically works",
      "2) default LeetCode imports and the sortedcontainers library work",
      "3) prints go to standard error, the returned result goes to Received Output",
    ].map((title) => new vscode.CodeLens(range, { title, ...open }));
  },
};

function activate(context) {
  context.subscriptions.push(vscode.languages.registerCodeLensProvider([{ language: "python" }, { language: "cpp" }], lens));
  const server = http.createServer((req, res) => {
    let body = "";
    req.on("data", (c) => (body += c));
    req.on("end", async () => {
      let problem;
      try {
        problem = JSON.parse(body);
      } catch (e) {
        return res.writeHead(400).end(JSON.stringify({ ok: false, error: String(e.message || e) }));
      }
      res.writeHead(200).end(JSON.stringify({ ok: true })); // the button is done; the rest happens in Cursor
      try {
        if (await pickLanguage(problem)) await show(receive(problem));
      } catch (e) {
        vscode.window.showErrorMessage("LeetCode to CPH: " + (e.message || e));
      }
    });
  });
  server.on("error", () => {}); // another Cursor window already has the port; that one receives
  server.listen(PORT, "127.0.0.1");
  context.subscriptions.push({ dispose: () => server.close() });
}

module.exports = { activate, deactivate() {} };
