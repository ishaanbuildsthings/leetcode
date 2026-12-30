import sys
from math import inf, ceil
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
    from typing import Any  # (only for the type checker: syntax-tree nodes are too dynamic for it)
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

        def toLoop(self, node, kind) -> "Any":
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
            step: Any = ast.parse("def x():\n " + step).body[0].body[0]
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
            helper: Any = ast.parse("def " + name + "(dfsItems):\n " + begin + "\n " + finish).body[0]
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
            tree: Any = ast.parse(textwrap.dedent(inspect.getsource(f))).body[0]
            tree.decorator_list = []
            adder = AddYield(f.__name__)
            body = [adder.visit(line) for line in tree.body]
            tree.body = adder.helpers + body
            if not adder.found:
                return f
            tree.name = "dfsGen"
            outer: Any = ast.parse("def outer(" + ", ".join(f.__code__.co_freevars) + "): pass").body[0]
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

# ==================================================================================================================================================================================================================
# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/sets/avl-with-minmax-shift/template.py
# @operations: add addCount clear count countDistinct countGtX countGteX countInValRange countLtX countLteX firstIndex kth largestLtX largestLteX lastIndex max medianHigh medianLow min pop popMax popMin remove removeAll removeCount removeInValRange removeLargestK removeSmallestK shiftAll size smallestGtX smallestGteX
# @data-structure-type: avl
# @values: online
# @keys: numbers
# @tracks: minmax shift
# @complexities:
#   add: log(N)
#   addCount: log(N)
#   clear: 1 amortized
#   count: log(N)
#   countDistinct: 1
#   countGtX: log(N)
#   countGteX: log(N)
#   countInValRange: log(N)
#   countLtX: log(N)
#   countLteX: log(N)
#   firstIndex: log(N)
#   kth: log(N)
#   largestLtX: log(N)
#   largestLteX: log(N)
#   lastIndex: log(N)
#   max: 1
#   medianHigh: log(N)
#   medianLow: log(N)
#   min: 1
#   pop: log(N)
#   popMax: log(N)
#   popMin: log(N)
#   remove: log(N)
#   removeAll: log(N)
#   removeCount: log(N)
#   removeInValRange: log(N) amortized
#   removeLargestK: log(N) amortized
#   removeSmallestK: log(N) amortized
#   shiftAll: 1
#   size: 1
#   smallestGtX: log(N)
#   smallestGteX: log(N)
#   build: 1
# @memory:
#   layout: none
#   node: key[1*N] cnt[1*N] size[1*N]
#   tags: none
#   other: children[2*N] height[1*N]
#   note: N = most distinct values present at once (removed nodes are reused). C++: each multiset owns its node pool; Python: parallel lists per tree

# Ordered multiset (online: any values, nothing known ahead): an AVL tree with one node per distinct value, so the
# height is <= 1.44 log2 N (each operation's exact cost is on its own line). Each node keeps its value, its copies, and
# totals over its subtree: copies. Nodes live in parallel lists (a node pool; node 0 is the empty tree) and removed
# nodes are reused.


