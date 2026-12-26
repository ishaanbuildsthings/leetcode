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

DEBUG = False
debug = print if DEBUG else lambda *args, **kwargs: None

# ====================================================

# Template by https://github.com/ishaanbuildsthings
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/interactive/interactive.py

import sys

input = lambda: sys.stdin.readline().strip()

# ask(5) prints "? 5"
# ask(2, 7) prints "? 2 7"
# ask(True, 2.5) prints "? True 2.5"
# ask(*[4, 1, 2]) prints "? 4 1 2"
# WRONG: ask([4, 1, 2]) prints "? [4, 1, 2]"
def ask(*args):
    print('?', *args, flush=True)
    response = int(input())
    if not response or response == '-1':
        sys.exit(0)
    return response

# answer(6) prints "! 6"
def answer(*args):
    print('!', *args, flush=True)


# # example: guess hidden in 1...n, we get back 1 or 0
# def findHiddenNumber(n):
#     lo = 1
#     hi = n
#     while lo < hi:
#         mid = (lo + hi + 1) // 2
#         if ask(mid):
#             lo = mid
#         else:
#             hi = mid - 1
#     return lo


# ========================

# tot = 0
# MX = 5000
# for v in range(MX // 2, MX + 1):
#     top = MX / 2
#     bottom = MX - v + 1
#     tot += top / bottom

# print(tot)

n = II()

defWrong = set()
ops = 0

while True:
    debug('==============')
    if len(defWrong) == n - 1:
        break
    unpicked = []
    for i in range(1, n + 1):
        if i in defWrong:
            continue
        unpicked.append(i)
    random.shuffle(unpicked)
    debug(f'{unpicked=}')

    for i in range(0, len(unpicked), 2):
        if i + 1 >= len(unpicked):
            break
        i1 = unpicked[i]
        i2 = unpicked[i+1]
        ops += 1
        result = ask(i1, i2)
        if not result:
            defWrong.add(i1)
            defWrong.add(i2)
    
    debug(f'def wrong: {defWrong}')
    if defWrong:
        break

debug(f'final def wrong: {defWrong}')
maybeRight = []
for v in range(1, n + 1):
    if v not in defWrong:
        maybeRight.append(v)

debug(f'{maybeRight=}')

remainOps = 2 * n - ops
wrongArr = list(defWrong)

while maybeRight:
    lst = maybeRight[-1]
    if not remainOps:
        break
    ridx = random.randint(0, len(wrongArr) - 1)
    remainOps -= 1
    if ask(lst, wrongArr[ridx]):
        continue
    maybeRight.pop()

answer(maybeRight[-1])


# import math
# # MX = 10 # 2.25
# # MX = 10000 # 2.000200040008002

# fail = 0
# for v1 in range(1, MX + 1):
#     for v2 in range(v1 + 1, MX + 1):
#         if v1 + v2 <= MX:
#             fail += 1

# print(fail)

# pairs = math.comb(MX, 2)

# # PAIRS = 499500
# # FAIL = 249500

# print(pairs / fail)

