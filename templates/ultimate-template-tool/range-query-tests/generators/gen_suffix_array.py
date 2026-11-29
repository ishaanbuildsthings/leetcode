"""Suffix array of a static array or string, with the LCP array and a sparse table over it: exact (no hashing) range
equality, longest common prefix and lexicographic compare of any two ranges, each O(1).

    python3 gen_suffix_array.py      # then gen_fast.py, format_long_lines.py, then npm run gen:range-queries in site/

  suffix-array-lcp-sparse-table   prefix doubling with counting sort (O(N log N)), Kasai's LCP array (O(N)), and a
                                  sparse table of LCP minimums (O(N log N) time and memory)

Values can be numbers (any size, negatives included) or single characters, in the very same file (@letters: same):
they are only ever compared, never hashed.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from note_lang import write_template  # noqa: E402

DIR = os.environ.get("RANGE_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "range-queries")
URL = "https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries"
FOLDER = "suffix-array-lcp-sparse-table"

COSTS = {"getAll": "N", "isLexicographicallyGreater": "1", "longestCommonPrefix": "1", "pointGet": "1", "rangesEqual": "1",
         "size": "1", "build": "N*log(N)"}
MEMORY = {"node": "sa[1*N] rank[1*N] lcp[1*N] table[1*N*log(N)]", "tags": "none", "other": "arr[1*N]"}
NOTE = ("the suffix array by prefix doubling (each round a counting sort, O(N), at most log N rounds), Kasai's LCP array "
        "between neighbouring suffixes, and a sparse table of LCP minimums, so the common prefix of any two suffixes is one "
        "range min; nothing is hashed, so every answer is exact")

ABOUT = [
    "Suffix array of a static array or string, for comparing any two ranges: are they equal, how long is their common",
    "prefix, which is lexicographically bigger, each O(1) and exact (no hashing, so no collisions to worry about). Built",
    "once in O(N log N); no updates. Values are numbers (any size, negatives included) or single characters: they are",
    "only compared with each other. All indices 0-based, ranges inclusive.",
    "Also there to read: sa[k] = the start of the k-th smallest suffix, rank[i] = where the suffix starting at i sits in",
    "sa, lcp[k] = the common prefix length of the suffixes at sa[k-1] and sa[k] (lcp[0] = 0).",
]


def header(cm):
    ops = sorted(op for op in COSTS if op != "build")
    lines = [f"@operations: {' '.join(ops)}", "@data-structure-type: suffix-array", "@letters: same", "@complexities:"]
    lines += [f"  {op}: {COSTS[op]}" for op in ops] + [f"  build: {COSTS['build']}", "@memory:", "  layout: none"]
    lines += [f"  {k}: {MEMORY[k]}" for k in ("node", "tags", "other")] + [f"  note: {NOTE}"]
    return "\n".join(f"{cm} {x}" for x in lines) + "\n"


def usage(rows, cm):
    width = max(len(code) for code, _ in rows) + 2
    return f"{cm}\n{cm} Usage:\n" + "".join(f"{cm}     {code.ljust(width)}{cm} {note}\n" if note else f"{cm}     {code}\n" for code, note in rows)


PY_USAGE = [
    ('sa = SuffixArray("banana")', "a string (values are its characters)"),
    ("nums = SuffixArray([3, 1, 4, 1, 5])", "or a list of numbers"),
    ("sa.isLexicographicallyGreater(0, 2, 1, 3)", '1: "ban" > "ana" (-1 if smaller, 0 if equal)'),
    ("sa.isLexicographicallyGreater(1, 2, 1, 3)", '-1: "an" is a proper prefix of "ana", so smaller'),
    ("sa.longestCommonPrefix(1, 3)", '3: "anana" and "ana" share "ana"'),
    ("sa.rangesEqual(1, 3, 3, 5)", 'True: "ana" == "ana"'),
]

CPP_USAGE = [
    ('string s = "banana";', ""),
    ("SuffixArray<char> sa(vector<char>(s.begin(), s.end()));", "characters: T = char"),
    ("SuffixArray<long long> nums(vector<long long>{3, 1, 4, 1, 5});", "or numbers: T = long long (or int)"),
    ("sa.isLexicographicallyGreater(0, 2, 1, 3);", '1: "ban" > "ana" (-1 if smaller, 0 if equal)'),
    ("sa.isLexicographicallyGreater(1, 2, 1, 3);", '-1: "an" is a proper prefix of "ana", so smaller'),
    ("sa.longestCommonPrefix(1, 3);", '3: "anana" and "ana" share "ana"'),
    ("sa.rangesEqual(1, 3, 3, 5);", 'true: "ana" == "ana"'),
]

PY_CLASS = '''class SuffixArray:
    # O(N log N) -- arrOrString: the array (a list of ints, any size, negatives included) or a string / list of single
    # characters (non-empty)
    def __init__(self, arrOrString):
        arr = self.arr = list(arrOrString)
        n = self.n = len(arr)
        code = {v: k for k, v in enumerate(sorted(set(arr)))}  # (each value's place among the distinct values)
        rank = [code[v] for v in arr]
        sa = sorted(range(n), key=rank.__getitem__)
        classes = len(code)
        k = 1
        while classes < n:  # (sorted by the first k values; done once every suffix is in a class of its own)
            # by the second half first (a suffix too short to have one comes first), then a stable counting sort by
            # the first half
            byHalf = list(range(n - k, n)) + [i - k for i in sa if i >= k]
            start = [0] * (classes + 1)
            for r in rank:
                start[r + 1] += 1
            for c in range(classes):
                start[c + 1] += start[c]
            for i in byHalf:
                r = rank[i]
                sa[start[r]] = i
                start[r] += 1
            newRank = [0] * n
            c = 0
            prev = sa[0]
            prevKey = (rank[prev], rank[prev + k] if prev + k < n else -1)
            for t in range(1, n):
                i = sa[t]
                key = (rank[i], rank[i + k] if i + k < n else -1)
                if key != prevKey:
                    c += 1
                    prevKey = key
                newRank[i] = c
            rank = newRank
            classes = c + 1
            k *= 2
        self.sa, self.rank = sa, rank
        # Kasai: lcp[t] = common prefix of the suffixes at sa[t-1] and sa[t]; walking i in text order, it drops by at
        # most 1 per step, so O(N) in all
        lcp = self.lcp = [0] * n
        h = 0
        for i in range(n):
            t = rank[i]
            if t == 0:
                h = 0
                continue
            j = sa[t - 1]
            while i + h < n and j + h < n and arr[i + h] == arr[j + h]:
                h += 1
            lcp[t] = h
            if h:
                h -= 1
        # table[p][t] = min of lcp[t .. t + 2^p - 1]
        table = self.table = [lcp]
        p = 1
        while (1 << p) <= n:
            last, half = table[-1], 1 << (p - 1)
            table.append([min(last[t], last[t + half]) for t in range(n - (1 << p) + 1)])
            p += 1

    # O(1) -- the length of the array
    def size(self):
        return self.n

    # O(N) -- the whole array as a list
    def getAll(self):
        return list(self.arr)

    # O(1) -- a[i]
    def pointGet(self, i):
        return self.arr[i]

    # O(1) -- how many values match going right from a[i] and a[j]: the largest k with a[i..i+k-1] == a[j..j+k-1] (0 when
    # a[i] != a[j]; i == j gives n - i); needs 0 <= i < n and 0 <= j < n, else raises IndexError
    def longestCommonPrefix(self, i, j):
        n = self.n
        if not (0 <= i < n and 0 <= j < n):
            raise IndexError(f"longestCommonPrefix: needs 0 <= i < n and 0 <= j < n, got i = {i}, j = {j}, n = {n}")
        return self._lcp(i, j)

    # O(1) -- are a[l1..r1] and a[l2..r2] equal (same length, and the suffixes there share at least that much)
    def rangesEqual(self, l1, r1, l2, r2):
        return r1 - l1 == r2 - l2 and self._lcp(l1, l2) > r1 - l1

    # O(1) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are equal, -1 if
    # it is smaller (a proper prefix is the smaller one), not a bool: when they differ before either ends, the suffixes'
    # order in the suffix array is the answer
    def isLexicographicallyGreater(self, l1, r1, l2, r2):
        len1, len2 = r1 - l1 + 1, r2 - l2 + 1
        if self._lcp(l1, l2) >= min(len1, len2):
            return (len1 > len2) - (len1 < len2)
        return 1 if self.rank[l1] > self.rank[l2] else -1

    # ---- internals ----

    def _lcp(self, i, j):  # common prefix of the suffixes at i and j: the min of lcp between their places in sa
        if i == j:
            return self.n - i
        x, y = self.rank[i], self.rank[j]
        if x > y:
            x, y = y, x
        x += 1
        p = (y - x + 1).bit_length() - 1
        row = self.table[p]
        return min(row[x], row[y - (1 << p) + 1])
'''

CPP_CLASS = '''template <typename T>
struct SuffixArray {
    vector<T> seq;
    int n;
    vector<int> sa, rank, lcp;
    vector<vector<int>> table;  // table[p][t] = min of lcp[t .. t + 2^p - 1]

    // O(N log N) -- arr: the array (a vector of ints, long longs or chars; any values, negatives included;
    // non-empty)
    explicit SuffixArray(const vector<T>& arr) : seq(arr), n((int)arr.size()), sa(n), rank(n), lcp(n) {
        vector<T> distinct(seq);
        sort(distinct.begin(), distinct.end());
        distinct.erase(unique(distinct.begin(), distinct.end()), distinct.end());
        for (int i = 0; i < n; i++) rank[i] = (int)(lower_bound(distinct.begin(), distinct.end(), seq[i]) - distinct.begin());
        int classes = (int)distinct.size();
        iota(sa.begin(), sa.end(), 0);
        stable_sort(sa.begin(), sa.end(), [&](int a, int b) { return rank[a] < rank[b]; });
        vector<int> byHalf(n), start, newRank(n);
        for (int k = 1; classes < n; k *= 2) {  // (sorted by the first k values; done once every class is a single suffix)
            // by the second half first (a suffix too short to have one comes first), then a stable counting sort by the
            // first half
            int m = 0;
            for (int i = n - k; i < n; i++) byHalf[m++] = i;
            for (int i : sa)
                if (i >= k) byHalf[m++] = i - k;
            start.assign(classes + 1, 0);
            for (int r : rank) start[r + 1]++;
            for (int c = 0; c < classes; c++) start[c + 1] += start[c];
            for (int i : byHalf) sa[start[rank[i]]++] = i;
            auto key = [&](int i) { return make_pair(rank[i], i + k < n ? rank[i + k] : -1); };
            int c = 0;
            newRank[sa[0]] = 0;
            for (int t = 1; t < n; t++) {
                if (key(sa[t]) != key(sa[t - 1])) c++;
                newRank[sa[t]] = c;
            }
            swap(rank, newRank);
            classes = c + 1;
        }
        // Kasai: lcp[t] = common prefix of the suffixes at sa[t-1] and sa[t]; walking i in text order, it drops by at
        // most 1 per step, so O(N) in all
        for (int i = 0, h = 0; i < n; i++) {
            int t = rank[i];
            if (t == 0) {
                h = 0;
                continue;
            }
            int j = sa[t - 1];
            while (i + h < n && j + h < n && seq[i + h] == seq[j + h]) h++;
            lcp[t] = h;
            if (h) h--;
        }
        table.push_back(lcp);
        for (int p = 1; (1 << p) <= n; p++) {
            const vector<int>& last = table.back();
            vector<int> row(n - (1 << p) + 1);
            for (int t = 0; t < (int)row.size(); t++) row[t] = min(last[t], last[t + (1 << (p - 1))]);
            table.push_back(move(row));
        }
    }

    // O(1) -- the length of the array
    int size() const { return n; }

    // O(N) -- the whole array
    vector<T> getAll() const { return seq; }

    // O(1) -- a[i]
    T pointGet(int i) const {
        return seq[i];
    }

    // O(1) -- how many values match going right from a[i] and a[j]: the largest k with a[i..i+k-1] == a[j..j+k-1] (0
    // when a[i] != a[j]; i == j gives n - i); needs 0 <= i < n and 0 <= j < n, else throws out_of_range
    int longestCommonPrefix(int i, int j) const {
        if (i < 0 || i >= n || j < 0 || j >= n) throw out_of_range("longestCommonPrefix: needs 0 <= i < n and 0 <= j < n");
        return commonPrefix(i, j);
    }

    // O(1) -- are a[l1..r1] and a[l2..r2] equal (same length, and the suffixes there share at least that much)
    bool rangesEqual(int l1, int r1, int l2, int r2) const {
        return r1 - l1 == r2 - l2 && commonPrefix(l1, l2) > r1 - l1;
    }

    // O(1) -- compares a[l1..r1] with a[l2..r2] lexicographically: 1 if the first is greater, 0 if they are equal, -1 if
    // it is smaller (a proper prefix is the smaller one), not a bool: when they differ before either ends, the suffixes'
    // order in the suffix array is the answer
    int isLexicographicallyGreater(int l1, int r1, int l2, int r2) const {
        int len1 = r1 - l1 + 1, len2 = r2 - l2 + 1;
        if (commonPrefix(l1, l2) >= min(len1, len2)) return (len1 > len2) - (len1 < len2);
        return rank[l1] > rank[l2] ? 1 : -1;
    }

    // ---- internals ----

    int commonPrefix(int i, int j) const {  // common prefix of the suffixes at i and j: the min of lcp between their places
        if (i == j) return n - i;
        int x = rank[i], y = rank[j];
        if (x > y) swap(x, y);
        x++;
        int p = 31 - __builtin_clz(y - x + 1);
        return min(table[p][x], table[p][y - (1 << p) + 1]);
    }
};
'''


def main():
    path = os.path.join(DIR, FOLDER)
    os.makedirs(path, exist_ok=True)
    top = lambda c, name: f"{c} Template by https://github.com/ishaanbuildsthings\n{c} {URL}/{FOLDER}/{name}\n"  # noqa: E731
    py = top("#", "template.py") + header("#") + "\n" + "".join(f"# {x}\n" for x in ABOUT) + usage(PY_USAGE, "#") + "\n\n" + PY_CLASS
    cpp = (top("//", "template.cpp") + "#include <bits/stdc++.h>\nusing namespace std;\nusing ll = long long;\n\n" + header("//") +
           "\n" + "".join(f"// {x}\n" for x in ABOUT) + usage(CPP_USAGE, "//") + CPP_CLASS)
    write_template(os.path.join(path, "template.py"), py)
    write_template(os.path.join(path, "template.cpp"), cpp)
    print(f"1 suffix array template in {path}")


if __name__ == "__main__":
    main()
