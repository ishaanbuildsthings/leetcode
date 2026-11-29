"""Per-language @memory notes.

A note may describe both implementations: "...; C++: X; Python: Y", "(C++: X; Python: Y)", or Python first. Each
language's file should only carry its own part, so lang_note keeps the segment for one language and drops the
other's. write_template applies it to a file's note line (# -> Python, // -> C++) as it writes the file.

Every file also starts with two attribution lines (template by <GitHub user>, then the file's own GitHub link).

    python3 note_lang.py           # rewrite the notes, attribution and bounds checks of every template.* / sparse.* /
                                   # letters.* in range-queries/
    python3 note_lang.py sparse    # the same, on the named kinds of file only (template, sparse, letters)
"""
import os
import re
import sys
import textwrap

from bounds import add_bounds
from derived_ops import add_derived_ops
from empty_note import add_empty_note

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "range-queries")
LABELS = {"cpp": "C++: ", "py": "Python: "}
LABEL_RE = re.compile(r"(C\+\+|Python): ")


def _segment_end(text, i):
    """End of a labeled segment starting at i: the first ';' or ')' at paren depth 0 (or the end)."""
    depth = 0
    while i < len(text):
        c = text[i]
        if c == "(":
            depth += 1
        elif c == ")":
            if depth == 0:
                return i
            depth -= 1
        elif c == ";" and depth == 0:
            return i
        i += 1
    return i


def lang_note(note, lang):
    out, i = [], 0
    while True:
        m = LABEL_RE.search(note, i)
        if not m:
            out.append(note[i:])
            return "".join(out)
        before = note[i:m.start()]
        # a group of labeled segments joined by "; "
        segs, j = {}, m.start()
        while True:
            lm = LABEL_RE.match(note, j)
            if not lm:
                break
            end = _segment_end(note, lm.end())
            segs["cpp" if lm.group(1) == "C++" else "py"] = note[lm.end():end].strip()
            if note.startswith("; ", end) and LABEL_RE.match(note, end + 2):
                j = end + 2
                continue
            j = end
            break
        keep = segs.get(lang)
        if keep is None:  # nothing for this language: drop the group and the separator before it
            out.append(re.sub(r"[;,]?\s*$", "", before))
        else:
            if before.rstrip().endswith(".") or before == "":
                keep = keep[0].upper() + keep[1:]
            out.append(before + keep)
        i = j


# C++ sparse trees used to keep their nodes in a static pool shared by every tree of the type (resetPool() between
# test cases). Each tree now owns its pool: a plain member, freed when the tree goes out of scope, so a tree per test
# case needs nothing between them. own_pool turns a generated file into that form, code and prose; a comment paragraph
# it changes is re-wrapped at 120 columns.
POOL_PROSE = [  # applied to whole comment paragraphs (lines joined by spaces) and to the note line
    (r"\s*\(resetPool\(\) between test cases\)", ""),
    (r"[;,]\s*call resetPool\(\) between test cases", ""),
    (r"\s*Tree::resetPool\(\) between test cases is\b[^.]*\.", ""),
    (r"in one pool shared by every \w+(?:<T>)?", "in a pool the tree owns"),
    (r"one pool shared by every \w+(?:<T>)?", "a pool the tree owns"),
    (r"in one shared node pool", "in a node pool the tree owns"),
    (r"One shared node pool", "A node pool per tree"),
    (r"one shared node pool", "a node pool per tree"),
    (r"node 0 is the shared all-zeros block", "node 0 is the all-zeros block"),
    (r"node 0 is the shared\b", "node 0 is the"),
    (r"the shared all-zeros block", "the all-zeros block"),
]


def _prose(t):
    for pat, rep in POOL_PROSE:
        t = re.sub(pat, rep, t)
    return t


