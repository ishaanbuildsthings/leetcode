"""Sparse tables that also answer where the min / max is (leftmost or rightmost on ties), in O(1) like the value.

    python3 gen_sparse_table_idx.py

One folder per (aggregate set holding min or max, choice of stored indices): sparse-table-<names>-idx-<mnL mnR mxL mxR>.
The aggregate sets are those of gen_sparse_tables.py plus min alone and max alone. An aggregate that gets an index keeps
index tables instead of its value table: level k holds, for every window of 2^k values, the position of its min (or
max), and the value is read from the array. A range combines the window starting at l and the one ending at r; they
overlap, and a tie goes to the left window for the leftmost index and to the right one for the rightmost, which is
right even across the overlap (a position in the overlap is in both windows). The C++ files carry the prelude; then
run gen_fast.py and format_long_lines.py like the other sparse tables.
"""
import itertools
import os
import textwrap

from gen_sparse_tables import AGGS, ORDER, EUCLID, PRELUDE, class_of
from note_lang import write_template

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "range-queries")
# index table -> (aggregate, op, side, python "i wins over j", c++ "i wins over j")
IDX = {"mnL": ("min", "rangeMinLeftmostIdx", "leftmost", "a[i] <= a[j]", "a[i] <= a[j]"),
       "mnR": ("min", "rangeMinRightmostIdx", "rightmost", "a[i] < a[j]", "a[i] < a[j]"),
       "mxL": ("max", "rangeMaxLeftmostIdx", "leftmost", "a[i] >= a[j]", "a[i] >= a[j]"),
       "mxR": ("max", "rangeMaxRightmostIdx", "rightmost", "a[i] > a[j]", "a[i] > a[j]")}


def choices(names):
    mins = [()] + ([("mnL",), ("mnR",), ("mnL", "mnR")] if "min" in names else [])
    maxs = [()] + ([("mxL",), ("mxR",), ("mxL", "mxR")] if "max" in names else [])
    return [a + b for a in mins for b in maxs if a or b]


def folder_of(names, idx):
    return "sparse-table-" + "-".join(names) + "-idx-" + "-".join(idx)


def indexed(n, idx):  # the index tables aggregate n keeps (none: it keeps its value table)
    return [i for i in idx if IDX[i][0] == n]


def header(cm, names, idx):
    ops = sorted(["pointGet"] + [AGGS[n][0] for n in names] + [IDX[i][1] for i in idx])
    cost = {op: "1" for op in ops}
    if "gcd" in names:
        cost["rangeGcd"] = EUCLID
    lines = [f"{cm} @operations: {' '.join(ops)}", f"{cm} @data-structure-type: sparse-table"]
    if set(names) <= {"min", "max"}:  # (comparisons only, so it takes characters as it is)
        lines.append(f"{cm} @letters: same")
    lines.append(f"{cm} @complexities:")
    lines += [f"{cm}   {op}: {cost[op]}" for op in ops]
    lines.append(f"{cm}   build: {'N*log(N)*log(U) ?' if 'gcd' in names else 'N*log(N)'}")
    tables = ["a[1*N]"]
    for n in names:
        tables += [f"{i}[1*N*log(N)]" for i in indexed(n, idx)] or [f"{AGGS[n][2]}[1*N*log(N)]"]
    lines += [f"{cm} @memory:", f"{cm}   layout: none", f"{cm}   node: {' '.join(tables)}", f"{cm}   tags: none",
              f"{cm}   other: none",
              f"{cm}   note: the array, then per aggregate log(N) levels of up to N entries; an aggregate with a stored index "
              "keeps positions instead of values"]
    return "\n".join(lines) + "\n"


