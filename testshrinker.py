import sys
from math import inf
from collections import defaultdict, deque, Counter
import itertools
import random
import heapq
import bisect

# ====================================================

input = lambda: sys.stdin.readline().strip()

def II():
    return int(input())

def MII():
    return map(int, input().split())

def LII():
    return list(map(int, input().split()))

# ====================================================

cannotUseSideEffects_AutoCache = True
# Easiest to use for DP, if faster needed use manualCache one
#
# @cannotUseSideEffects_AutoCache            
# def dp(i, j): # auto hashes with a hashmap, sparse / any hashable args
#
# @cannotUseSideEffects_AutoCache(n, m) # allocates an NxM array with 0...N-1 x 0...M-1, CAN USE BOOLS since they become ints, no other hashable args
# def dp(i, j):
#     if i == n or j == m:
#         return 0
#
# DP CAN RUN MORE THAN ONCE PER STATE, so only returning values is ok
# sum(dp(x) for x in ...), max(...), [...] are all fine here

if cannotUseSideEffects_AutoCache:
    # Deep top-down DP. Time: O(states + transitions)
    # Space: O(states reached) for @cannotUseSideEffects_AutoCache, O(product of sizes) for @cannotUseSideEffects_AutoCache(sizes)
    import math
    try:
        # PyPy unrolls recursive functions too much by default, which slows down deep dp
        import pypyjit
        pypyjit.set_param("max_unroll_recursion=2")
    except ImportError:
        pass

    DP_LIMIT = 200
    dpDepth = 0
    dpPath = []
    dpEmpty = -(1 << 62) - 12345  # an int, so PyPy can store the memo as a compact int array
    dpMakers = {}

    class TooDeep(BaseException):
        pass

    def dpDrive(func, args):
        """
        Fully solves func(*args). If the recursion gets too deep, every state on the current
        path is saved, then they are finished deepest first, so each finds its child already done.
        """
        global dpDepth
        stack = [(func, args)]
        tooDeep = set()
        try:
            while stack:
                func, args = stack[-1]
                dpDepth = 1
                try:
                    func(*args)
                    stack.pop()
                except (TooDeep, RecursionError):
                    if len(dpPath) < 10:
                        raise
                    if dpPath[0] in tooDeep:
                        raise RecursionError("dp state depends on itself") from None
                    tooDeep.add(dpPath[0])
                    stack.pop()
                    stack.extend(reversed(dpPath))
                    dpPath.clear()
        finally:
            dpDepth = 0
            dpPath.clear()

    def cannotUseSideEffects_AutoCache(*sizes):
        """
        @cannotUseSideEffects_AutoCache             sparse: hashmap, any hashable positional args
        @cannotUseSideEffects_AutoCache(n, m, ...)  dense: flat array, int args with 0 <= arg < size.
        Args outside the sizes run dp directly, so they must be base cases
        """
        if dpDepth:
            raise RuntimeError("cached function created inside another one")
        sparse = len(sizes) == 1 and callable(sizes[0])
        count = 0 if sparse else len(sizes)

        if count not in dpMakers:
            if sparse:
                params, key, check, sizeParams, lookup = "*args", "args", "", "", "memo.get(args, dpEmpty)"
            else:
                params = ", ".join(f"arg{i}" for i in range(count))
                sizeParams = "".join(f", size{i}" for i in range(count))
                inside = " and ".join(f"0 <= arg{i} < size{i}" for i in range(count))
                check = f"if not ({inside}): return f({params})"
                key = "arg0"
                for i in range(1, count):
                    key = f"({key}) * size{i} + arg{i}"
                lookup = "memo[key]"

            # written out per number of params because *args is slow
            source = f"""
    def dpMake(f, memo{sizeParams}):
        def wrapped({params}):
            global dpDepth
            {check}
            key = {key}
            result = {lookup}
            if result is not dpEmpty:
                return result
            if dpDepth == 0:
                dpDrive(wrapped, ({params},))
                return memo[key]
            if dpDepth == DP_LIMIT:
                dpPath.append((wrapped, ({params},)))
                raise TooDeep
            dpDepth += 1
            try:
                result = memo[key] = f({params})
            except (TooDeep, RecursionError):
                dpPath.append((wrapped, ({params},)))
                raise
            dpDepth -= 1
            return result
        return wrapped
    """
            exec("if 1:" + source, globals())
            dpMakers[count] = dpMake
        if sparse:
            return dpMakers[count](sizes[0], {})
        return lambda f: dpMakers[count](f, [dpEmpty] * math.prod(sizes), *sizes)