class AVLMultiset:
    __slots__ = ("K", "C", "Z", "H", "L", "R", "free", "root", "newCount", "n", "mn", "mx", "off", "d")

    # O(1) -- an empty multiset
    def __init__(self):
        self.K, self.C, self.Z = [0], [0], [0]  # key, copies, copies below
        self.H, self.L, self.R = [0], [0], [0]  # height (empty tree 0), children
        self.free = []  # removed nodes, reused first
        self.off = 0  # every value v is stored as v - off: shiftAll only moves off
        self.root = self.n = self.d = 0

    def _new(self, x, c):
        if self.free:
            t = self.free.pop()
            self.K[t], self.C[t], self.L[t], self.R[t] = x, c, 0, 0
            return t
        self.K.append(x)
        self.C.append(c)
        self.Z.append(0)
        self.H.append(0)
        self.L.append(0)
        self.R.append(0)
        return len(self.K) - 1

    def _pull(self, t):
        l, r = self.L[t], self.R[t]
        self.Z[t] = self.Z[l] + self.Z[r] + self.C[t]
        hl, hr = self.H[l], self.H[r]
        self.H[t] = (hl if hl > hr else hr) + 1

    def _rotR(self, t):  # t's left child moves up
        L, R = self.L, self.R
        l = L[t]
        L[t], R[l] = R[l], t
        self._pull(t)
        self._pull(l)
        return l

    def _rotL(self, t):  # t's right child moves up
        L, R = self.L, self.R
        r = R[t]
        R[t], L[r] = L[r], t
        self._pull(t)
        self._pull(r)
        return r

    def _bal(self, t):  # pull t and restore |height(left) - height(right)| <= 1; returns the subtree's new root
        H, L, R = self.H, self.L, self.R
        self._pull(t)
        b = H[L[t]] - H[R[t]]
        if b > 1:
            if H[L[L[t]]] < H[R[L[t]]]:
                L[t] = self._rotL(L[t])
            return self._rotR(t)
        if b < -1:
            if H[R[R[t]]] < H[L[R[t]]]:
                R[t] = self._rotR(R[t])
            return self._rotL(t)
        return t

    def _popMin(self, t):  # (t without its smallest node, that node)
        if not self.L[t]:
            return self.R[t], t
        self.L[t], m = self._popMin(self.L[t])
        return self._bal(t), m

    def _ins(self, t, x, c):  # c copies of x into subtree t; returns its new root
        if not t:
            self.d += 1
            self.newCount = c
            t = self._new(x, c)
            self._pull(t)
            return t
        K = self.K
        if x < K[t]:
            self.L[t] = self._ins(self.L[t], x, c)
        elif x > K[t]:
            self.R[t] = self._ins(self.R[t], x, c)
        else:
            self.C[t] += c
            self.newCount = self.C[t]
            if not self.C[t]:  # x is gone: replace its node by the smallest node on its right
                self.d -= 1
                self.free.append(t)
                l, r = self.L[t], self.R[t]
                if not l or not r:
                    return l or r
                r, m = self._popMin(r)
                self.L[m], self.R[m] = l, r
                return self._bal(m)
        return self._bal(t)

    def _insert(self, x, c):
        self.root = self._ins(self.root, x, c)
        return self.newCount  # (x's new count)

    def _lt(self, x):  # copies of values < x
        K, C, Z, L, R = self.K, self.C, self.Z, self.L, self.R
        t, res = self.root, 0
        while t:
            if K[t] < x:
                res += Z[L[t]] + C[t]
                t = R[t]
            else:
                t = L[t]
        return res

    def _le(self, x):  # copies of values <= x
        K, C, Z, L, R = self.K, self.C, self.Z, self.L, self.R
        t, res = self.root, 0
        while t:
            if x < K[t]:
                t = L[t]
            else:
                res += Z[L[t]] + C[t]
                t = R[t]
        return res

    def _countOf(self, x):
        K, L, R = self.K, self.L, self.R
        t = self.root
        while t and K[t] != x:
            t = L[t] if x < K[t] else R[t]
        return self.C[t]

    def _kth(self, k):
        K, C, Z, L, R = self.K, self.C, self.Z, self.L, self.R
        t = self.root
        while True:
            zl = Z[L[t]]
            if k <= zl:
                t = L[t]
            elif k <= zl + C[t]:
                return K[t]
            else:
                k -= zl + C[t]
                t = R[t]

    def _kthInfo(self, k):  # (k-th smallest, copies before it, its copies)
        K, C, Z, L, R = self.K, self.C, self.Z, self.L, self.R
        t, before = self.root, 0
        while True:
            l = L[t]
            zl = before + Z[l]
            if k <= zl:
                t = l
            elif k <= zl + C[t]:
                return K[t], zl, C[t]
            else:
                before = zl + C[t]
                t = R[t]


    def _add(self, x, c):  # c copies of x (c < 0 removes); keeps min / max current
        self.n += c
        f = self._insert(x, c)  # x's new count
        n = self.n
        if c > 0:
            if n == c:  # the set was empty
                self.mn = self.mx = x
                return
            if x < self.mn:
                self.mn = x
            if x > self.mx:
                self.mx = x
        else:
            if not n:
                return
            if not f:  # x is gone: it may have been the min / max
                if x == self.mn:
                    self.mn = self._kth(1)
                if x == self.mx:
                    self.mx = self._kth(n)

    def _resetCached(self):  # nothing counted: as newly built
        self.n = self.d = 0
        self.off = 0

    def _clearData(self):  # fresh node lists (the old ones are freed in bulk)
        self.K = [0]
        self.C = [0]
        self.Z = [0]
        self.H = [0]
        self.L = [0]
        self.R = [0]
        self.free = []
        self.root = 0

    # O(logN) -- add one copy of x
    def add(self, x):
        x -= self.off
        self._add(x, 1)

    # O(logN) -- add cnt copies of val (nothing if cnt <= 0)
    def addCount(self, val, cnt):
        val -= self.off
        if cnt > 0:
            self._add(val, cnt)

    # O(1 amortized) -- remove everything (fine on an empty set): afterwards it is as if newly built (same constructor
    # arguments), so reuse it instead of building a new one
    def clear(self):
        self._clearData()
        self._resetCached()

    # O(logN) -- how many copies of x (0 if x isn't there, e.g. on an empty set)
    def count(self, x):
        x -= self.off
        return self._countOf(x)

    # O(1) -- how many distinct values (0 if empty)
    def countDistinct(self):
        return self.d

    # O(logN) -- how many values > x (0 if there are none, e.g. on an empty set)
    def countGtX(self, x):
        x -= self.off
        return self.n - self._le(x)

    # O(logN) -- how many values >= x (0 if there are none, e.g. on an empty set)
    def countGteX(self, x):
        x -= self.off
        return self.n - self._lt(x)

    # O(logN) -- how many values v with lo <= v <= hi (0 if lo > hi)
    def countInValRange(self, lo, hi):
        lo -= self.off
        hi -= self.off
        return self._le(hi) - self._lt(lo) if lo <= hi else 0

    # O(logN) -- how many values < x (0 if there are none, e.g. on an empty set)
    def countLtX(self, x):
        x -= self.off
        return self._lt(x)

    # O(logN) -- how many values <= x (0 if there are none, e.g. on an empty set)
    def countLteX(self, x):
        x -= self.off
        return self._le(x)

    # O(logN) -- 0-indexed position of the first copy of x in sorted order (= how many values < x); -1 if x is not in
    # the set
    def firstIndex(self, x):
        x -= self.off
        return self._lt(x) if self._countOf(x) else -1

    # O(logN) -- the value at sorted position i, 0-indexed: kth(0) is the smallest, kth(1) the 2nd smallest,
    # kth(size - 1) the largest (copies count: in {2, 2, 5}, kth(1) is 2); raises IndexError unless 0 <= i < size
    def kth(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"kth: needs 0 <= i < size, got i = {i}, size = {self.n}")
        return self._kth(i + 1) + self.off

    # O(logN) -- largest value < x; None if there is none
    def largestLtX(self, x):
        x -= self.off
        c = self._lt(x)
        return self._kth(c) + self.off if c else None

    # O(logN) -- largest value <= x; None if there is none
    def largestLteX(self, x):
        x -= self.off
        c = self._le(x)
        return self._kth(c) + self.off if c else None

    # O(logN) -- 0-indexed position of the last copy of x in sorted order (= how many values <= x, minus 1); -1 if x is
    # not in the set
    def lastIndex(self, x):
        x -= self.off
        return self._le(x) - 1 if self._countOf(x) else -1

    # O(1) -- largest value; raises IndexError if empty
    def max(self):
        if not self.n:
            raise IndexError("max: the set is empty")
        return self.mx + self.off

    # O(logN) -- upper median: the (floor(size/2) + 1)-th smallest value; raises IndexError if empty
    def medianHigh(self):
        if not self.n:
            raise IndexError("medianHigh: the set is empty")
        return self._kth((self.n >> 1) + 1) + self.off

    # O(logN) -- lower median: the ceil(size/2)-th smallest value; raises IndexError if empty
    def medianLow(self):
        if not self.n:
            raise IndexError("medianLow: the set is empty")
        return self._kth((self.n + 1) >> 1) + self.off

    # O(1) -- smallest value; raises IndexError if empty
    def min(self):
        if not self.n:
            raise IndexError("min: the set is empty")
        return self.mn + self.off

    # O(logN) -- remove and return the value at sorted position i, 0-indexed: pop(0) removes the smallest (= popMin()),
    # pop(size - 1) the largest (copies count); raises IndexError unless 0 <= i < size
    def pop(self, i):
        if not 0 <= i < self.n:
            raise IndexError(f"pop: needs 0 <= i < size, got i = {i}, size = {self.n}")
        v = self._kth(i + 1)
        self._add(v, -1)
        return v + self.off

    # O(logN) -- remove and return the largest value; raises IndexError if empty
    def popMax(self):
        if not self.n:
            raise IndexError("popMax: the set is empty")
        v = self.mx
        self._add(v, -1)
        return v + self.off

    # O(logN) -- remove and return the smallest value; raises IndexError if empty
    def popMin(self):
        if not self.n:
            raise IndexError("popMin: the set is empty")
        v = self.mn
        self._add(v, -1)
        return v + self.off

    # O(logN) -- remove one copy of x if present; returns how many were removed (0 or 1: 0 if x isn't there, e.g. on an
    # empty set)
    def remove(self, x):
        x -= self.off
        if not self._countOf(x):
            return 0
        self._add(x, -1)
        return 1

    # O(logN) -- remove every copy of val; returns how many were removed (0 if val isn't there, e.g. on an empty set)
    def removeAll(self, val):
        val -= self.off
        k = self._countOf(val)
        if k:
            self._add(val, -k)
        return k

    # O(logN) -- remove min(cnt, count(val)) copies of val; returns how many were removed (0 if val isn't there, e.g. on
    # an empty set)
    def removeCount(self, val, cnt):
        val -= self.off
        k = min(cnt, self._countOf(val))
        if k <= 0:
            return 0
        self._add(val, -k)
        return k

    # O(logN amortized) -- remove every value v with lo <= v <= hi; returns how many copies were removed (0 if lo > hi)
    def removeInValRange(self, lo, hi):
        lo -= self.off
        hi -= self.off
        if lo > hi:
            return 0
        removed = 0
        while self.n:  # the smallest value >= lo, while it is <= hi: drop all its copies
            c = self._lt(lo)
            if c == self.n:
                break
            v = self._kth(c + 1)
            if v > hi:
                break
            k = self._countOf(v)
            self._add(v, -k)
            removed += k
        return removed

    # O(logN amortized) -- remove the k largest values; k is a COUNT and copies count (a value with 5 copies is 5 of the
    # k): k <= 0 removes nothing, k >= size removes everything; returns how many copies were removed, min(k, size)
    def removeLargestK(self, k):
        removed = 0
        while self.n and removed < k:  # the largest value: drop its copies, or only as many as are still to go
            v = self.mx
            c = min(self._countOf(v), k - removed)
            self._add(v, -c)
            removed += c
        return removed

    # O(logN amortized) -- remove the k smallest values; k is a COUNT and copies count (a value with 5 copies is 5 of
    # the k): k <= 0 removes nothing, k >= size removes everything; returns how many copies were removed, min(k, size)
    def removeSmallestK(self, k):
        removed = 0
        while self.n and removed < k:  # the smallest value: drop its copies, or only as many as are still to go
            v = self.mn
            c = min(self._countOf(v), k - removed)
            self._add(v, -c)
            removed += c
        return removed

    # O(1) -- add d to every value (d may be negative; nothing happens on an empty set)
    def shiftAll(self, d):
        self.off += d

    # O(1) -- how many values (copies count; 0 if empty)
    def size(self):
        return self.n

    # O(1) -- same as size()
    def __len__(self):
        return self.n

    # O(logN) -- smallest value > x; None if there is none
    def smallestGtX(self, x):
        x -= self.off
        c = self._le(x)
        return self._kth(c + 1) + self.off if c < self.n else None

    # O(logN) -- smallest value >= x; None if there is none
    def smallestGteX(self, x):
        x -= self.off
        c = self._lt(x)
        return self._kth(c + 1) + self.off if c < self.n else None