def intro(cm, names, idx):
    words = [AGGS[n][1] for n in names]
    what = ", ".join(words[:-1]) + " and " + words[-1] if len(words) > 1 else words[0]
    wheres = [f"the {IDX[i][2]} index of the {IDX[i][0]} ({i})" for i in idx]
    where = ", ".join(wheres[:-1]) + " and " + wheres[-1] if len(wheres) > 1 else wheres[0]
    text = (f"Static range {what}, plus {where}, all O(1). Level k of a table covers every window of 2^k values; a range "
            "is the combine of the two largest power-of-two windows that fit, one starting at l and one ending at r (they "
            "overlap, which is fine for these). An aggregate with a stored index keeps the position of its min / max per "
            "window instead of the value, and reads the value from the array; on a tie the left window wins for the "
            "leftmost index, the right one for the rightmost. No updates. All indices 0-based, ranges inclusive.")
    if "gcd" in names:
        text += " A gcd is a Euclid run, O(log U), so rangeGcd costs one of those and the build N log N of them."
    return "\n".join(textwrap.wrap(text, 117, initial_indent=f"{cm} ", subsequent_indent=f"{cm} ")) + "\n"


def py_file(names, idx):
    cls = class_of(names) + "Idx"
    out = [header("#", names, idx), "\n", intro("#", names, idx)]
    if "gcd" in names:
        out.append("from math import gcd\n")
    out.append(f'''

class {cls}:
    # O(N log N) -- arr: the array (a list)
    def __init__(self, arr):
        self.n = n = len(arr)
        self.a = a = list(arr)
''')
    for n in names:
        _, word, tab, comb, _, _ = AGGS[n]
        for i in indexed(n, idx):
            side, wins = IDX[i][2], IDX[i][3]
            out.append(f'''        # {i}[k][p]: the {side} position of the {word} of arr[p .. p + 2^k - 1]
        self.{i} = t = [list(range(n))]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([i if {wins} else j for i, j in zip(prev, prev[half:])])
            half *= 2
''')
        if not indexed(n, idx):
            out.append(f'''        # {tab}[k][i]: the {word} of arr[i .. i + 2^k - 1]
        self.{tab} = t = [a]
        half = 1
        while 2 * half <= n:
            prev = t[-1]
            t.append([{comb} for a, b in zip(prev, prev[half:])])
            half *= 2
''')
    out.append('''
    # O(1) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        return self.a[i]
''')
    for n in names:
        op, _, tab, comb, _, returns = AGGS[n]
        cost = "O(log U)" if n == "gcd" else "O(1)"
        ix = indexed(n, idx)
        if ix:
            i0, wins = ix[0], IDX[ix[0]][3]
            body = f'''        row, a = self.{i0}[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return a[i] if {wins} else a[j]'''
        else:
            body = f'''        row = self.{tab}[k]
        a, b = row[l], row[r - (1 << k) + 1]
        return {comb}'''
        out.append(f'''
    # {cost} -- {returns}; needs 0 <= l <= r < n, else IndexError
    def {op}(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"{op}: needs 0 <= l <= r < n, got l = {{l}}, r = {{r}}, n = {{self.n}}")
        k = (r - l + 1).bit_length() - 1
{body}
''')
        for i in ix:
            ag, iop, side, wins, _ = IDX[i]
            out.append(f'''
    # O(1) -- the {side} i in [l, r] where a[i] is the {ag} of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def {iop}(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"{iop}: needs 0 <= l <= r < n, got l = {{l}}, r = {{r}}, n = {{self.n}}")
        k = (r - l + 1).bit_length() - 1
        row, a = self.{i}[k], self.a
        i, j = row[l], row[r - (1 << k) + 1]
        return i if {wins} else j
''')
    return "".join(out)