# ====================================================

canUseSideEffects_ManualCache = True
# FOR SIDE EFFECTS, or if @cannotUseSideEffects_AutoCache is too slow
# Works like normal recursion with no depth limit. EACH CALL RUNS EXACTLY ONCE
# memo = [-1] * n
# @canUseSideEffects_ManualCache
# def dp(node):
#     print(f'solving {node=}') # side effect works as normal
#     if memo[node] != -1:
#         return memo[node]
#     res = 1
#     for child in children[node]:
#         res += dp(child)
#     memo[node] = res
#     return res
#
# USE PLAIN LOOPS around recursive calls. sum(dp(x) for x in ...), max(...), [...] give the right answer but use more memory somehow?
# Also keep few variables in the function, every unfinished call stays in memory
# Also cyclic "for loop caching" (dp1 calls dp2 which calls dp1) may actually hit a recursive limit by calling each other and it ends up being recursion

if canUseSideEffects_ManualCache:
    # Deep DFS. Each call runs once. Time: O(calls), Space: O(depth)
    import ast, inspect, textwrap, types
    dfsCompiled = {}

    # these use every item, so building a list for them first changes nothing
    DFS_USES_ALL = {"sum", "max", "min", "list", "tuple", "set", "frozenset", "sorted", "dict", "Counter", "join"}

    class AddYield(ast.NodeTransformer):
        """
        Turns every self call go(...) into (yield dfsGen(...)).
        Self calls inside sum(... for ...), [... for ...], etc. are moved into helper loops.
        """
        def __init__(self, name):
            self.name = name
            self.found = False
            self.helpers = []
            self.count = 0

        def isSelfCall(self, node):
            return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == self.name

        def hasSelfCall(self, node):
            return any(self.isSelfCall(child) for child in ast.walk(node))

        def visit_Call(self, node):
            called = getattr(node.func, "id", getattr(node.func, "attr", None))
            if node.args and (called in DFS_USES_ALL or called in ("any", "all")):
                first = node.args[0]
                if isinstance(first, ast.Call) and getattr(first.func, "id", None) == "map" and len(first.args) == 2 and getattr(first.args[0], "id", None) == self.name:
                    items = first.args[1]
                    first = node.args[0] = ast.parse("(" + self.name + "(dfsItem) for dfsItem in 0)", mode="eval").body
                    first.generators[0].iter = items
                if isinstance(first, ast.GeneratorExp) and self.hasSelfCall(first):
                    if called in ("any", "all"):
                        return self.toLoop(first, called)
                    node.args[0] = self.toLoop(first, "list")
            self.generic_visit(node)
            if not self.isSelfCall(node):
                return node
            self.found = True
            node.func.id = "dfsGen"
            return ast.Yield(node)

        def toLoop(self, node, kind):
            """Moves a comprehension into a helper generator and returns a yield of it."""
            if not self.hasSelfCall(node):
                return self.generic_visit(node)
            if any(isinstance(child, ast.NamedExpr) for child in ast.walk(node)):
                self.refuse(node)
            self.found = True
            firstItems = self.visit(node.generators[0].iter)
            node.generators[0].iter = ast.Name("dfsItems", ast.Load())
            self.count += 1
            name = "dfsLoop" + str(self.count)
            begin, step, finish = {
                "list": ("dfsResult = []", "dfsResult.append(0)", "return dfsResult"),
                "dict": ("dfsResult = {}", "dfsResult[0] = 0", "return dfsResult"),
                "any": ("pass", "if 0: return True", "return False"),
                "all": ("pass", "if not 0: return False", "return True"),
            }[kind]
            step = ast.parse("def x():\n " + step).body[0].body[0]
            if kind == "list":
                step.value.args = [node.elt]
            elif kind == "dict":
                step.targets[0].slice, step.value = node.key, node.value
            elif kind == "any":
                step.test = node.elt
            else:
                step.test.operand = node.elt
            for part in reversed(node.generators):
                for test in reversed(part.ifs):
                    step = ast.If(test, [step], [])
                step = ast.For(part.target, part.iter, [step], [])
            helper = ast.parse("def " + name + "(dfsItems):\n " + begin + "\n " + finish).body[0]
            outside, self.helpers = self.helpers, []
            step = self.visit(step)
            helper.body = self.helpers + [helper.body[0], step, helper.body[1]]
            self.helpers = outside + [helper]
            return ast.Yield(ast.Call(ast.Name(name, ast.Load()), [firstItems], []))

        def visit_ListComp(self, node):
            return self.toLoop(node, "list")

        def visit_DictComp(self, node):
            return self.toLoop(node, "dict")

        def visit_SetComp(self, node):
            if not self.hasSelfCall(node):
                return node
            return ast.Set([ast.Starred(self.toLoop(node, "list"), ast.Load())])

        def refuse(self, node):
            if self.hasSelfCall(node):
                raise SyntaxError("canUseSideEffects_ManualCache: line " + str(node.lineno) + " of the function: move " + self.name + "() into a plain for loop")
            return node

        visit_GeneratorExp = visit_Lambda = visit_FunctionDef = refuse

    def canUseSideEffects_ManualCache(f):
        """Lets a normal recursive function go very deep. Does not memoize."""
        inner = dfsCompiled.get(f.__code__)
        if inner is None:
            tree = ast.parse(textwrap.dedent(inspect.getsource(f))).body[0]
            tree.decorator_list = []
            adder = AddYield(f.__name__)
            body = [adder.visit(line) for line in tree.body]
            tree.body = adder.helpers + body
            if not adder.found:
                return f
            tree.name = "dfsGen"
            outer = ast.parse("def outer(" + ", ".join(f.__code__.co_freevars) + "): pass").body[0]
            outer.body = [tree]
            module = ast.fix_missing_locations(ast.Module([outer], []))
            ast.increment_lineno(module, f.__code__.co_firstlineno - 1)
            code = compile(module, f.__code__.co_filename, "exec")
            for name in ("outer", "dfsGen"):
                code = next(c for c in code.co_consts if isinstance(c, types.CodeType) and c.co_name == name)
            inner = dfsCompiled[f.__code__] = code

        cells = dict(zip(f.__code__.co_freevars, f.__closure__ or ()))
        cells["dfsGen"] = types.CellType()
        gen = types.FunctionType(inner, f.__globals__, f.__name__, f.__defaults__, tuple(cells[name] for name in inner.co_freevars))
        gen.__kwdefaults__ = f.__kwdefaults__
        cells["dfsGen"].cell_contents = gen

        def wrapped(*args, **kwargs):
            stack = [gen(*args, **kwargs)]
            result = None
            while stack:
                try:
                    child = stack[-1].send(result)
                except StopIteration as done:
                    result = done.value
                    stack.pop()
                else:
                    stack.append(child)
                    result = None
            return result

        return wrapped