def own_pool(text):
    if "resetPool" not in text or "move nodes between them" in text:  # (cut / paste treaps: pieces move between treaps)
        return text
    # the pool arrays: "static inline vector<T> a, b{0};" lines
    names = set()
    for decl in re.findall(r"^    static inline vector<.*?> (.*?);", text, flags=re.M):
        while re.search(r"\{[^{}]*\}", decl):  # drop initializers, innermost first ("pool{Node{Agg{}, 0}}")
            decl = re.sub(r"\{[^{}]*\}", "", decl)
        names |= set(re.findall(r"(?:^|,)\s*([A-Za-z_]\w*)", re.sub(r"=[^,]*", "", decl)))
    # const methods that create nodes on demand (the beats trees' queries) still write the pool: it becomes mutable
    grows = any(re.search(rf"\b{n}\.(?:push_back|emplace_back|resize)\(|\b{n}\[[^\]]*\]\s*=[^=]", body)
                for body in re.findall(r"\) const \{.*?\n    \}", text, flags=re.S) for n in names)
    text = re.sub(r"^    static inline (vector<)", r"    mutable \1" if grows else r"    \1", text, flags=re.M)
    text = re.sub(r"\n(    //[^\n]*\n)?    static void resetPool\(\) \{[^\n]*\}\n", "\n", text)
    text = text.replace("    static void reservePool(", "    void reservePool(")
    # a static member function becomes a plain one only if it touches the pool, or calls one that does; pure helpers
    # stay static (const queries may call them)
    funcs = {}  # name -> body
    for m in re.finditer(r"^    static (?!constexpr|inline)[^\n(]*?\b(\w+)\(", text, flags=re.M):
        i, depth = text.index("{", m.end()), 0
        for j in range(i, len(text)):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            if not depth:
                break
        funcs[m.group(1)] = text[m.start():j + 1]
    touch = {f for f, body in funcs.items() if any(re.search(rf"\b{n}\b", body) for n in names)}
    while True:
        more = {f for f, body in funcs.items() if f not in touch and any(re.search(rf"\b{g}\(", body) for g in touch)}
        if not more:
            break
        touch |= more
    for f in touch:
        text = re.sub(rf"^    static ((?!constexpr|inline)[^\n(]*?\b{f}\()", r"    \1", text, flags=re.M)
    text = text.replace("const {  // const: it only touches the shared pool", "const {  // const: it only grows the (mutable) pool")
    text = text.replace("// node 0: the shared all-zeros block", "// node 0: the all-zeros block")
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        m = re.match(r"^(\s*)// (?!@|  )", lines[i])
        if not m:
            out.append(_prose(lines[i]) if re.match(r"^\s*//   note: ", lines[i]) else lines[i])
            i += 1
            continue
        j = i  # a paragraph: consecutive "// " lines at one indent (not the @ header)
        while j < len(lines) and re.match(rf"^{m.group(1)}// (?!@|  )", lines[j]):
            j += 1
        block = lines[i:j]
        joined = " ".join(l[len(m.group(1)) + 3:] for l in block)
        changed = _prose(joined)
        if changed == joined:
            out += block
        else:
            out += textwrap.wrap(changed, 120, initial_indent=m.group(1) + "// ", subsequent_indent=m.group(1) + "// ",
                                 break_long_words=False, break_on_hyphens=False)
        i = j
    return "\n".join(out)


def fix_text(text, lang):
    def fix(m):
        return m.group(1) + lang_note(m.group(2), lang)
    if lang == "cpp":
        text = own_pool(text)
    return re.sub(r"^((?:#|//)   note: )(.*)$", fix, text, count=1, flags=re.M)


GITHUB_USER = "https://github.com/ishaanbuildsthings"
GITHUB_FILES = GITHUB_USER + "/leetcode/blob/main/templates/ultimate-template-tool/range-queries/"
OLD_CREDIT = re.compile(r"^(#|//) TEMPLATE BY .*\n(\1\s*\n)?", re.M)  # older credit lines, replaced by the header below


def attribution_lines(path):
    cm = "#" if path.endswith(".py") else "//"
    folder, name = os.path.basename(os.path.dirname(path)), os.path.basename(path)
    return [f"{cm} Template by {GITHUB_USER}", f"{cm} {GITHUB_FILES}{folder}/{name}"]


def strip_attribution(text):
    """The file without its two attribution lines (if present)."""
    lines = text.split("\n")
    if len(lines) >= 2 and re.match(r"^(#|//) Template by https://github\.com/", lines[0]):
        return "\n".join(lines[2:])
    return text


def attribute(text, path):
    """Two first lines: who made the template, and where this file lives on GitHub."""
    body = OLD_CREDIT.sub("", strip_attribution(text))
    return "\n".join(attribution_lines(path)) + "\n" + body


def folder_name(ops):
    """A template's folder: its operations, "-" joined. getAll and size are left out (nearly every structure with
    updates has getAll, and its sparse version, which can't, shares the folder; size came later, and every structure
    whose length changes has it)."""
    return "-".join(o for o in ops if o not in FREE_OPS)


# ops a template gets for free from ones it has (add_derived_ops): also left out of folder names
FREE_OPS = {"getAll", "size", "pop", "popLeft", "hashAll", "hashAllReversed", "sumAll", "minAll", "maxAll", "gcdAll", "xorAll", "andAll", "orAll", "longestPalCenteredAtI", "longestPalCenteredAtIPlusOne", "longestCommonPrefix", "isLexicographicallyGreater"}
LENGTH_OPS = {"append", "appendLeft", "insertAt", "insertCopiesAt", "cut", "paste", "merge", "split", "trisect"}


