# LeetCode with CPH

Run LeetCode problems in Cursor with CPH (Competitive Programming Helper), the same way as Codeforces problems
from Competitive Companion. You write only `class Solution`, like on LeetCode: no input reading, no `main`.

## Using it

1. On a LeetCode problem page (live contests too), click **Send to CPH** at the bottom right.
2. Cursor opens `problems/Leetcode/<number>. <title>.py` (or `.cpp`, following LeetCode's editor language) with
   LeetCode's starting code, the cursor inside the method, and the examples in CPH's panel.
3. Write the solution and press CPH's run button.

## How the run works

CPH can only run programs that read input and print output. So CPH's commands point at two wrappers, which spot a
LeetCode file (a line starting with `class Solution`) and run it through a hidden harness:

- **Python** — [cph-python](cph-python) runs [driver.py](driver.py) with your file. The driver loads your class,
  reads one example (one argument per line, as LeetCode writes them), builds `TreeNode` / `ListNode` arguments from
  lists (going by the type hints), calls the method, and prints the answer the way LeetCode shows it (`[0,1]`,
  `true`, `"abc"`, `2.00000`), so CPH compares it with the expected output.
- **C++** — [cph-cpp](cph-cpp) compiles your file with [lc.hpp](lc.hpp) in front (every header,
  `using namespace std`, `TreeNode`, `ListNode`, reading and printing values) and adds a `main` that reads the
  example, calls the method and prints the answer. Compile errors still point at your file's own lines.
- A method that returns nothing (it changes its input in place) prints its first argument.
- Any other file (Codeforces, AtCoder, ...) runs exactly as before.

## The pieces

| piece | what it does |
|---|---|
| [chrome-extension/](chrome-extension/) | The button. Reads the examples, title, starting code and language from the page you have open, and sends them to Cursor. |
| [cursor-extension/](cursor-extension/) | Receives them (port 27122): makes the file in `problems/Leetcode`, saves the examples in CPH's own format, opens the file. If it isn't running, the button sends to CPH directly (port 27121): the file then goes in the root, and the code is copied to the clipboard. |
| `cph-python`, `cph-cpp`, `driver.py`, `lc.hpp` | The run harness above. |
| `problems/Leetcode/.clangd` | Gives Cursor's C++ checker `lc.hpp`, so `vector`, `TreeNode` etc. aren't flagged in LeetCode files. (Python's equivalent is `problems/Leetcode/__builtins__.pyi`.) |

## Setup

- **Chrome:** `chrome://extensions` → Developer mode → Load unpacked → `chrome-extension/`. After changing it,
  click its reload icon and reload LeetCode tabs.
- **Cursor:** `~/.cursor/extensions/local.leetcode-to-cph-1.0.0` links to `cursor-extension/`. After changing it,
  run "Developer: Reload Window".
- **CPH settings** (Cursor's user settings):
  `"cph.language.python.Command": "<this folder>/cph-python"`, `"cph.language.cpp.Command": "<this folder>/cph-cpp"`.
  The wrappers use `/opt/homebrew/bin/pypy3` and `/opt/homebrew/bin/g++-15`.

## Limits

- CPH compares answers exactly, so a problem that accepts any order can mark a right answer wrong.
- Design problems (a class plus a list of operations, like LRU Cache) aren't handled.
- If LeetCode changes its page layout, the button's page reading may need a fix.
- The samples are saved in CPH's own file format; a CPH update that changes it would need a fix in
  `cursor-extension/extension.js`.
