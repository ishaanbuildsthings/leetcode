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



class FastSetMultiset:
    __slots__ = ("lo", "hi", "u", "seg", "cnt", "n", "mn", "mx", "d")

    # O(U) -- lo, hi: every value added lies in [lo, hi] (any integers, negative is fine); U = hi - lo + 1
    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi
        u = self.u = hi - lo + 1
        self.cnt = [0] * u  # copies of lo + i
        self.seg = []  # seg[h][w] = 64 bits, one per word of level h - 1 (level 0: one per value)
        width = max(u, 1)
        while True:
            words = (width + 63) >> 6
            self.seg.append([0] * words)
            if words == 1:
                break
            width = words
        self.n = self.d = 0

    def _insert(self, x, c):
        i = x - self.lo  # x must lie in [lo, hi]
        old = self.cnt[i]
        new = self.cnt[i] = old + c
        if not old:  # first copy: set its bit on every level
            self.d += 1
            for level in self.seg:
                level[i >> 6] |= 1 << (i & 63)
                i >>= 6
        elif not new:  # last copy: clear bits upward while the word empties
            self.d -= 1
            for level in self.seg:
                j = i >> 6
                w = level[j] & ~(1 << (i & 63))
                level[j] = w
                if w:
                    break
                i = j
        return new

    def _countOf(self, x):
        return self.cnt[x - self.lo] if self.lo <= x <= self.hi else 0

    def _next(self, i):  # smallest present slot >= i, or -1
        if i < 0:
            i = 0
        if i >= self.u:
            return -1
        seg = self.seg
        for h in range(len(seg)):
            idx = i >> 6
            if idx >= len(seg[h]):
                break
            v = seg[h][idx] >> (i & 63)
            if v:
                i += (v & -v).bit_length() - 1
                for g in range(h - 1, -1, -1):
                    w = seg[g][i]
                    i = (i << 6) + (w & -w).bit_length() - 1
                return i
            i = idx + 1
        return -1

    def _prev(self, i):  # largest present slot <= i, or -1
        if i >= self.u:
            i = self.u - 1
        if i < 0:
            return -1
        seg = self.seg
        for h in range(len(seg)):
            idx = i >> 6
            v = seg[h][idx] & ((1 << ((i & 63) + 1)) - 1)
            if v:
                i = (idx << 6) + v.bit_length() - 1
                for g in range(h - 1, -1, -1):
                    i = (i << 6) + seg[g][i].bit_length() - 1
                return i
            if not idx:
                return -1
            i = idx - 1
        return -1

    def _kth(self, k):  # only the min (k = 1) or the max (k = n), for _add: the trie has no ranks
        return self.lo + (self._next(0) if k == 1 else self._prev(self.u - 1))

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

    def _clearData(self):
        # zero only the trie words in use (walking down from the top through set bits), and the counts of the values
        # present
        seg, cnt = self.seg, self.cnt
        stack = [(len(seg) - 1, 0)]
        while stack:
            h, w = stack.pop()
            bits = seg[h][w]
            if not bits:
                continue
            seg[h][w] = 0
            base = w << 6
            while bits:
                b = (bits & -bits).bit_length() - 1
                bits &= bits - 1
                if h:
                    stack.append((h - 1, base + b))
                else:
                    cnt[base + b] = 0

    # O(log64(U)) -- add one copy of x
    def add(self, x):
        self._add(x, 1)

    # O(log64(U)) -- add cnt copies of val (nothing if cnt <= 0)
    def addCount(self, val, cnt):
        if cnt > 0:
            self._add(val, cnt)

    # O(1 amortized) -- remove everything (fine on an empty set): afterwards it is as if newly built (same constructor
    # arguments), so reuse it instead of building a new one
    def clear(self):
        self._clearData()
        self._resetCached()

    # O(1) -- how many copies of x (0 if x isn't there, e.g. on an empty set)
    def count(self, x):
        return self._countOf(x)

    # O(1) -- how many distinct values (0 if empty)
    def countDistinct(self):
        return self.d

    # O(log64(U)) -- largest value < x; None if there is none
    def largestLtX(self, x):
        i = self._prev(x - self.lo - 1)
        return None if i < 0 else self.lo + i

    # O(log64(U)) -- largest value <= x; None if there is none
    def largestLteX(self, x):
        i = self._prev(x - self.lo)
        return None if i < 0 else self.lo + i

    # O(1) -- largest value; raises IndexError if empty
    def max(self):
        if not self.n:
            raise IndexError("max: the set is empty")
        return self.mx

    # O(1) -- smallest value; raises IndexError if empty
    def min(self):
        if not self.n:
            raise IndexError("min: the set is empty")
        return self.mn

    # O(log64(U)) -- remove and return the largest value; raises IndexError if empty
    def popMax(self):
        if not self.n:
            raise IndexError("popMax: the set is empty")
        v = self.mx
        self._add(v, -1)
        return v

    # O(log64(U)) -- remove and return the smallest value; raises IndexError if empty
    def popMin(self):
        if not self.n:
            raise IndexError("popMin: the set is empty")
        v = self.mn
        self._add(v, -1)
        return v

    # O(log64(U)) -- remove one copy of x if present; returns how many were removed (0 or 1: 0 if x isn't there, e.g. on
    # an empty set)
    def remove(self, x):
        if not self._countOf(x):
            return 0
        self._add(x, -1)
        return 1

    # O(log64(U)) -- remove every copy of val; returns how many were removed (0 if val isn't there, e.g. on an empty
    # set)
    def removeAll(self, val):
        k = self.count(val)
        if k:
            self._add(val, -k)
        return k

    # O(log64(U)) -- remove min(cnt, count(val)) copies of val; returns how many were removed (0 if val isn't there,
    # e.g. on an empty set)
    def removeCount(self, val, cnt):
        k = min(cnt, self.count(val))
        if k <= 0:
            return 0
        self._add(val, -k)
        return k

    # O(log64(U) amortized) -- remove every value v with lo <= v <= hi; returns how many copies were removed
    # (0 if lo > hi)
    def removeInValRange(self, lo, hi):
        if lo > hi:
            return 0
        removed = 0
        i = self._next(lo - self.lo)
        while i >= 0 and self.lo + i <= hi:  # each present value in [lo, hi]: drop all its copies
            k = self.cnt[i]
            self._add(self.lo + i, -k)
            removed += k
            i = self._next(i + 1)
        return removed

    # O(1) -- how many values (copies count; 0 if empty)
    def size(self):
        return self.n

    # O(1) -- same as size()
    def __len__(self):
        return self.n

    # O(log64(U)) -- smallest value > x; None if there is none
    def smallestGtX(self, x):
        i = self._next(x - self.lo + 1)
        return None if i < 0 else self.lo + i

    # O(log64(U)) -- smallest value >= x; None if there is none
    def smallestGteX(self, x):
        i = self._next(x - self.lo)
        return None if i < 0 else self.lo + i