# ======================================================================================================================================================================================================
def solve(N, M, A, B):
    debug('===============')
    debug(f'{A=}')
    debug(f'{B=}')
    res = 0
    ms1 = AVLMultiset()
    ms2 = AVLMultiset()
    for v in A:
        ms1.add(v)
    for v in B:
        ms2.add(v)

    
    while ms1.size() and ms2.size():
        debug('-----')
        mn1 = ms1.min()
        mx1 = ms1.max()

        mn2 = ms2.min()
        mx2 = ms2.max()

        s1 = ms1.size()
        s2 = ms2.size()

        # # add mx1
        # first = mx1 - ((s1 - 1) * mx1) + (s2 * mx1)
        # # add mx2
        # second = mx2 - ((s2 - 1) * mx2) + (s1 * mx2)
        # add mn1
        # third = mn1 - ((s1 - 1) * mn1) + (s2 * mn1)
        # add mn2
        # fourth = mn2 - ((s2 - 1) * mn2) + (s1 * mn2)

        FIRST = mx1
        SECOND = mx2

        # debug(f'{mn1=} {mx1=} {mn2=} {mx2=} {s1=} {s2=}')

        # debug(f'{first=} {second=} {third=} {fourth=}')
        # debug(f'{third=} {fourth=}')
        
        # MAX = max(first, second, third, fourth)
        # MAX = max(third, fourth)
        # MAX = max(first, second)
        # debug(f'{first=} {second=}')
        MAX = max(FIRST, SECOND)
        MIN = min(FIRST, SECOND)
        if MIN < 0:
            print(f'one has only negs, breaking')
            break

        if FIRST == MAX:
            res += FIRST
            ms1.remove(FIRST)
            ms1.shiftAll(-FIRST)
            ms2.shiftAll(FIRST)
        else:
            res += SECOND
            ms2.remove(SECOND)
            ms2.shiftAll(-SECOND)
            ms1.shiftAll(SECOND)
        
        print(f'res now: {res}')
        # if first == MAX:
        #     res += mx1
        #     ms1.remove(mx1)
        #     ms1.shiftAll(-mx1)
        #     ms2.shiftAll(mx1)
        # elif second == MAX:
        #     res += mx2
        #     ms2.remove(mx2)
        #     ms2.shiftAll(-mx2)
        #     ms1.shiftAll(mx2)
        # if third == MAX:
        #     res += mn1
        #     ms1.remove(mn1)
        #     ms1.shiftAll(-mn1)
        #     ms2.shiftAll(mn1)
        # else:
        #     res += mn2
        #     ms2.remove(mn2)
        #     ms2.shiftAll(-mn2)
        #     ms1.shiftAll(mn2)
    
    print(f'done initial loop, res at: {res}')
    MS1 = []
    while ms1.size():
        MS1.append(ms1.popMin())
    MS2 = []
    while ms2.size():
        MS2.append(ms2.popMin())
    
    print(f'{MS1=} {MS2=}')

    for v in MS1:
        ms1.add(v)
    for v in MS2:
        ms2.add(v)

    while ms1.size():
        small = ms1.min()
        ms1.remove(small)
        res += small
        ms1.shiftAll(-small)

    while ms2.size():
        small = ms2.min()
        ms2.remove(small)
        res += small
        ms2.shiftAll(-small)
    
    return res

    

t = II()
for _ in range(t):
    # get inputs here
    N, M = MII()
    A = LII()
    B = LII()
    ans = solve(N, M, A, B)
    print(ans)