# ====================================================

fmin = lambda x, y : x if x < y else y
fmax = lambda x, y : x if x > y else y

# ====================================================

DEBUG = True
debug = print if DEBUG else lambda *args, **kwargs: None

# ====================================================

# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/range-queries/leftmostLtX-leftmostLteX-pointAdd-pointAssign-pointChmax-pointChmin-pointGet-rangeAdd-rangeMin-rightmostLtX-rightmostLteX/template.py
# @operations: getAll leftmostLtX leftmostLteX minAll pointAdd pointAssign pointChmax pointChmin pointGet rangeAdd rangeMin rightmostLtX rightmostLteX
# @data-structure-type: lazy-seg-tree
# @complexities:
#   getAll: N
#   leftmostLtX: log(N)
#   leftmostLteX: log(N)
#   pointAdd: log(N)
#   pointAssign: log(N)
#   pointChmax: log(N)
#   pointChmin: log(N)
#   pointGet: log(N)
#   rangeAdd: log(N)
#   rangeMin: log(N)
#   rightmostLtX: log(N)
#   rightmostLteX: log(N)
#   minAll: log(N)
#   build: N
# @memory:
#   layout: 2n-iterative
#   node: mn[2*N]
#   tags: add[1*N]
#   other: none
#   note: leaves [n, 2n) hold each value's own aggregates; tags live on the N internal nodes only

# Lazy segment tree with composable aggregates (2N iterative): range updates (rangeAdd) and range queries in O(logN);
# each node keeps its min over its range. All indices 0-based, ranges inclusive [l, r]; searches return -1 when
# nothing qualifies. Leaves tree[n..2n); a node used by a query or update is a perfect subtree of 2^s leaves (s = its
# level), and every internal node holds its pending tags ("applied here, not yet to my children"): an update pushes
# the tags on its two boundary leaf paths, tags the covering nodes, then rebuilds both paths, each node redoing its
# own pending tag.

INF, NEG = float("inf"), float("-inf")


