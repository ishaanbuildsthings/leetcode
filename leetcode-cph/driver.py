# Runs a LeetCode solution file (class Solution, no input reading) on one test from stdin, for CPH.
# The test is one value per line, the method's arguments in order, as LeetCode writes them:
#   [2,7,11,15]
#   9
# It prints the answer the way LeetCode shows it ([0,1], "abc", true, 2.00000), so CPH can compare it
# with the expected output. TreeNode / ListNode arguments (by the method's type hints) are built from lists.
#
# usage: python3 driver.py solution.py < test.txt
import collections, functools, itertools, heapq, bisect, math, string, re, random, operator, sys  # noqa: F401
from typing import *  # noqa: F401,F403
from collections import *  # noqa: F401,F403
from functools import *  # noqa: F401,F403
from itertools import *  # noqa: F401,F403
from heapq import *  # noqa: F401,F403
from bisect import *  # noqa: F401,F403
from math import *  # noqa: F401,F403
from string import *  # noqa: F401,F403
from operator import *  # noqa: F401,F403
import datetime, array, copy, decimal, fractions, statistics, numbers  # noqa: F401
try:  # LeetCode has sortedcontainers (SortedList, SortedDict, SortedSet); here only if it's installed
    from sortedcontainers import *  # noqa: F401,F403
except ImportError:
    pass
import inspect
import json

sys.setrecursionlimit(1 << 20)


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def make_tree(vals):
    # level order, like [1,null,2,3]: each real node takes the next two values as its children
    if not vals or vals[0] is None:
        return None
    nodes = [None if v is None else TreeNode(v) for v in vals]
    queue, k = [nodes[0]], 1
    for cur in queue:
        for side in ("left", "right"):
            if k < len(nodes):
                setattr(cur, side, nodes[k])
                if nodes[k]:
                    queue.append(nodes[k])
                k += 1
    return nodes[0]


def make_list(vals):
    head = None
    for v in reversed(vals or []):
        head = ListNode(v, head)
    return head


def convert(value, hint):
    text = hint if isinstance(hint, str) else repr(hint)
    for name, build in (("TreeNode", make_tree), ("ListNode", make_list)):
        if name in text:
            if re.search(r"\b[Ll]ist\[", text) and isinstance(value, list) and all(isinstance(x, list) or x is None for x in value):
                return [build(x) if x is not None else None for x in value]
            return build(value)
    return value


def show(x):
    # LeetCode's way of writing an answer
    if isinstance(x, TreeNode):
        out, queue = [], [x]
        for cur in queue:
            out.append(None if cur is None else cur.val)
            if cur is not None:
                queue += [cur.left, cur.right]
        while out and out[-1] is None:
            out.pop()
        return "[" + ",".join(show(v) for v in out) + "]"
    if isinstance(x, ListNode):
        out = []
        while x is not None and len(out) < 100000:
            out.append(show(x.val))
            x = x.next
        return "[" + ",".join(out) + "]"
    if x is None:
        return "null"
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, float):
        return f"{x:.5f}"
    if isinstance(x, str):
        return json.dumps(x, ensure_ascii=False)
    if isinstance(x, (list, tuple, set, frozenset, collections.deque)):
        return "[" + ",".join(show(v) for v in x) + "]"
    return str(x)


def parse(line):
    # one LeetCode value: JSON, with true/false/null
    return json.loads(line)


def main():
    path = sys.argv[1]
    sys.argv = sys.argv[1:]
    env = {k: v for k, v in globals().items() if not k.startswith("__")}
    env["__name__"] = "__solution__"
    with open(path) as f:
        exec(compile(f.read(), path, "exec"), env)
    cls = env["Solution"]
    methods = [name for name, f in vars(cls).items() if inspect.isfunction(f) and not name.startswith("_")]
    if not methods:
        sys.exit("class Solution has no method to call")
    name = methods[0]  # LeetCode's stub has the method first; helpers you add come after it
    method = getattr(cls(), name)
    params = list(inspect.signature(method).parameters.values())
    lines = [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    if len(lines) != len(params):
        sys.exit(f"{name}() takes {len(params)} argument(s) ({', '.join(p.name for p in params)}), but the test has {len(lines)} line(s)")
    args = [convert(parse(l), p.annotation) for l, p in zip(lines, params)]
    # your own prints go to stderr (CPH shows them apart from the answer), so they can't spoil the comparison
    real_out, sys.stdout = sys.stdout, sys.stderr
    try:
        answer = method(*args)
    finally:
        sys.stdout = real_out
    declared = inspect.signature(method).return_annotation
    if declared in (None, "None") and args:  # "-> None": changes its input in place, so show that input
        answer = args[0]
    print(show(answer))


main()