def solve2(N, K, A):
    res = A[0]
    # debug(f'{N=}')
    ms = FastSetMultiset(0, N)

    # expireAtTime = [0] * N
    if K < N:
        # expireAtTime[K] = A[0]
        ms.addCount(K, A[0])
    
    # debug(f'{expireAtTime=}')
    
    
    for i in range(1, N):
        # debug('----')
        # debug(f'{i=}')
        # debug(f'res is: {res}')
        v = A[i]
        pv = A[i-1]
        if v < pv:
            diff = pv - v
            # "use up" the smallest expiring ones
            while True:
                if not ms:
                    break
                if diff == 0:
                    break
                mn = ms.min()
                c = ms.count(mn)
                used = min(c, diff)
                ms.removeCount(mn, used)
                diff -= used
        
        expireHere = ms.count(i)
        ms.removeAll(i)

        # debug(f'expirinig here: {expireAtTime[i]}')
        reachHere = min(pv, v) - expireHere
        # debug(f'reach here: {reachHere}')
        if reachHere >= v:
            # debug(f'reach is enough no ops needed')
            continue
        remain = v - reachHere
        # debug(f'{remain=}')
        res += remain
        if i + K < N:
            ms.addCount(i + K, remain)
    
    # print(res)
    return res



N, K = MII()
A = LII()
print(solve2(N,K,A))



# from random import randint, choice, sample, shuffle


# # one random test. Use it like:
# #     N, K, A = gen_test()
# #     print(solve(N, K, A))
# def gen_test():
#     N = randint(1, 5)
#     K = randint(1, N)
#     A = [randint(0, 5) for _ in range(N)]
#     return N, K, A

# for tc in range(10):
#     N, K, A = gen_test()
#     a1 = solve(N, K, A)
#     a2 = solve2(N, K, A)
#     if a1 != a2:
#         print('-----')
#         print(f'{a1=} {a2=}')
#         print(f'{N=} {K=} {A=}')