class LazySegTree:
    __slots__ = ('n', 'h', 'mn', 'add')


    # O(N) -- arr: the initial array (non-empty)
    def __init__(self, arr):
        n = self.n = len(arr)
        self.h = n.bit_length()
        self.mn = [0] * n + list(arr)
        self.add = [0] * n
        for x in range(n - 1, 0, -1):
            self._pull(x)

    # O(N) -- the whole array, every pending tag pushed down on the way
    def getAll(self):
        n = self.n
        for x in range(1, n):  # (parents before children)
            self._push(x)
        return [self._leaf(p) for p in range(n, 2 * n)]

    # O(logN) -- the first i in [l, r] with a[i] < x, or -1 (a walk pruned by the node min); needs 0 <= l <= r < n,
    # else IndexError
    def leftmostLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"leftmostLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, F = self.n, self.mn
        for t, s in self._nodes(l, r):
            if F[t] < x:  # the first covering node with a passing value: walk down it
                while t < n:
                    self._push(t)
                    t = 2 * t if F[2 * t] < x else 2 * t + 1
                return t - n
        return -1

    # O(logN) -- the first i in [l, r] with a[i] <= x, or -1 (a walk pruned by the node min); needs 0 <= l <= r < n,
    # else IndexError
    def leftmostLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"leftmostLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, F = self.n, self.mn
        for t, s in self._nodes(l, r):
            if F[t] <= x:  # the first covering node with a passing value: walk down it
                while t < n:
                    self._push(t)
                    t = 2 * t if F[2 * t] <= x else 2 * t + 1
                return t - n
        return -1

    # O(logN) -- a[i] += v; needs 0 <= i < n, else IndexError
    def pointAdd(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAdd: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._pushPath(p)
        self._setLeaf(p, self._leaf(p) + v)
        self._rebuild(p)

    # O(logN) -- a[i] = v; needs 0 <= i < n, else IndexError
    def pointAssign(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointAssign: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._pushPath(p)
        self._setLeaf(p, v)
        self._rebuild(p)

    # O(logN) -- a[i] = max(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmax(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmax: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._pushPath(p)
        self._setLeaf(p, max(self._leaf(p), v))
        self._rebuild(p)

    # O(logN) -- a[i] = min(a[i], v); needs 0 <= i < n, else IndexError
    def pointChmin(self, i, v):
        if not 0 <= i < self.n:
            raise IndexError(f"pointChmin: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._pushPath(p)
        self._setLeaf(p, min(self._leaf(p), v))
        self._rebuild(p)

    # O(logN) -- a[i]; needs 0 <= i < n, else IndexError
    def pointGet(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pointGet: needs 0 <= i < n, got i = {i}, n = {self.n}")
        p = i + self.n
        self._pushPath(p)
        return self._leaf(p)

    # O(logN) -- a[i] += v for i in [l, r]; needs 0 <= l <= r < n, else IndexError
    def rangeAdd(self, l, r, v):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeAdd: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n = self.n
        self._pushPath(l + n)
        self._pushPath(r + n)
        lo, hi = l + n, r + n + 1
        while lo < hi:
            if lo & 1:
                self._applyAdd(lo, v)
                lo += 1
            if hi & 1:
                hi -= 1
                self._applyAdd(hi, v)
            lo >>= 1
            hi >>= 1
        self._rebuild(l + n)
        self._rebuild(r + n)

    # O(logN) -- min of a[l..r]; needs 0 <= l <= r < n, else IndexError
    def rangeMin(self, l, r):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rangeMin: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, mn = self.n, self.mn
        self._pushPath(l + n)
        self._pushPath(r + n)
        res, lo, hi = INF, l + n, r + n + 1
        while lo < hi:
            if lo & 1:
                if mn[lo] < res:
                    res = mn[lo]
                lo += 1
            if hi & 1:
                hi -= 1
                if mn[hi] < res:
                    res = mn[hi]
            lo >>= 1
            hi >>= 1
        return res

    # O(logN) -- the last i in [l, r] with a[i] < x, or -1 (a walk pruned by the node min); needs 0 <= l <= r < n,
    # else IndexError
    def rightmostLtX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rightmostLtX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, F = self.n, self.mn
        for t, s in reversed(self._nodes(l, r)):
            if F[t] < x:  # the last covering node with a passing value: walk down it
                while t < n:
                    self._push(t)
                    t = 2 * t + 1 if F[2 * t + 1] < x else 2 * t
                return t - n
        return -1

    # O(logN) -- the last i in [l, r] with a[i] <= x, or -1 (a walk pruned by the node min); needs 0 <= l <= r < n,
    # else IndexError
    def rightmostLteX(self, l, r, x):
        if not 0 <= l <= r < self.n:
            raise IndexError(f"rightmostLteX: needs 0 <= l <= r < n, got l = {l}, r = {r}, n = {self.n}")
        n, F = self.n, self.mn
        for t, s in reversed(self._nodes(l, r)):
            if F[t] <= x:  # the last covering node with a passing value: walk down it
                while t < n:
                    self._push(t)
                    t = 2 * t + 1 if F[2 * t + 1] <= x else 2 * t
                return t - n
        return -1

    # O(log(N)) -- min of the whole array a[0..n-1] (rangeMin(0, n - 1)); needs n >= 1, else raises IndexError
    def minAll(self):
        if self.n < 1:
            raise IndexError("minAll: needs n >= 1")
        return self.rangeMin(0, self.n - 1)

    # ---- internals ----

    def _setLeaf(self, p, v):  # leaf p holds v alone
        self.mn[p] = v

    def _leaf(self, p):  # the value at leaf p
        return self.mn[p]

    def _pull(self, x):  # recompute node x from its children, then redo its own pending tags
        a, b = 2 * x, 2 * x + 1
        u, w = self.mn[a], self.mn[b]
        self.mn[x] = u if u < w else w
        if self.add[x]:
            self._setAdd(x, self.add[x])

    def _rebuild(self, p):  # recompute every ancestor of leaf p
        while p > 1:
            p >>= 1
            self._pull(p)

    def _nodes(self, l, r):  # the O(logN) nodes covering a[l..r], left to right, each with its level
        n = self.n
        self._pushPath(l + n)
        self._pushPath(r + n)
        lo, hi, s, left, right = l + n, r + n + 1, 0, [], []
        while lo < hi:
            if lo & 1:
                left.append((lo, s))
                lo += 1
            if hi & 1:
                hi -= 1
                right.append((hi, s))
            lo >>= 1
            hi >>= 1
            s += 1
        return left + right[::-1]

    def _setAdd(self, x, v):  # every value under node x gains v
        self.mn[x] += v

    def _applyAdd(self, x, v):
        self._setAdd(x, v)
        if x < self.n:
            self.add[x] += v

    def _push(self, x):  # hand node x's pending tags to its children
        a, b = 2 * x, 2 * x + 1
        if self.add[x]:
            v = self.add[x]
            self._applyAdd(a, v)
            self._applyAdd(b, v)
            self.add[x] = 0

    def _pushPath(self, p):  # hand down every pending tag on the path from the root to leaf p
        for s in range(self.h, 0, -1):
            self._push(p >> s)



# ==================== FILL THIS IN ==========================================

# 3. Makes one random test. Use the problem's REAL limits: tests start tiny and grow until brute is too slow.
#
#    !!! THE RETURN ORDER MUST MATCH THE INPUT ORDER OF solve AND brute !!!
#    You return:  N, A, K
#    They get:    solve(N, A, K)   brute(N, A, K)
def gen_test(rand):
    N = rand.number(1, 200000)
    A = rand.numbers(N, 1, 1000000000)
    K = rand.number(1, N)
    return [N, A, K]  # <- same order as solve and brute


if True:  # ==================== COLLAPSE THIS: the shrinker, don't touch ==============
    import os
    import random
    import signal
    import sys
    from bisect import insort
    from collections import defaultdict
    from copy import deepcopy
    from inspect import signature
    from multiprocessing import Pipe
    from time import monotonic

    class Rand:
        # Hands out every random number of a test and writes it down in drawn, so the shrinker
        # can edit the numbers and have gen_test rebuild a smaller test from them.
        #
        # Each line of gen_test that asks for numbers has its own cap: how far from the simplest
        # allowed number (the one closest to 0) it may go. That is what the search below grows.
        def __init__(self, replay=None, caps=None, focus=None, no_leaps=()):
            self.replay = replay  # the numbers to hand out, or None for new random ones
            self.drawn = []
            self.caps = caps  # line -> cap
            self.focus = focus  # the line being grown, always used at its full cap
            self.no_leaps = no_leaps  # lines of list values that must stay small
            self.chosen = {}  # line -> the cap it got in this test
            self.leaped = []  # lines of list values that got their real limits in this test
            self.cut = set()  # lines where the cap mattered

        def pick(self, lo, hi):
            if lo > hi:
                raise ValueError(f"impossible test: asked for a number from {lo} to {hi}")
            if self.replay is None:
                x = random.randint(lo, hi)
            else:
                x = self.replay[len(self.drawn)] if len(self.drawn) < len(self.replay) else 0
                x = min(max(x, lo), hi)
            self.drawn.append(x)
            return x

        def near(self, lo, hi, is_value=False, at_least=0):
            if self.replay is not None:
                return lo, hi
            line = sys._getframe(2).f_lineno
            if line not in self.chosen:
                cap = self.caps[line]
                if self.focus and line != self.focus:  # smaller than usual, so a slow test is the focus's fault
                    cap >>= random.randint(min(1, cap.bit_length() - 1), cap.bit_length() - 1)
                elif not self.focus:
                    cap >>= random.randint(0, cap.bit_length() - 1)
                if is_value and line not in self.no_leaps and random.random() < 0.25:
                    cap = 1 << 100
                    self.leaped.append(line)
                self.chosen[line] = cap
            cap = max(self.chosen[line], at_least)
            simplest = min(max(0, lo), hi)
            low, high = max(lo, simplest - cap), min(hi, simplest + cap)
            if (low, high) != (lo, hi):
                self.cut.add(line)
            return low, high

        # a number on its own: a length, k, a target, ...
        def number(self, lo, hi):
            lo, hi = self.near(lo, hi)
            if self.focus and sys._getframe(1).f_lineno == self.focus and random.random() < 0.5:
                lo = hi  # try the biggest one too, to see if it is too slow
            return self.pick(lo, hi)

        # a number inside a list, or a weight: big ones never make the test longer
        def value(self, lo, hi):
            return self.pick(*self.near(lo, hi, is_value=True))

        def numbers(self, count, lo, hi):
            lo, hi = self.near(lo, hi, is_value=True)
            return [self.pick(lo, hi) for _ in range(count)]

        def string(self, length, chars):
            return "".join(chars[self.pick(0, len(chars) - 1)] for _ in range(length))

        # adds a number from lo to hi that isn't in used (a sorted list) to it
        def fresh(self, lo, hi, used):
            at = len(self.drawn)
            x = self.pick(lo, hi - len(used))
            if self.replay is None:
                for taken in used:  # step over the taken ones, so every free number is equally likely
                    if taken > x:
                        break
                    x += 1
            else:
                x = min(max(self.replay[at] if at < len(self.replay) else 0, lo), hi)
                while x in used:
                    x = x + 1 if x < hi else lo
            self.drawn[at] = x
            insort(used, x)
            return x

        def distinct(self, count, lo, hi):
            lo, hi = self.near(lo, hi, is_value=True, at_least=count)
            used = []
            return [self.fresh(lo, hi, used) for _ in range(count)]

        def tree(self, num_nodes, first_node):
            label = self.distinct(num_nodes, first_node, first_node + num_nodes - 1)
            return [(label[self.pick(0, i - 1)], label[i]) for i in range(1, num_nodes)]

        # no loops or repeated edges, and following the edges as (from, to) never makes a cycle
        def graph(self, num_nodes, num_edges, first_node, connected):
            label = self.distinct(num_nodes, first_node, first_node + num_nodes - 1)
            pairs = [(i, j) for j in range(num_nodes) for i in range(j)]
            used = []
            if connected:  # a random tree first
                used = [i * (i - 1) // 2 + self.pick(0, i - 1) for i in range(1, num_nodes)]
            while len(used) < num_edges:
                self.fresh(0, len(pairs) - 1, used)
            return [(label[pairs[e][0]], label[pairs[e][1]]) for e in used]

    class TooSlow(Exception):
        pass

    def find_smallest_failure(solve, brute, gen_test, max_seconds=10):
        # the test this makes, or None if its numbers can't make one
        def build(rand):
            try:
                return gen_test(rand)
            except ValueError:
                return None

        # runs one test: "ok", "wrong" or "crashed" (brute did), and what to print about it
        def judge_test(test, solved):
            try:
                answer = solve(*deepcopy(test))
            except Exception as error:
                return "wrong", f"solve crashed: {error!r}"
            solved()
            try:
                expected = brute(*deepcopy(test))
            except Exception as error:
                return "crashed", f"{error!r}"
            return "ok" if answer == expected else "wrong", f"solve returned: {answer!r}\nbrute returned: {expected!r}"

        # Your code runs in a second process. If it takes too long, that process is thrown away and a clean
        # one takes over, so an endless loop can't hang this and a half-finished run can't break the next one.
        # (Windows can't do this: there it all runs in this process, with no time limits.)
        patience = 0.5  # seconds brute gets for one test
        helper = None  # (process id, pipe)

        def start_helper(show_prints):
            nonlocal helper
            sys.stdout.flush()
            ours, theirs = Pipe()
            pid = os.fork()
            if pid:
                theirs.close()
                helper = pid, ours
                return
            try:
                ours.close()
                if not show_prints:
                    nowhere = os.open(os.devnull, os.O_WRONLY)
                    os.dup2(nowhere, 1)
                    os.dup2(nowhere, 2)
                while True:
                    result = judge_test(theirs.recv(), lambda: theirs.send("solved"))
                    sys.stdout.flush()
                    theirs.send(result)
            finally:
                os._exit(0)

        def stop_helper():
            nonlocal helper
            if helper:
                os.kill(helper[0], signal.SIGKILL)
                os.waitpid(helper[0], 0)
                helper[1].close()
                helper = None

        # None if solve is right on this test, otherwise what went wrong. TooSlow if brute runs out of patience
        def problem(test, show_prints=False):
            if not hasattr(os, "fork"):
                verdict, text = judge_test(test, lambda: None)
            else:
                if show_prints:
                    stop_helper()
                if not helper:
                    start_helper(show_prints)
                pipe = helper[1]
                result = None
                try:
                    pipe.send(test)
                    if not pipe.poll(2):
                        stop_helper()
                        return "solve took over 2 seconds"
                    result = pipe.recv()
                    if result == "solved":
                        if not pipe.poll(patience):
                            stop_helper()
                            raise TooSlow
                        result = pipe.recv()
                except (EOFError, ConnectionError):
                    stop_helper()
                    if result == "solved":
                        raise TooSlow from None  # brute ran out of memory
                    return "solve ended the program (out of memory, exit(), ...)"
                verdict, text = result
            if verdict == "crashed":
                stop_helper()
                raise RuntimeError(f"brute crashed on this test: {test}: {text}")
            return text if verdict == "wrong" else None

        # fewer numbers is simpler, then numbers closer to 0
        def size(numbers):
            return len(numbers), [(abs(x), x < 0) for x in numbers]

        # the values gen_test makes must fit the inputs of both functions
        values = gen_test(Rand([]))
        for f, given in (solve, values), (brute, values):
            try:
                signature(f).bind(*given)
            except TypeError:
                raise TypeError(f"{f.__name__}{signature(f)} was given {len(given)} values. gen_test must return one value per input, in the same order") from None

        # only for printing
        def input_names():
            names = list(signature(solve).parameters)
            return names if len(names) == len(values) else [f"input {i}" for i in range(1, len(values) + 1)]

        # Starts with every line of gen_test tiny. They take turns growing a little. If growing one makes
        # brute too slow, that one stays where it was and the others go on. Then it mixes all sizes up to those.
        def search():
            start = monotonic()
            caps, stuck, no_leaps, cut = defaultdict(lambda: 1), set(), set(), set()
            tests, reached = 0, [0] * len(values)

            # up to count random tests: a failing one, "slow" or None
            def batch(focus, count, seconds):
                nonlocal tests
                batch_start = monotonic()
                for _ in range(count):
                    if monotonic() - batch_start > seconds:
                        break
                    rand = Rand(None, caps, focus, no_leaps)
                    test = build(rand)
                    cut.update(rand.cut)
                    if test is None:
                        continue
                    try:
                        why = problem(test)
                    except TooSlow:
                        if not rand.leaped:
                            return "slow"
                        no_leaps.update(rand.leaped)  # may be the big values, so those stay small from now on
                        continue
                    if why:
                        return rand.drawn, test
                    tests += 1
                    for i, x in enumerate(test):
                        reached[i] = max(reached[i], len(x) if hasattr(x, "__len__") else x)
                return None

            found = batch(None, 300, 1)
            while found is None and monotonic() - start < max_seconds / 2:
                growing = [line for line in caps if line in cut and line not in stuck]
                if not growing:
                    break
                cut.clear()
                for line in growing:
                    before = caps[line]
                    caps[line] += max(1, before // 2)
                    found = batch(line, 30, 0.2)
                    if found == "slow":
                        caps[line], found = before, None
                        stuck.add(line)
                    if found or monotonic() - start > max_seconds / 2:
                        break
            while found is None and monotonic() - start < max_seconds:
                cut.clear()
                found = batch(None, 300, 0.5)
                if found == "slow":  # too much at once: halve them all, then let them grow back slowly
                    found = None
                    for line in caps:
                        caps[line] = max(1, caps[line] // 2)
                elif found is None:
                    for line in cut:
                        caps[line] += max(1, caps[line] // 4)
            if found and found != "slow":
                return found
            if not tests:
                print("no test could be made and finished: check the limits in gen_test, and that brute is fast on tiny tests")
                return None
            print(f"no failing test found in {tests} tests. Biggest ones tried:")
            for name, value, most in zip(input_names(), values, reached):
                print(f"  {name}: {'length ' if hasattr(value, '__len__') else ''}up to {most}")
            return None

        print(f"looking for a failing test, up to {max_seconds} seconds...", flush=True)
        found = search()
        if found is None:
            stop_helper()
            return None
        numbers, test = found
        deadline = monotonic() + max_seconds
        # keeps the edited numbers if they make a simpler test that still fails
        def keep(edited):
            nonlocal numbers, test
            rand = Rand(edited)
            built = build(rand)
            if built is None or size(rand.drawn) >= size(numbers):
                return False
            try:
                if not problem(built):
                    return False
            except TooSlow:
                return False
            numbers, test = rand.drawn, built
            return True

        def closer_to_zero(x):
            if x < 0:
                yield -x
            step = abs(x)
            while step:
                yield x - step if x > 0 else x + step
                step //= 2

        # every edit worth trying: move one number toward 0, remove one number, or lower one
        # (it may be a length) and remove one or two after it
        def edits():
            for i, x in enumerate(numbers):
                for y in closer_to_zero(x):
                    yield numbers[:i] + [y] + numbers[i + 1:]
            for i in range(len(numbers)):
                yield numbers[:i] + numbers[i + 1:]
            for removed in (1, 2) if len(numbers) <= 60 else (1,):
                for i, x in enumerate(numbers):
                    if x == 0:
                        continue
                    start = numbers[:i] + [x - 1 if x > 0 else x + 1]
                    for j in range(i + 1, len(numbers)):
                        if removed == 1:
                            yield start + numbers[i + 1:j] + numbers[j + 1:]
                        else:
                            for k in range(j + 1, len(numbers)):
                                yield start + numbers[i + 1:j] + numbers[j + 1:k] + numbers[k + 1:]

        # edits can get stuck, so then try new random tests of about this size, in case one is even simpler
        def simpler_random_test():
            nonlocal numbers, test, patience
            patience = 0.02
            caps, stop = defaultdict(lambda: max(1, *map(abs, numbers), 1)), min(deadline, monotonic() + 1)
            while monotonic() < stop:
                rand = Rand(None, caps, None, caps)
                built = build(rand)
                try:
                    if built is not None and size(rand.drawn) < size(numbers) and problem(built):
                        numbers, test = rand.drawn, built
                        return True
                except TooSlow:
                    pass
            return False

        while monotonic() < deadline:
            for edited in edits():
                if monotonic() > deadline or keep(edited):
                    break
            else:
                if not simpler_random_test():
                    break

        patience = 0.5
        print("FAILED. Smallest failing test found:")
        for name, value in zip(input_names(), test):
            print(f"{name} = {value!r}")
        print(problem(test, show_prints=True))  # with whatever your code prints
        stop_helper()
        return test


# ==================== KEEP THIS LAST, below all your code ===================







def solve(N, A, K):
    res = 0

    seg = LazySegTree(A)

    i = 0
    loop = 0
    while i < N:
        # loop += 1
        # debug(f'{i=}')
        # debug(f'{min(i+K-1,N-1)=}')
        firstZero = seg.leftmostLteX(i, min(i + K - 1, N - 1), 0)
        # debug(f'first zero: {firstZero}')
        if firstZero == -1:
            firstZero = min(N, i + K)
        if firstZero == i:
            i += 1
            if i == N:
                break
            continue
        L = i
        R = firstZero - 1
        # debug(f'{L=} {R=}')
        mn = seg.rangeMin(L, R)
        # debug(f'{mn=}')
        res += mn
        seg.rangeAdd(L, R, -mn)
        # debug(f'seg now: {seg.getAll()}')


    return res

def brute(N, A, K):
    res = 0
    @cannotUseSideEffects_AutoCache
    def dp(tup):
        if max(tup) == 0:
            return 0
        res = inf
        for l in range(N):
            for r in range(l, N):
                if r - l + 1 > K:
                    break
                if min(tup[l:r+1]) == 0:
                    break
                narr = list(tup)
                for i in range(l, r + 1):
                    narr[i] -= 1
                ntup = tuple(narr)
                res = min(res, 1 + dp(ntup))
        return res
    return dp(tuple(A))

# N, K = MII()
# A = LII()
# ans = solve(N, K, A)
# print(ans)

find_smallest_failure(solve, brute, gen_test)
