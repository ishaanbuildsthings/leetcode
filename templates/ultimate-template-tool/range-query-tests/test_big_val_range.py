"""leftmostInValRange / rightmostInValRange / kthInValRange on arrays long enough to use every level / many blocks
(test_templates.py stays at 30 elements), against a plain array, in Python (every class that has them) and C++:

    python3 test_big_val_range.py [--fast]      # --fast: the fast.cpp versions, C++ only
"""
import importlib.util
import os
import random
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(HERE, "generators"))
from find_compiler import cxx, sanitize_flags  # noqa: E402
from val_range_search import BIT_OF_TREES, MERGE_SORT, SQRT  # noqa: E402

FAST = "--fast" in sys.argv
OFFLINE = "merge-sort-tree-updates-offline"
FOLDERS = [MERGE_SORT[0], BIT_OF_TREES[0], OFFLINE, "merge-sort-tree-updates-sortedlist", "merge-sort-tree-updates-treap-sums", SQRT[0]]
QUERIES = ["leftmostInValRange", "rightmostInValRange", "kthInValRange"]
UPDATES = ["pointAssign", "pointAdd", "rangeAdd", "rangeAssign", "rangeChmin", "rangeChmax"]
LOW, HIGH = -3000, 3000  # every value stays inside


def trial(folder, ops, rng, n, count):
    a = [rng.randint(-1000, 1000) for _ in range(n)]
    start, calls, want = list(a), [], []
    updates = [op for op in UPDATES if op in ops]
    for _ in range(count):
        l, r = sorted((rng.randrange(n), rng.randrange(n)))
        if updates and rng.random() < 0.5:
            op = rng.choice(updates)
            if op == "pointAssign":
                v = rng.randint(-1000, 1000)
                a[l] = v
                calls.append((op, (l, v)))
            elif op == "pointAdd":
                v = rng.randint(-9, 9)
                a[l] += v
                calls.append((op, (l, v)))
            else:
                v = rng.randint(-5, 5) if op == "rangeAdd" else rng.choice((-1, 1)) * rng.randint(700, 1000)
                if op == "rangeAssign":
                    r = min(r, l + n // 10)
                if op in ("rangeChmin", "rangeChmax"):
                    v = abs(v) if op == "rangeChmin" else -abs(v)
                f = {"rangeAdd": lambda x: x + v, "rangeAssign": lambda x: v, "rangeChmin": lambda x: min(x, v), "rangeChmax": lambda x: max(x, v)}[op]
                a[l:r + 1] = map(f, a[l:r + 1])
                calls.append((op, (l, r, v)))
        else:
            lo = rng.choice(a) + rng.randint(-1, 1)
            hi = lo + rng.choice((0, 0, 1, 3, 20, 300))  # (narrow, so the hit is often far into l..r, or nowhere)
            hits = [i for i in range(l, r + 1) if lo <= a[i] <= hi]
            op = rng.choice(QUERIES)
            if op == "kthInValRange":
                k = rng.choice((1, len(hits), len(hits) + 1, rng.randint(0, len(hits) + 1)))
                calls.append((op, (l, r, k, lo, hi)))
                want.append(hits[k - 1] if 1 <= k <= len(hits) else -1)
            else:
                calls.append((op, (l, r, lo, hi)))
                want.append((hits[0] if op.startswith("left") else hits[-1]) if hits else -1)
    return start, calls, want


def extra(folder, calls):
    if folder in BIT_OF_TREES:
        return [LOW, HIGH]
    return [[args for op, args in calls if op == "pointAssign"]] if folder == OFFLINE else []


def run_py(folder, cls, tests):
    out = []
    for a, calls, _ in tests:
        s = cls(list(a), *extra(folder, calls))
        out += [res for op, args in calls for res in [getattr(s, op)(*args)] if op in QUERIES]
    return out


def run_cpp(folder, ops, tests):
    path = os.path.join(ROOT, "range-queries", folder, "fast.cpp" if FAST else "template.cpp")
    name = re.findall(r"^template <typename T>\nstruct (\w+) \{", open(path).read(), re.M)[0]
    names = [op for op in QUERIES + UPDATES if op in ops]
    body = ""
    for k, op in enumerate(names):
        args = ["l", "r", "k", "x", "y"] if op == "kthInValRange" else ["l", "r", "x", "y"] if op in QUERIES else ["l", "x"] if op.startswith("point") else ["l", "r", "x"]
        call = f"s.{op}({', '.join(args)})"
        body += f"if (op == {k}) {{ int {', '.join(args)}; cin{''.join(' >> ' + x for x in args)}; " + (f"cout << {call} << '\\n';" if op in QUERIES else f"{call};") + " }\n"
    more = f", {LOW}, {HIGH}" if folder in BIT_OF_TREES else ", listed" if folder == OFFLINE else ""
    src = f'''#include "{path}"
int main() {{ int t; cin >> t; while (t--) {{ int n, m, u; cin >> n >> m >> u; vector<int> a(n); for (int& x : a) cin >> x;
vector<pair<int, int>> listed(u); for (auto& [i, v] : listed) cin >> i >> v;
{name}<int> s(a{more});
while (m--) {{ int op; cin >> op; {body} }} }} }}'''
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, "t.cpp"), "w").write(src)
        exe = os.path.join(tmp, "t")
        subprocess.run([cxx(), "-std=c++17", "-O2", "-Wall", *([] if FAST else sanitize_flags()), "-o", exe, os.path.join(tmp, "t.cpp")], check=True)
        text = [str(len(tests))]
        for a, calls, _ in tests:
            listed = [args for op, args in calls if op == "pointAssign"]
            text += [f"{len(a)} {len(calls)} {len(listed)}", " ".join(map(str, a)), " ".join(f"{i} {v}" for i, v in listed)]
            text += [f"{names.index(op)} {' '.join(map(str, args))}" for op, args in calls]
        return list(map(int, subprocess.run([exe], input="\n".join(text), capture_output=True, text=True, check=True).stdout.split()))


bad = 0
for folder in FOLDERS:
    path = os.path.join(ROOT, "range-queries", folder, "template.py")
    ops = re.search(r"@operations: (.*)", open(path).read())[1].split()
    rng = random.Random(folder)
    tests = [trial(folder, ops, rng, n, 200) for n in (1, 2, 3, 64, 65, 100, 1000, 3000) for _ in range(2)]
    want = [w for t in tests for w in t[2]]
    runs = {"fast.cpp" if FAST else "cpp": run_cpp(folder, ops, tests)}
    if not FAST:
        spec = importlib.util.spec_from_file_location("t", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        for cls in vars(m).values():
            if isinstance(cls, type) and cls.__module__ == "t" and hasattr(cls, "kthInValRange"):
                runs[f"py {cls.__name__}"] = run_py(folder, cls, tests)
    for lang, got in runs.items():
        bad += got != want
        print("PASS " if got == want else "FAIL ", folder[:60], f"[{lang}]", f"{len(want)} answers, {sum(w >= 0 for w in want)} found")
sys.exit(1 if bad else 0)
