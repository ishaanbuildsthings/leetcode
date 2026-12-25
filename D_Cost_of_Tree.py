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

useDeepDp = True
# @cache
# def dp(i, j):
#     if i == n or j == m:
#         return 0
#     return max(dp(i + 1, j), dp(i, j + 1))
#
# DP CAN RUN MORE THAN ONCE PER STATE, so only returning values is ok
# side effects in plain dfs (seen set, visit order, backtracking, entry/exit times) does not work

if useDeepDp:
    # Deep top-down DP. Time: O(states + transitions), Space: O(states)
    DP_LIMIT = 200
    DP_HALF = DP_LIMIT // 2
    dpDepth = 0
    dpMiddle = None

    class TooDeep(BaseException):
        pass

    def dpDrive(func, args):
        """Fully solves func(*args), restarting from deeper states when needed."""
        global dpDepth
        stack = [(func, args)]
        active = {(func, args)}
        try:
            while stack:
                dpDepth = 1
                func, args = stack[-1]
                try:
                    func(*args)
                    active.discard(stack.pop())
                except (TooDeep, RecursionError):
                    if dpDepth <= DP_HALF:
                        raise
                    if dpMiddle in active:
                        raise RecursionError("dp state depends on itself") from None
                    stack.append(dpMiddle)
                    active.add(dpMiddle)
        finally:
            dpDepth = 0

    def cache(f):
        """Memoizes f for any hashable positional args."""
        if dpDepth:
            raise RuntimeError("cached function created inside another one")
        memo = {}

        def wrapped(*args):
            global dpDepth, dpMiddle
            result = memo.get(args)
            if result is not None or args in memo:
                return result
            if dpDepth == 0:
                dpDrive(wrapped, args)
                return memo[args]
            if dpDepth == DP_HALF:
                dpMiddle = (wrapped, args)
            elif dpDepth == DP_LIMIT:
                raise TooDeep
            dpDepth += 1
            result = memo[args] = f(*args)
            dpDepth -= 1
            return result

        return wrapped

# ====================================================

useDeepDfs = True
# @deepDfs
# def go(node):
#     seen.add(node)
#     for neighbor in adjMap[node]:
#         if neighbor not in seen:
#             go(neighbor)
#     order.append(node)
#
# EACH CALL RUNS EXACTLY ONCE, so side effects are ok. Can use with DP if we add manual caching

if useDeepDfs:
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
                raise SyntaxError("deepDfs: line " + str(node.lineno) + " of the function: move " + self.name + "() into a plain for loop")
            return node

        visit_GeneratorExp = visit_Lambda = visit_FunctionDef = refuse

    def deepDfs(f):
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
# https://github.com/ishaanbuildsthings/leetcode/blob/main/templates/ultimate-template-tool/trees/edgeListToTree.py
# TEMPLATE BY ISHAAN AGRAWAL, github: ishaanbuildsthings
# edgeList = [[a, b], [c, d], ...]
# roots the tree at `root` (any node id) and returns `children`, sized to fit the largest label 0-indexed input ->
# children goes up to children[n-1]; 1-indexed -> up to children[n], children[0] empty and unused
def edgeListToTree(edgeList, root):
    size = max([root] + [max(a, b) for a, b in edgeList]) + 1
    edgeMap = [[] for _ in range(size)]
    for a, b in edgeList:
        edgeMap[a].append(b)
        edgeMap[b].append(a)
    children = [[] for _ in range(size)]
    parent = [-1] * size
    stack = [root]
    while stack:
        node = stack.pop()
        for adj in edgeMap[node]:
            if adj == parent[node]:
                continue
            parent[adj] = node
            children[node].append(adj)
            stack.append(adj)
    return children


def solve(n, A, edges):
    debug('========')
    edges2 = []
    for a, b in edges:
        edges2.append((a-1,b-1))
    edges = edges2
    debug(f'{n=}')
    debug(f'{A=}')
    debug(f'{edges=}')

    children = edgeListToTree(edges, 0)
    debug(children)

    @cache
    def sz(node):
        if not children[node]:
            return 1
        return 1 + sum(sz(child) for child in children[node])
    
    @cache
    def sumNodes(node):
        if not children[node]:
            return A[node]
        return A[node] + sum(sumNodes(child) for child in children[node])
    
    @cache
    def height(node):
        if not children[node]:
            return 0
        return 1 + max(height(child) for child in children[node])
    
    @cache
    def weightedSumToReach(node):
        if not children[node]:
            return 0
        belowSums = 0
        for child in children[node]:
            # debug(f'{child=}')
            belowSums += weightedSumToReach(child)
            belowSums += sumNodes(child)
            # debug(f'sum nodes: {sumNodes(child)}')
            # debug(f'{belowSums=}')
        return belowSums
    
    # debug(height(1))


    @cache
    def dp(node, swapPerformedInsideMySubtree):
        childs = children[node]
        C = len(childs)

        # debug(f'{childs=}')

        if not childs:
            return 0
        
        if not swapPerformedInsideMySubtree:
            return weightedSumToReach(node)
        
        if C == 1:
            return dp(childs[0], True) + sumNodes(childs[0])

        
        
        childsNoSwap = [dp(child, False) for child in childs]
        totNoSwap = sum(childsNoSwap)
        childSwaps = [dp(child, True) for child in childs]
        totSwap = sum(childSwaps)
        depths = [1 + height(child) for child in childs]
        pfMax = [-inf] * C
        suffMax = [-inf] * C
        mx = -inf
        for i, v in enumerate(depths):
            mx = fmax(mx, v)
            pfMax[i] = mx
        mx = -inf
        for i in range(C - 1, -1, -1):
            mx = fmax(mx, depths[i])
            suffMax[i] = mx
        
        debug(f'{depths=}')
        

        res = weightedSumToReach(node)

        childSumNodes = [sumNodes(child) for child in childs]
        totChildSumNodes = sum(childSumNodes)

        for i in range(C):
            # if this one has a swap inside it
            ntot = childSwaps[i] + totNoSwap - childsNoSwap[i] + totChildSumNodes
            res = fmax(res, ntot)
        
        # or I can swap two children themselves
        for i in range(C):
            # debug(f'{i=}')
            maxOutside = max(
                pfMax[i-1] if i else 0,
                suffMax[i+1] if i + 1 < C else 0
            )
            # debug(f'{maxOutside=}')
            # score is all no swaps except here, plus the added score we make
            score = totChildSumNodes - childSumNodes[i]
            score += totNoSwap - childsNoSwap[i]
            # debug(f'init score: {score}')
            childWeightedSum = weightedSumToReach(childs[i])
            score += sumNodes(childs[i]) * (maxOutside+1) + childWeightedSum
            res = fmax(res, score)

        return res

    res = []
    for node in range(n):
        best = fmax(
            dp(node, True),
            dp(node, False)
        )
        res.append(best)

    return res
    

t = II()
for _ in range(t):
    n = II()
    A = LII()
    edges = []
    for _ in range(n-1):
        a, b = MII()
        edges.append((a, b))
    
    answer = solve(n, A, edges)
    print(*answer)