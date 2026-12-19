"""Test range-inversions/RangeInversions.cpp against a brute force:

    python3 test_range_inversions.py

Every range of many random arrays is checked (sizes around the block edges, few and many distinct values, negatives,
sorted and reversed), with sanitizers on where the compiler has them.
"""
import os
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from find_compiler import cxx, sanitize_flags  # noqa: E402

SRC = f'#include "{os.path.join(ROOT, "range-inversions", "RangeInversions.cpp")}"\n' + r'''
int main() {
    mt19937_64 rng(1);
    long long ranges = 0;
    RangeInversions empty(vector<int>{});
    for (int n = 1; n <= 150; n++) {
        for (int kind = 0; kind < 6; kind++) {
            vector<long long> a(n);
            for (int i = 0; i < n; i++) {
                if (kind == 0) a[i] = (long long)(rng() % 3) - 1;
                if (kind == 1) a[i] = rng() % n;
                if (kind == 2) a[i] = (long long)rng();
                if (kind == 3) a[i] = i;
                if (kind == 4) a[i] = -i;
                if (kind == 5) a[i] = 7;
            }
            RangeInversions inv(a);
            for (int l = 0; l < n; l++) {
                // want = inversions in a[l..r], grown one r at a time
                long long want = 0;
                for (int r = l; r < n; r++) {
                    for (int i = l; i < r; i++) want += a[i] > a[r];
                    long long got = inv.rangeInversions(l, r);
                    ranges++;
                    if (got != want) {
                        cout << "FAIL n=" << n << " kind=" << kind << " l=" << l << " r=" << r << " got " << got << " want " << want << "\n";
                        return 1;
                    }
                }
            }
        }
    }
    RangeInversions inv(vector<int>{3, 1, 2, 1});
    if (inv.rangeInversions(0, 3) != 4 || inv.rangeInversions(1, 3) != 1) { cout << "FAIL the header's examples\n"; return 1; }
    for (auto [l, r] : vector<pair<int, int>>{{-1, 2}, {2, 1}, {0, 4}}) {
        bool threw = false;
        try { inv.rangeInversions(l, r); } catch (const out_of_range&) { threw = true; }
        if (!threw) { cout << "FAIL no throw for " << l << " " << r << "\n"; return 1; }
    }
    // big answers: a reversed array has n(n-1)/2, past int
    int n = 100000;
    vector<int> down(n);
    for (int i = 0; i < n; i++) down[i] = -i;
    if (RangeInversions(down).rangeInversions(0, n - 1) != (long long)n * (n - 1) / 2) { cout << "FAIL big reversed\n"; return 1; }
    cout << "all passed (" << ranges << " ranges)\n";
}
'''

with tempfile.TemporaryDirectory() as tmp:
    src, exe = os.path.join(tmp, "t.cpp"), os.path.join(tmp, "t")
    open(src, "w").write(SRC)
    flags = sanitize_flags()
    print("compiler:", cxx(), "| sanitizers:", "on" if flags else "not available")
    built = subprocess.run([cxx(), "-std=c++17", "-O2", "-Wall", *flags, "-o", exe, src], capture_output=True, text=True)
    if built.returncode:
        sys.exit("FAIL compile\n" + built.stderr)
    if built.stderr:
        print(built.stderr)
    ran = subprocess.run([exe], capture_output=True, text=True)
    print(ran.stdout + ran.stderr, end="")
    sys.exit(ran.returncode)
