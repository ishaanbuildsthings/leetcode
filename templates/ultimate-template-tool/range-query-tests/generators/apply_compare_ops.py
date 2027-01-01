"""Adds firstDiff / compareWith / compareRanges (derived_ops.add_compare_ops) to every existing template.* and letters.*
file that has rangeHash, pointGet and longestCommonPrefix (and no find), rebuilds the fast.cpp / letters-fast.cpp beside each file it
changed, and touches nothing else: a one-off for files written before those ops existed (write_template adds them to
anything generated from now on).

    python3 apply_compare_ops.py              # everything
    python3 apply_compare_ops.py seg-tree     # only folders whose name contains one of these
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
from derived_ops import add_compare_ops  # noqa: E402
from format_long_lines import process  # noqa: E402
from gen_fast import STEMS, check_finished, fast_cpp  # noqa: E402
from note_lang import DIR  # noqa: E402


def one(folder):
    changed = 0
    for stem in ("template", "letters"):
        for ext, lang in ((".py", "py"), (".cpp", "cpp")):
            path = os.path.join(DIR, folder, stem + ext)
            if not os.path.exists(path):
                continue
            text = open(path).read()
            new = add_compare_ops(text, lang)
            if new == text:
                continue
            open(path, "w").write(new)
            process(path, False)
            changed += 1
            fast = os.path.join(DIR, folder, dict(STEMS)[stem] + ".cpp")
            if lang == "cpp" and os.path.exists(fast):
                made = fast_cpp(open(path).read(), stem + ".cpp", os.path.basename(fast))
                open(fast, "w").write(check_finished(made, fast))
                process(fast, False)
    return changed


if __name__ == "__main__":
    wanted = sys.argv[1:]
    folders = [f for f in sorted(os.listdir(DIR)) if not wanted or any(w in f for w in wanted)]
    with ProcessPoolExecutor() as pool:
        done = list(pool.map(one, folders, chunksize=32))
    print(sum(done), "files in", sum(map(bool, done)), "folders given firstDiff / compareWith / compareRanges")