def cpp_file(names, idx):
    cls = class_of(names) + "Idx"
    vals = [AGGS[n][2] for n in names if not indexed(n, idx)]
    out = [PRELUDE, header("//", names, idx), "\n", intro("//", names, idx), "// T is any integral type (int, long long, ...).\n"]
    out.append(f'''template <typename T>
struct {cls} {{
    int n;
    vector<T> a;
''')
    if vals:
        out.append(f"    vector<vector<T>> {', '.join(vals)};  // tab[k][i] = that aggregate of a[i .. i + 2^k - 1]\n")
    out.append(f"    vector<vector<int>> {', '.join(idx)};  // idx[k][i] = where that min / max of a[i .. i + 2^k - 1] is\n\n")
    for n in names:
        if not indexed(n, idx):
            _, _, tab, _, comb, _ = AGGS[n]
            out.append(f"    static T {tab}Of(T a, T b) {{ return {comb}; }}\n")
    for i in idx:
        out.append(f"    int {i}Of(int i, int j) const {{ return {IDX[i][4]} ? i : j; }}  // ({IDX[i][2]} {IDX[i][0]})\n")
    build = "O(N log N log U) -- N log N gcds, each up to O(log U)" if "gcd" in names else "O(N log N)"
    out.append(f'''
    // {build}
    explicit {cls}(const vector<T>& arr) : n((int)arr.size()), a(arr) {{
        int levels = n ? 32 - __builtin_clz(n) : 1;
''')
    for tab in vals:
        out.append(f"        {tab}.assign(levels, vector<T>());\n        {tab}[0] = a;\n")
    for i in idx:
        out.append(f"        {i}.assign(levels, vector<int>(n));\n        iota({i}[0].begin(), {i}[0].end(), 0);\n")
    out.append('''        for (int k = 1; k < levels; k++) {
            int half = 1 << (k - 1), len = n - (1 << k) + 1;
''')
    for tab in vals:
        out.append(f'''            {tab}[k].resize(len);
            for (int i = 0; i < len; i++) {tab}[k][i] = {tab}Of({tab}[k - 1][i], {tab}[k - 1][i + half]);
''')
    for i in idx:
        out.append(f'''            {i}[k].resize(len);
            for (int p = 0; p < len; p++) {i}[k][p] = {i}Of({i}[k - 1][p], {i}[k - 1][p + half]);
''')
    out.append('''        }
    }

    // O(1) -- a[i]; needs 0 <= i < n, else throws out_of_range
    T pointGet(int i) const {
        if (i < 0 || i >= n) throw out_of_range("pointGet: needs 0 <= i < n");
        return a[i];
    }
''')
    for n in names:
        op, _, tab, _, _, returns = AGGS[n]
        cost = "O(log U)" if n == "gcd" else "O(1)"
        ix = indexed(n, idx)
        ret = (f"a[{ix[0]}Of({ix[0]}[k][l], {ix[0]}[k][r - (1 << k) + 1])]" if ix else
               f"{tab}Of({tab}[k][l], {tab}[k][r - (1 << k) + 1])")
        out.append(f'''
    // {cost} -- {returns}; needs 0 <= l <= r < n, else throws out_of_range
    T {op}(int l, int r) const {{
        if (l < 0 || l > r || r >= n) throw out_of_range("{op}: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return {ret};
    }}
''')
        for i in ix:
            ag, iop, side, _, _ = IDX[i]
            out.append(f'''
    // O(1) -- the {side} i in [l, r] where a[i] is the {ag} of a[l..r]; needs 0 <= l <= r < n, else throws out_of_range
    int {iop}(int l, int r) const {{
        if (l < 0 || l > r || r >= n) throw out_of_range("{iop}: needs 0 <= l <= r < n");
        int k = 31 - __builtin_clz(r - l + 1);
        return {i}Of({i}[k][l], {i}[k][r - (1 << k) + 1]);
    }}
''')
    out.append("};\n")
    return "".join(out)


def variants():
    for size in range(1, len(ORDER) + 1):
        for names in itertools.combinations(ORDER, size):
            for idx in choices(names):
                yield names, idx


def main():
    made = 0
    for names, idx in variants():
        path = os.path.join(DIR, folder_of(names, idx))
        os.makedirs(path, exist_ok=True)
        write_template(os.path.join(path, "template.py"), py_file(names, idx))
        write_template(os.path.join(path, "template.cpp"), cpp_file(names, idx))
        made += 1
    print(made, "sparse table index folders written")


if __name__ == "__main__":
    main()