def add_size(text, lang):
    """size() as an op (O(1)) on every template whose length changes and whose class has a public size() method:
    it goes into @operations and @complexities (folder names leave it out)"""
    cm = "#" if lang == "py" else "//"
    m = re.search(rf"^{re.escape(cm)} @operations: (.*)$", text, re.M)
    if not m:
        return text
    ops = m.group(1).split()
    has = re.search(r"^    def size\(self\):" if lang == "py" else r"^    (?:int|long long) size\(\) const", text, re.M)
    if "size" in ops or not LENGTH_OPS & set(ops) or not has:
        return text
    text = text.replace(m.group(0), f"{cm} @operations: {' '.join(sorted(ops + ['size']))}", 1)
    return re.sub(rf"^({re.escape(cm)}   build: )", rf"{cm}   size: 1\n\1", text, count=1, flags=re.M)


def add_size_method(code, lang):
    """code with size() (the length of arr, the plain array the structure keeps) right after its getAll()"""
    if lang == "py":
        a = "\n    def getAll(self):\n        return list(self.arr)\n"
        block = "\n    # O(1) -- the current length of the array\n    def size(self):\n        return len(self.arr)\n"
    else:
        a = "\n    vector<T> getAll() const { return arr; }\n"
        block = "\n    // O(1) -- the current length of the array\n    int size() const { return (int)arr.size(); }\n"
    assert a in code, "no getAll returning arr"
    k = code.index(a) + len(a)
    return code[:k] + block + code[k:]


WHOLE_OPS = ("getAll", "sumAll", "minAll", "maxAll", "gcdAll", "xorAll", "andAll", "orAll", "hashAll", "hashAllReversed")


def drop_get_all(text):
    """A dense template's header or body without getAll and the whole-array aggregates (sumAll, minAll, ...; a sparse
    tree over a huge index range has none of them, see add_derived_ops), for the sparse version generated from it: the
    header lines naming them, and every blank-line-separated block that mentions one (getAll and its helper getAllRec)."""
    for op in WHOLE_OPS:
        text = re.sub(rf"^((?:#|//) @operations:.*?) {op}\b", r"\1", text, flags=re.M)
        text = re.sub(rf"^(?:#|//)   {op}: .*\n", "", text, flags=re.M)
    return "\n\n".join(b for b in text.split("\n\n") if not any(op in b for op in WHOLE_OPS))  # (substring: getAllRec too)


def add_get_all(code, lang):
    """code with getAll() (a copy of arr, the plain array the structure keeps) right after its O(1) pointGet."""
    if lang == "py":
        m = re.search(r"\n    def pointGet\(self, i\):\n        return self\.arr\[i\]\n", code)
        block = "\n    # O(N) -- the whole array (a copy)\n    def getAll(self):\n        return list(self.arr)\n"
    else:
        m = re.search(r"\n    T pointGet\((?:long long|int) i\) const \{ return arr\[i\]; \}\n", code)
        block = "\n    // O(N) -- the whole array (a copy)\n    vector<T> getAll() const { return arr; }\n"
    assert m, "no O(1) pointGet over arr"
    return code[:m.end()] + block + code[m.end():]


def fix_copies_cost(text):
    """insertCopiesAt builds its K copies as nodes before splicing them in, so its header cost carries a K term
    (K+log(N) expected), matching the method comment; the generators' op-cost tables only know the splice."""
    return re.sub(r"^((?:#|//)   insertCopiesAt: )(?!K\+)", r"\1K+", text, flags=re.M)


def write_template(path, text):
    lang = "py" if path.endswith(".py") else "cpp"
    open(path, "w").write(attribute(fix_copies_cost(fix_text(add_empty_note(add_bounds(add_derived_ops(add_size(text, lang), lang), lang), lang), lang)), path))


if __name__ == "__main__":
    changed = 0
    for folder in sorted(os.listdir(DIR)):
        for stem in sys.argv[1:] or ("template", "sparse", "letters"):
            for ext, lang in ((".py", "py"), (".cpp", "cpp")):
                path = os.path.join(DIR, folder, stem + ext)
                if os.path.exists(path):
                    text = open(path).read()
                    new = attribute(fix_copies_cost(fix_text(add_empty_note(add_bounds(add_derived_ops(add_size(text, lang), lang), lang), lang), lang)), path)
                    if new != text:
                        open(path, "w").write(new)
                        changed += 1
    print(changed, "files rewritten")
