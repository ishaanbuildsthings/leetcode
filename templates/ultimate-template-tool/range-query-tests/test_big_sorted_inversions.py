"""isSorted and rangeInversions on arrays long enough to use every level / many blocks (test_templates.py stays at 30
elements), against a plain array, in Python and C++ (template.cpp and fast.cpp):

    python3 test_big_sorted_inversions.py
"""
import bisect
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
from find_compiler import cxx, sanitize_flags  # noqa: E402

POINT = "pointAdd-pointAssign-pointChmax-pointChmin-pointGet"
INV = ["pointGet-rangeInversions", "pointAssign-pointGet-rangeInversions"]
SORTED = ["isSorted-pointGet"] + [f"isSorted-{POINT}{t}" for t in ("", "-rangeAdd", "-rangeAssign", "-rangeAdd-rangeAssign")]


def inversions(a):
    seen, total = [], 0
    for v in a:
        total += len(seen) - bisect.bisect_right(seen, v)
        bisect.insort(seen, v)
    return total


def trial(folder, rng, n, count):  # (array, [(op, args)], answers)
    inv = folder in INV
    # nearly sorted arrays for isSorted, so that the next drop is often far away
    a = [rng.randint(-40, 400) if inv else i // 3 for i in range(n)]
    if folder == "isSorted-pointGet":  # (no updates to make drops)
        for _ in range(n // 50 + 1):
            a[rng.randrange(n)] += rng.choice((1, -1, 2))
    start, ops, want = list(a), [], []
    updates = [op for op in ("pointAdd", "pointAssign", "pointChmax", "pointChmin", "rangeAdd", "rangeAssign") if op in folder]
    for _ in range(count):
        if updates and rng.random() < 0.5:
            op, l = rng.choice(updates), rng.randrange(n)
            r = rng.randrange(l, n)
            near = a[l] + rng.choice((0, 0, 1, -1, 3))
            if op == "rangeAdd":
                d = rng.choice((1, -1, 2, -2))
                a[l:r + 1] = [x + d for x in a[l:r + 1]]
                ops.append((op, (l, r, d)))
            elif op == "rangeAssign":
                r = min(r, l + rng.choice((1, 5, n)))
                a[l:r + 1] = [near] * (r - l + 1)
                ops.append((op, (l, r, near)))
            else:
                v = rng.randint(-40, 400) if inv else rng.choice((0, 1, -1)) if op == "pointAdd" else near
                a[l] = {"pointAdd": a[l] + v, "pointAssign": v, "pointChmax": max(a[l], v), "pointChmin": min(a[l], v)}[op]
                ops.append((op, (l, v)))
        else:
            l = rng.randrange(n)
            r = rng.randrange(l, n)
            ops.append(("rangeInversions" if inv else "isSorted", (l, r)))
            if not inv and rng.random() < 0.7:  # ending right around the next drop: the closest calls
                r = next((i for i in range(l, n - 1) if a[i] > a[i + 1]), n - 1)
                r = min(n - 1, r + rng.randint(0, 1))
                ops[-1] = ("isSorted", (l, r))
            want.append(inversions(a[l:r + 1]) if inv else int(all(a[i] <= a[i + 1] for i in range(l, r))))
    return start, ops, want


def cases(folder):
    rng = random.Random(folder)
    sizes = [1, 2, 63, 64, 65, 400, 1500] if folder in INV else [1, 2, 64, 65, 66, 4096, 4097, 9000]
    return [trial(folder, rng, n, 250) for n in sizes for _ in range(2)]


def run_py(folder, tests):
    spec = importlib.util.spec_from_file_location("t", os.path.join(ROOT, "range-queries", folder, "template.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cls = [c for c in vars(m).values() if isinstance(c, type) and c.__module__ == "t"][-1]
    out = []
    for a, ops, _ in tests:
        s = cls(list(a), list(range(-40, 401))) if folder == INV[1] else cls(list(a))
        for op, args in ops:
            res = getattr(s, op)(*args)
            if op in ("isSorted", "rangeInversions"):
                out.append(int(res))
    return out


def run_cpp(folder, tests, file):
    path = os.path.join(ROOT, "range-queries", folder, file)
    name = re.findall(r"^template <typename T>\nstruct (\w+) \{", open(path).read(), re.M)[-1]
    names = ["isSorted", "rangeInversions", "pointAdd", "pointAssign", "pointChmax", "pointChmin", "rangeAdd", "rangeAssign"]
    calls = "".join(
        f"if (op == {k}) " + (f"cout << (long long)s.{op}(x, y) << '\\n';" if k < 2 else
                              f"{{ int z; cin >> z; s.{op}(x, y, z); }}" if op.startswith("range") else f"s.{op}(x, y);") + "\n"
        for k, op in enumerate(names) if op in folder)
    extra = "vector<int> all; for (int v = -40; v <= 400; v++) all.push_back(v);" if folder == INV[1] else ""
    src = f'''#include "{path}"
int main() {{ int t; cin >> t; while (t--) {{ int n, m; cin >> n >> m; vector<int> a(n); for (int& x : a) cin >> x;
{extra} {name}<int> s(a{", all" if extra else ""});
while (m--) {{ int op, x, y; cin >> op >> x >> y; {calls} }} }} }}'''
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, "t.cpp"), "w").write(src)
        exe = os.path.join(tmp, "t")
        subprocess.run([cxx(), "-std=c++17", "-O2", "-Wall", *sanitize_flags(), "-o", exe, os.path.join(tmp, "t.cpp")], check=True)
        text = [str(len(tests))]
        for a, ops, _ in tests:
            text += [f"{len(a)} {len(ops)}", " ".join(map(str, a))] + [f"{names.index(op)} {' '.join(map(str, args))}" for op, args in ops]
        return list(map(int, subprocess.run([exe], input="\n".join(text), capture_output=True, text=True, check=True).stdout.split()))


bad = 0
for folder in INV + SORTED:
    tests = cases(folder)
    want = [w for t in tests for w in t[2]]
    runs = {"py": run_py(folder, tests), "cpp": run_cpp(folder, tests, "template.cpp")}
    if os.path.exists(os.path.join(ROOT, "range-queries", folder, "fast.cpp")):
        runs["fast"] = run_cpp(folder, tests, "fast.cpp")
    for lang, got in runs.items():
        ok = got == want
        bad += not ok
        print("PASS " if ok else "FAIL ", folder, f"[{lang}]", f"{len(want)} answers" + ("" if "inv" in folder.lower() else f", {sum(want)} sorted"))
sys.exit(1 if bad else 0)
