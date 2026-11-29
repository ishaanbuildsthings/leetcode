"""Adds longestCommonPrefix / isLexicographicallyGreater (derived_ops.add_lex_ops) to every existing template.* and
letters.* file that has rangesEqual and pointGet, and nothing else: a one-off for files written before those ops
existed (write_template adds them to anything generated from now on). Then run gen_fast.py for the fast.cpp copies.

    python3 apply_lex_ops.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from derived_ops import add_lex_ops  # noqa: E402
from note_lang import DIR  # noqa: E402

if __name__ == "__main__":
    changed = 0
    for folder in sorted(os.listdir(DIR)):
        for stem in ("template", "letters"):
            for ext, lang in ((".py", "py"), (".cpp", "cpp")):
                path = os.path.join(DIR, folder, stem + ext)
                if os.path.exists(path):
                    text = open(path).read()
                    new = add_lex_ops(text, lang)
                    if new != text:
                        open(path, "w").write(new)
                        changed += 1
    print(changed, "files given longestCommonPrefix / isLexicographicallyGreater")
