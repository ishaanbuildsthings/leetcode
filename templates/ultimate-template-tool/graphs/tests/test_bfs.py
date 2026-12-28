"""Tests graphs/bfs{Directed,Undirected}.* and zeroOneBfs{Directed,Undirected}.*: random graphs (0- and 1-indexed,
isolated nodes, repeated edges, self-loops; 0-1 weights for zeroOneBfs) are checked against relaxing every edge n times;
prev must give a path whose length is the distance, and following it back must reach the source. Bad weights, sources
and edges must raise. The C++ files, built with sanitizers, must print what Python does.

    python3 test_bfs.py
"""
import os
import random
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
from find_compiler import cxx, sanitize_flags  # g++-15 (Apple's g++ has no bits/stdc++.h), sanitizers if it can

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)


def brute(arcs, n, first, source):
    dist = [None] * (first + n)
    dist[source] = 0
    for _ in range(n):
        for a, b, w in arcs:
            if dist[a] is not None and (dist[b] is None or dist[a] + w < dist[b]):
                dist[b] = dist[a] + w
    return dist


def raises(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return True
    return False


def main():
    for zeroOne in (False, True):
        for kind in ("Directed", "Undirected"):
            name = ("zeroOneBfs" if zeroOne else "bfs") + kind
            ns = {}
            exec(open(os.path.join(SRC, f"{name}.py")).read(), ns)
            fn = ns[name]
            weighted = lambda e: e if zeroOne else (e[0], e[1], 1)
            assert raises(fn, [], 3, True, 0) and raises(fn, [], 3, False, 3), "bad source"
            assert raises(fn, [(1, 4) + ((0,) if zeroOne else ())], 3, True, 1), "edge outside the nodes"
            if zeroOne:
                assert raises(fn, [(1, 2, 2)], 3, True, 1) and raises(fn, [(1, 2, -1)], 3, True, 1), "weight not 0 or 1"
            rnd = random.Random(7)
            cases, outs = [], []
            for _ in range(500):
                first = rnd.choice([0, 1])
                n = rnd.randint(1, 10)
                node = lambda: rnd.randint(first, first + n - 1)
                edges = [(node(), node()) + ((rnd.randint(0, 1),) if zeroOne else ()) for _ in range(rnd.randint(0, 3 * n))]
                source = node()
                dist, prev = fn(edges, n, first == 1, source)
                arcs = [weighted(e) for e in edges]
                if kind == "Undirected":
                    arcs += [(b, a, w) for a, b, w in arcs]
                assert dist == brute(arcs, n, first, source), (name, edges, n, first, source, dist)
                for t in range(first, first + n):
                    if dist[t] is None or t == source:
                        assert prev[t] is None, (name, edges, t)
                        continue
                    path = [t]  # walk prev back to the source
                    while path[-1] != source:
                        path.append(prev[path[-1]])
                        assert path[-1] is not None and len(path) <= n + 1, "prev loops or breaks"
                    path.reverse()
                    total = sum(min(w for a, b, w in arcs if a == x and b == y) for x, y in zip(path, path[1:]))
                    assert total == dist[t], (name, edges, source, t, path)
                if first == 1:
                    assert dist[0] is None and prev[0] is None
                cases.append((edges, n, first, source))
                outs.append(" ".join(str(-1 if d is None else d) for d in dist) + "|" + " ".join(str(-1 if p is None else p) for p in prev))
            edgeType = "vector<array<int, 3>>" if zeroOne else "vector<pair<int, int>>"
            readEdge = "cin >> e[0] >> e[1] >> e[2]" if zeroOne else "cin >> e.first >> e.second"
            weightCheck = ("threw = false;\n    try { " + name + "({{1, 2, 2}}, 3, true, 1); } catch (const invalid_argument&) { threw = true; }\n"
                           '    if (!threw) cout << "no throw for weight 2\\n";') if zeroOne else ""
            src = open(os.path.join(SRC, f"{name}.cpp")).read() + f'''
int main() {{
    int t; cin >> t;
    while (t--) {{
        int m, n, oneIndexed, source; cin >> m >> n >> oneIndexed >> source;
        {edgeType} edges(m);
        for (auto& e : edges) {readEdge};
        auto [dist, prev] = {name}(edges, n, oneIndexed, source);
        for (size_t i = 0; i < dist.size(); i++) cout << (i ? " " : "") << dist[i];
        cout << "|";
        for (size_t i = 0; i < prev.size(); i++) cout << (i ? " " : "") << prev[i];
        cout << "\\n";
    }}
    bool threw = false;  // bad input must throw
    try {{ {name}({{}}, 3, true, 0); }} catch (const out_of_range&) {{ threw = true; }}
    if (!threw) cout << "no throw for a bad source\\n";
    {weightCheck}
}}
'''
            exe = f"/tmp/{name}"
            open(exe + ".cpp", "w").write(src)
            r = subprocess.run([cxx(), "-std=c++17", "-Wall", *sanitize_flags(), "-o", exe, exe + ".cpp"], capture_output=True, text=True)
            if r.returncode or "warning" in r.stderr:
                sys.exit(f"FAIL cpp {name} compile\n" + r.stderr[:1500])
            inp = f"{len(cases)}\n" + "".join(f"{len(e)} {n} {f} {s}\n" + "".join(" ".join(map(str, x)) + "\n" for x in e) for e, n, f, s in cases)
            got = subprocess.run([exe], input=inp, capture_output=True, text=True, timeout=60).stdout.split("\n")[:-1]
            if got != outs:
                k = next(k for k in range(max(len(outs), len(got))) if k >= len(got) or k >= len(outs) or got[k] != outs[k])
                sys.exit(f"FAIL cpp {name} line {k}: {got[k] if k < len(got) else 'nothing'} vs python {outs[k] if k < len(outs) else 'nothing'}")
            print(f"{name}: 500 graphs agree with brute force; paths check out; bad input raises; C++ prints what Python does")


if __name__ == "__main__":
    main()
