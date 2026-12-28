// Shrinker for the test generator: a whole file that runs a solution on random tests until one fails and then makes
// that test as small as it can. The shrinker never looks at the test itself. Every random number the generator asks
// for is written down; the shrinker removes some or moves them closer to 0, and the generator rebuilds a test from
// what is left, so any mix of ingredients works.
//
// The file has three parts: what the user fills in, the machinery (never touched, folded on the page), and the run line.

import { cppCode, cppType, inputs, pythonCode, type Ingredient } from "./test-gen";

// how a wrong answer is noticed: compared with a brute force, or by a function that says if an answer is right
export type Judge = "brute" | "checker";

// fillIn: solve and brute / checker; gen: gen_test (folded on the page, but easy to open and edit)
// head: the start of fillIn before the stubs (includes, imports), so the page can run it with pasted code instead
export type ShrinkFile = { fillIn: string; head: string; gen: string; machinery: string; run: string };

const indent = (code: string) => code.split("\n").map((l) => (l ? "    " + l : l)).join("\n");
const banner = (comment: string, text: string) => `${comment} ${`==================== ${text} `.padEnd(76, "=")}`;
const FILL = "FILL THIS IN";
const HIDDEN = "COLLAPSE THIS: the shrinker, don't touch";
const RUN = "KEEP THIS LAST, below all your code";

// ---- Python ----

const PY_RAND = `class Rand:
    # Hands out every random number of a test and writes it down in drawn, so the shrinker
    # can edit the numbers and have gen_test rebuild a smaller test from them.
    #
    # Each line of gen_test that asks for numbers has its own cap: how far from the simplest
    # allowed number (the one closest to 0) it may go. That is what the search below grows.
    #
    # Edge cases: in about 1 in 4 tests (edgy), one or two lines of gen_test lean to an extreme, like
    # all values equal or a straight-line tree. What they draw is written down as usual, so replaying and
    # shrinking work the same. rand.no_edge_cases("sorted").numbers(...) turns some off for that one call.
    def __init__(self, replay=None, caps=None, focus=None, no_leaps=(), edgy=False):
        self.replay = replay  # the numbers to hand out, or None for new random ones
        self.edgy = edgy
        self.edges = {}  # (line, method) -> its edge case in this test, or None
        self.used = []  # (file, line, edge case) for each one used in this test
        self.same = {}  # (line, method) -> the value an "all equal" line repeats
        self.last_key = None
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

    # the edge case a call of gen_test gets in this test ("" or None for none). Calls from Rand's own
    # methods (tree asking distinct for labels, say) never get one
    def edge(self, method, choices, turned_off):
        if not self.edgy or self.replay is not None:
            return None
        caller = sys._getframe(2)
        if caller.f_locals.get("self") is self:
            return None
        key = self.last_key = (caller.f_lineno, method)
        if key not in self.edges:
            ok = [c for c in choices if c not in turned_off]
            name = random.choice(ok) if ok and len(self.used) < 2 and random.random() < 0.6 else None
            self.edges[key] = name
            if name:
                self.used.append((caller.f_code.co_filename, caller.f_lineno, name))
        return self.edges[key]

    # rand.no_edge_cases("sorted", "reversed").numbers(n, 1, 10): that call, without those edge cases
    def no_edge_cases(self, *names):
        rand = self
        class Without:
            def __getattr__(self, method):
                return functools.partial(getattr(rand, method), no_edge_cases=names)
        return Without()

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
    def number(self, lo, hi, no_edge_cases=()):
        edge = self.edge("number", ("smallest", "biggest"), no_edge_cases)
        lo, hi = self.near(lo, hi)
        if edge == "smallest":
            hi = lo
        elif edge == "biggest" or (self.focus and sys._getframe(1).f_lineno == self.focus and random.random() < 0.5):
            lo = hi  # (the focus tries the biggest one too, to see if it is too slow)
        return self.pick(lo, hi)

    # a number inside a list, or a weight: big ones never make the test longer
    def value(self, lo, hi, no_edge_cases=()):
        edge = self.edge("value", ("lowest", "highest", "all equal"), no_edge_cases)
        if edge == "lowest":
            return self.pick(lo, lo)
        if edge == "highest":
            return self.pick(hi, hi)
        key = self.last_key
        low, high = self.near(lo, hi, is_value=True)
        if edge == "all equal" and key in self.same:
            x = min(max(self.same[key], lo), hi)
            return self.pick(x, x)
        x = self.pick(low, high)
        if edge == "all equal":
            self.same[key] = x
        return x

    # count numbers from lo to hi; with sum_at_most / sum_at_least, their sum stays within those
    def numbers(self, count, lo, hi, sum_at_most=None, sum_at_least=None, no_edge_cases=()):
        sums = sum_at_most is not None or sum_at_least is not None
        edge = self.edge("numbers", ("all lowest", "all highest", "all equal") + (() if sums else ("sorted", "reversed")), no_edge_cases)
        low, high = self.near(lo, hi, is_value=True)
        if not sums and not edge:
            return [self.pick(low, high) for _ in range(count)]
        most = count * hi if sum_at_most is None else min(count * hi, sum_at_most)
        least = count * lo if sum_at_least is None else max(count * lo, sum_at_least)
        if least > most:
            raise ValueError(f"impossible test: {count} numbers from {lo} to {hi} can't fit the sum limits")
        start, out, total = len(self.drawn), [], 0
        for i in range(count):
            rest = count - 1 - i  # leaves room for the ones still to come: each is at least lo and at most hi
            a, b = max(lo, least - total - rest * hi), min(hi, most - total - rest * lo)
            if edge == "all lowest" or edge == "all highest":
                x = a if edge == "all lowest" else b
                out.append(self.pick(x, x))
            elif edge == "all equal" and out:
                x = min(max(out[0], a), b)
                out.append(self.pick(x, x))
            else:
                a = min(max(low, a), b)
                out.append(self.pick(a, max(a, min(high, b))))
            total += out[-1]
        if edge == "sorted" or edge == "reversed":
            out.sort(reverse=edge == "reversed")
            self.drawn[start:] = out
        return out

    def string(self, length, chars, no_edge_cases=()):
        if self.edge("string", ("one letter",), no_edge_cases) and length > 0:
            k = self.pick(0, len(chars) - 1)
            return chars[k] + "".join(chars[self.pick(k, k)] for _ in range(length - 1))
        return "".join(chars[self.pick(0, len(chars) - 1)] for _ in range(length))

    # count new numbers from lo to hi, none of them in used (a set, which gets them) and none twice. Each is
    # one entry of drawn. Replayed numbers that are taken move up to the next free one (after hi: from lo)
    def fresh(self, lo, hi, count, used):
        if count <= 0:
            return []
        if count > hi - lo + 1 - len(used):
            raise ValueError(f"impossible test: asked for {count} more different numbers from {lo} to {hi}")
        out = []
        if self.replay is None:
            if hi - lo + 1 < 2 * (count + len(used)) + 16:  # crowded: list the free ones and take random ones out
                pool = [x for x in range(lo, hi + 1) if x not in used]
                for _ in range(count):
                    i = random.randint(0, len(pool) - 1)
                    pool[i], pool[-1] = pool[-1], pool[i]
                    out.append(pool.pop())
                used.update(out)
            else:  # roomy: a random number, again if it is taken (rarely)
                while len(out) < count:
                    x = random.randint(lo, hi)
                    if x not in used:
                        used.add(x)
                        out.append(x)
            self.drawn += out
            return out
        jump = {}  # a taken number -> a later number to look at instead (none of the ones skipped are free)
        def next_free(x):
            path = []
            while x <= hi and x in used:
                path.append(x)
                x = jump.get(x, x + 1)
            for y in path:
                jump[y] = x
            return x
        for _ in range(count):
            at = len(self.drawn)
            x = next_free(min(max(self.replay[at] if at < len(self.replay) else 0, lo), hi))
            if x > hi:
                x = next_free(lo)
            used.add(x)
            out.append(x)
            self.drawn.append(x)
        return out

    def distinct(self, count, lo, hi, no_edge_cases=()):
        edge = self.edge("distinct", ("all lowest", "all highest", "sorted", "reversed"), no_edge_cases)
        if (edge == "all lowest" or edge == "all highest") and 0 < count <= hi - lo + 1:
            out = list(range(lo, lo + count) if edge == "all lowest" else range(hi - count + 1, hi + 1))
            random.shuffle(out)
            self.drawn += out
            return out
        start = len(self.drawn)
        lo, hi = self.near(lo, hi, is_value=True, at_least=count)
        out = self.fresh(lo, hi, count, set())
        if edge == "sorted" or edge == "reversed":
            out.sort(reverse=edge == "reversed")
            self.drawn[start:] = out
        return out

    # the parent of position i in label: any earlier one, or the one just before (a line) or the first (a star)
    def parent(self, i, edge):
        return self.pick(i - 1, i - 1) if edge == "line" else self.pick(0, 0) if edge == "star" else self.pick(0, i - 1)

    def tree(self, num_nodes, first_node, no_edge_cases=()):
        edge = self.edge("tree", ("line", "star"), no_edge_cases)
        label = self.distinct(num_nodes, first_node, first_node + num_nodes - 1)
        return [(label[self.parent(i, edge)], label[i]) for i in range(1, num_nodes)]

    # no loops or repeated edges, and following the edges as (from, to) never makes a cycle, unless directed
    # (then some edges point back). Pair number j * (j - 1) / 2 + i is nodes (i, j) with i < j
    def graph(self, num_nodes, num_edges, first_node, connected, directed=False, loops=False, repeats=False, no_edge_cases=()):
        edge = self.edge("graph", ("line", "star") if connected else (), no_edge_cases)  # the shape of its tree part
        label = self.distinct(num_nodes, first_node, first_node + num_nodes - 1)
        # each edge is one number for a pair of positions in label: a < b (a <= b with loops)
        k = 1 if loops else 0
        pairs = (num_nodes + k) * (num_nodes + k - 1) // 2
        if (num_edges > pairs and not repeats) or (pairs == 0 and num_edges > 0):
            raise ValueError(f"impossible test: {num_nodes} nodes can't have {num_edges} edges")
        used = []
        if connected:  # a random tree first
            used = [(i + k) * (i + k - 1) // 2 + self.parent(i, edge) for i in range(1, num_nodes)]
        if repeats:
            used += [self.pick(0, pairs - 1) for _ in range(num_edges - len(used))]
        else:
            used += self.fresh(0, pairs - 1, num_edges - len(used), set(used))
        edges = []
        for e in sorted(used):
            j = (1 + math.isqrt(1 + 8 * e)) // 2
            a, b = label[e - j * (j - 1) // 2], label[j - k]
            edges.append((b, a) if directed and self.pick(0, 1) else (a, b))
        return edges`;

// Rand's methods that only some tests need
const PY_RAND_EXTRA: Record<string, string> = {
  strings: `
    # count strings, each shortest to longest long; with total_length_at_most / _at_least, their total length stays within those
    def strings(self, count, shortest, longest, chars, total_length_at_most=None, total_length_at_least=None):
        most = count * longest if total_length_at_most is None else min(count * longest, total_length_at_most)
        least = count * shortest if total_length_at_least is None else max(count * shortest, total_length_at_least)
        if least > most:
            raise ValueError(f"impossible test: {count} strings of length {shortest} to {longest} can't fit the total length limits")
        out, total = [], 0
        for i in range(count):
            rest = count - 1 - i  # leaves room for the ones still to come
            out.append(self.string(self.number(max(shortest, least - total - rest * longest), min(longest, most - total - rest * shortest)), chars))
            total += len(out[-1])
        return out`,
  palindrome: `
    def palindrome(self, length, chars):
        half = self.string((length + 1) // 2, chars)
        return half + half[::-1][length % 2:]`,
  brackets: `
    # balanced brackets, like "(()[])"; pairs is "()" or "()[]{}". An odd length is one shorter
    def brackets(self, length, pairs):
        length -= length % 2
        out, closers = [], []
        for i in range(length):
            if closers and (len(closers) == length - i or self.pick(0, 1) == 0):
                out.append(closers.pop())
            else:
                k = self.pick(0, len(pairs) // 2 - 1) if len(pairs) > 2 else 0
                out.append(pairs[2 * k])
                closers.append(pairs[2 * k + 1])
        return "".join(out)`,
  unique: `
    # count different values made by make(); a test where it keeps making repeats is skipped
    def unique(self, count, make):
        out, seen = [], set()
        for _ in range(2 * count + 20):
            if len(out) == count:
                break
            x = make()
            if repr(x) not in seen:
                seen.add(repr(x))
                out.append(x)
        if len(out) < count:
            raise ValueError("too many repeats")
        return out`,
};

const PY_SHRINK_TOP = `class TooSlow(Exception):
    pass

# what went wrong, plus its kind ("solve's answer is too small", "solve crashed (ValueError)", ...), so different
# failures can be told apart
class Why(str):
    def __new__(cls, text, kind):
        why = super().__new__(cls, text)
        why.kind = kind
        return why

LEETCODEdef find_smallest_failure(solve, JUDGE, gen_test, max_seconds=10, failures=1):
    # the test this makes, or None if its numbers can't make one
    def build(rand):
        try:
            return gen_test(rand)
        except ValueError:
            return None

    # runs one test: "ok", "wrong" or "crashed" (JUDGE did), and what to print about it. solve and JUDGE
    # each get their own copy, made again from the test's numbers
    def judge_test(numbers, solved):
        try:
            answer = solve(*build(Rand(numbers)))
        except Exception as error:
            return "wrong", f"solve crashed: {error!r}", f"solve crashed ({type(error).__name__})"
        solved()
        try:
`;

const PY_JUDGE: Record<Judge, string> = {
  brute: `            expected = brute(*build(Rand(numbers)))
        except Exception as error:
            return "crashed", f"{error!r}", None
        numeric = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (answer, expected))
        kind = f"solve's answer is too {'big' if answer > expected else 'small'}" if numeric and answer != expected else "solve's answer is wrong"
        return "ok" if answer == expected else "wrong", f"solve returned: {answer!r}\\nbrute returned: {expected!r}", kind
`,
  checker: `            right = checker(*build(Rand(numbers)))
        except Exception as error:
            return "crashed", f"{error!r}, solve returned {answer!r}", None
        return "ok" if right else "wrong", f"solve returned: {answer!r}\\nchecker says that is wrong", "solve's answer is wrong"
`,
};

// LeetCode mode: solve is the class Solution; each test calls its method on a fresh Solution()
const PY_LEETCODE = `# a LeetCode class Solution: each test calls its method on a fresh Solution(), so nothing carries over.
# If it has more than one method, it's the first one that takes as many inputs as gen_test returns
def leetcode_method(cls, count):
    methods = [name for name, f in vars(cls).items() if callable(f) and not name.startswith("_")]
    if not methods:
        raise TypeError("class Solution has no method to test")
    fits = [name for name in methods if len(signature(getattr(cls(), name)).parameters) == count]
    name = (fits or methods)[0]
    if len(methods) > 1:
        print(f"testing Solution().{name}")

    def solve(*args):
        return getattr(cls(), name)(*args)
    solve.__name__ = name
    solve.__signature__ = signature(getattr(cls(), name))
    return solve

`;
const PY_LEETCODE_WRAP = `    if isinstance(solve, type):
        solve = leetcode_method(solve, len(values))
`;

const PY_SHRINK_REST = `
    # Your code runs in a second process. If it takes too long, that process is thrown away and a clean
    # one takes over, so an endless loop can't hang this and a half-finished run can't break the next one.
    # (Windows can't do this: there it all runs in this process, with no time limits.)
    patience = 0.5  # seconds JUDGE gets for one test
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
            signal.signal(signal.SIGALRM, signal.SIG_DFL)
            while True:
                numbers = theirs.recv()
                signal.alarm(4)  # if the main program gets killed, this one ends by itself too
                result = judge_test(numbers, lambda: theirs.send("solved"))
                signal.alarm(0)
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

    # None if solve is right on the test these numbers make, otherwise what went wrong. TooSlow if JUDGE
    # runs out of patience
    def problem(numbers, show_prints=False):
        if not hasattr(os, "fork"):
            verdict, text, kind = judge_test(numbers, lambda: None)
        else:
            if show_prints:
                stop_helper()
            if not helper:
                start_helper(show_prints)
            pipe = helper[1]
            result = None
            try:
                pipe.send(numbers)
                if not pipe.poll(2):
                    stop_helper()
                    return Why("solve took over 2 seconds", "solve took over 2 seconds")
                result = pipe.recv()
                if result == "solved":
                    if not pipe.poll(patience):
                        stop_helper()
                        raise TooSlow
                    result = pipe.recv()
            except (EOFError, ConnectionError):
                stop_helper()
                if result == "solved":
                    raise TooSlow from None  # JUDGE ran out of memory
                return Why("solve ended the program (out of memory, exit(), ...)", "solve ended the program")
            verdict, text, kind = result
        if verdict == "crashed":
            stop_helper()
            raise RuntimeError(f"JUDGE crashed on this test: {build(Rand(numbers))}: {text}")
        return Why(text, kind) if verdict == "wrong" else None

    # fewer numbers is simpler, then numbers closer to 0
    def size(numbers):
        return len(numbers), [(abs(x), x < 0) for x in numbers]

    # the values gen_test makes must fit the inputs of both functions (from the simplest test, or a random
    # one if gen_test rejects that)
    values, cap = build(Rand([])), 1
    while values is None and cap < 1 << 64:
        for _ in range(20):
            values = build(Rand(None, defaultdict(lambda: cap)))
            if values is not None:
                break
        cap *= 4
    if values is None:
        print("gen_test rejected every test it made (it always raised ValueError): check the rules in gen_test")
        return None
LEETCODE_WRAP    for f, given in (solve, values), (JUDGE, values):
        try:
            signature(f).bind(*given)
        except TypeError:
            raise TypeError(f"{f.__name__}{signature(f)} was given {len(given)} values. gen_test must return one value per input, in the same order") from None

    # only for printing
    def input_names():
        names = list(signature(solve).parameters)
        return names if len(names) == len(values) else [f"input {i}" for i in range(1, len(values) + 1)]

    # Starts with every line of gen_test tiny. They take turns growing a little. If growing one makes
    # JUDGE too slow, that one stays where it was and the others go on. Then it mixes all sizes up to those.
    # wanted: which failures count (later searches want a new kind); seconds: how long to look
    def search(report=True, wanted=lambda why, numbers: True, seconds=max_seconds):
        start = monotonic()
        caps, stuck, no_leaps, cut = defaultdict(lambda: 1), set(), set(), set()
        tests, reached, edge_count = 0, [0] * len(values), defaultdict(int)

        # up to count random tests: a failing one, "slow" or None
        def batch(focus, count, seconds):
            nonlocal tests
            batch_start = monotonic()
            for _ in range(count):
                if monotonic() - batch_start > seconds:
                    break
                rand = Rand(None, caps, focus, no_leaps, edgy=random.random() < 0.25)
                test = build(rand)
                cut.update(rand.cut)
                if test is None:
                    continue
                try:
                    why = problem(rand.drawn)
                except TooSlow:
                    if rand.used:  # an edge case (big values, a long line) was too slow: not the sizes' fault
                        continue
                    if not rand.leaped:
                        return "slow"
                    no_leaps.update(rand.leaped)  # may be the big values, so those stay small from now on
                    continue
                if why and wanted(why, rand.drawn):
                    return rand.drawn, test, rand.used, why
                tests += 1
                for _, _, name in rand.used:
                    edge_count[name] += 1
                for i, x in enumerate(test):
                    reached[i] = max(reached[i], len(x) if hasattr(x, "__len__") else x)
            return None

        found = batch(None, 300, 1)
        while found is None and monotonic() - start < seconds / 2:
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
                if found or monotonic() - start > seconds / 2:
                    break
        while found is None and monotonic() - start < seconds:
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
        if not report:
            return None
        if not tests:
            print("no test could be made and finished: check the limits in gen_test, and that JUDGE is fast on tiny tests")
            return None
        print(f"no failing test found in {tests} tests. Biggest ones tried:")
        for name, value, most in zip(input_names(), values, reached):
            print(f"  {name}: {'length ' if hasattr(value, '__len__') else ''}up to {most}")
        if edge_count:
            print("Edge cases among them: " + ", ".join(f"{name} x{n}" for name, n in sorted(edge_count.items(), key=lambda e: -e[1])))
        return None

    # shrinks one failing test: returns the smallest one it reaches, and its numbers. kind: only tests that
    # fail this way count (None: any); blocked: tests already shown, which it must not end up on
    def shrink(numbers, test, kind=None, blocked=()):
        def counts(why, drawn):
            return why and (kind is None or why.kind == kind) and not near(drawn, blocked)

        deadline = monotonic() + max_seconds
        # keeps the edited numbers if they make a simpler test that still fails
        def keep(edited):
            nonlocal numbers, test
            rand = Rand(edited)
            built = build(rand)
            if built is None or size(rand.drawn) >= size(numbers):
                return False
            try:
                if not counts(problem(rand.drawn), rand.drawn):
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

        # every edit worth trying: move one number toward 0, remove one number, or lower one (it may be a
        # length) and remove one or two after it, or a run of 3 to 8 (a whole item of a list of tuples, say)
        def edits():
            for i, x in enumerate(numbers):
                for y in closer_to_zero(x):
                    yield numbers[:i] + [y] + numbers[i + 1:]
            for x in set(numbers):  # every copy of a repeated number at once, in case the test needs them equal
                if x and numbers.count(x) > 1:
                    for y in closer_to_zero(x):
                        yield [y if v == x else v for v in numbers]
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
            for i, x in enumerate(numbers):
                if x == 0:
                    continue
                start = numbers[:i] + [x - 1 if x > 0 else x + 1]
                for j in range(i + 1, len(numbers)):
                    for run in range(3, min(8, len(numbers) - j) + 1):
                        yield start + numbers[i + 1:j] + numbers[j + run:]

        # edits can get stuck, so then try new random tests of about this size, in case one is even simpler
        def simpler_random_test():
            nonlocal numbers, test, patience
            patience = 0.02
            caps, stop = defaultdict(lambda: max(1, *map(abs, numbers), 1)), min(deadline, monotonic() + 1)
            while monotonic() < stop:
                rand = Rand(None, caps, None, caps)
                built = build(rand)
                try:
                    if built is not None and size(rand.drawn) < size(numbers) and counts(problem(rand.drawn), rand.drawn):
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
        return numbers, test

    # two tests made of the same numbers in another order count as the same (coins [2, 3] and [3, 2])
    def same_numbers(numbers):
        return tuple(sorted(numbers))

    # whether these numbers are a near copy of a shown test: the same numbers, or all but one the same
    # ([2, 1, 1, 3] after [2, 1, 1, 2])
    def near(numbers, shown_keys):
        for key in shown_keys:
            if len(key) == len(numbers) and sum((Counter(key) - Counter(numbers)).values()) <= 1:
                return True
        return False

    # prints one failing test (heading: a line or more above it)
    def show(numbers, test, found_with, heading):
        for file, line, name in found_with:
            print(f"(found with an edge case: {name}, from line {line}: {linecache.getline(file, line).strip()})")
        print(heading)
        for name, value in zip(input_names(), test):
            print(f"{name} = {value!r}")
        print(problem(numbers, show_prints=True), flush=True)  # with whatever your code prints

    if failures > 1:
        print(f"looking for up to {failures} different failing tests, up to {max_seconds} seconds each...", flush=True)
    else:
        print(f"looking for a failing test, up to {max_seconds} seconds...", flush=True)
    # The first is the smallest failing test of all. Each later one fails in a new way (too high instead of
    # too low, a crash, ...) if there is one; if not, it's another test that fails the same way
    begin = monotonic()
    found = search()
    shown, keys, kinds = [], set(), set()  # the failing tests shown so far, and how they fail
    kind, rounds, new_kinds = None, 0, True  # new_kinds: False once a search for a new way to fail found none
    while found is not None:
        numbers, test = shrink(found[0], found[1], kind, keys)
        patience = 0.5
        if not near(numbers, keys):
            keys.add(same_numbers(numbers))
            shown.append(test)
            how = problem(numbers).kind  # (how it fails)
            kinds.add(how)
            if failures == 1:
                heading = "FAILED. Smallest failing test found:"
            else:
                title = f" failing test {len(shown)} of {failures}{' (the smallest)' if len(shown) == 1 else ''} "
                heading = f"\\n{title:=^76}\\n{how}"
            show(numbers, test, found[2], heading)
        rounds += 1
        # (a few tries, since a search can end up on one already shown, and about max_seconds per test in all)
        if len(shown) >= failures or rounds >= 3 * failures or monotonic() - begin > max_seconds * (failures + 1):
            break
        print("\\nlooking for a different failing test...", flush=True)
        found = search(report=False, wanted=lambda why, numbers: why.kind not in kinds) if new_kinds else None
        if found is None:  # no new way to fail: another test that fails one of the same ways
            new_kinds = False
            found = search(report=False, wanted=lambda why, numbers: not near(numbers, keys), seconds=max_seconds / 2)
        kind = found and found[3].kind
    if shown and len(shown) < failures:
        print(f"no other different failing test found ({len(shown)} of {failures}).")
    elif failures > 1:
        print("=" * 76)
    stop_helper()
    return shown if failures > 1 else shown[0] if shown else None`;

// leetcode: the solution is a LeetCode class Solution, pasted as is
// failures: how many different smallest failing tests to look for (1: stop at the first)
export function pythonShrinkFile(items: Ingredient[], judge: Judge, leetcode = false, failures = 1): ShrinkFile {
  const args = inputs(items).map((i) => i.name).join(", ");
  const { body, uses } = pythonCode(items, "shrink");
  const target = leetcode ? "Solution().methodName" : "solve";
  const second =
    judge === "brute"
      ? [
          "# function name must match the find_smallest_failure(...) call below, and must return the answer",
          "def brute(argumentsGoHere):",
          "    pass",
        ]
      : [
          "# function name must match the find_smallest_failure(...) call below. Same inputs as solve;",
          "# returns True or False: whether the answer is right",
          "def checker(argumentsGoHere):",
          `    supposedAnswer = ${target}(argumentsGoHere)  # can edit this as needed`,
          "    # check the answer here",
        ];
  const head = [
    banner("#", FILL),
    ...(leetcode
      ? [
          "# the imports LeetCode gives you, so your code runs as is",
          "from typing import *",
          "from collections import *",
          "from heapq import *",
          "from bisect import *",
          "from itertools import *",
          "from functools import *",
          "from math import inf, gcd, lcm, comb, perm, factorial, isqrt, sqrt, log, log2, ceil, floor",
          "from string import *",
          "from random import *",
          "import collections, heapq, bisect, itertools, functools, math, string, re, random, operator, sys",
          "try:",
          "    from sortedcontainers import SortedList, SortedDict, SortedSet",
          "except ImportError:",
          "    pass  # pip install sortedcontainers, if your code uses SortedList",
          "",
        ]
      : []),
  ].join("\n");
  return {
    head,
    fillIn: [
      head,
      ...(leetcode
        ? [
            "# paste your LeetCode solution here as is. Each test calls its method on a fresh Solution()",
            "# (ListNode and TreeNode are not supported; sortedcontainers is)",
            "class Solution:",
            "    def methodName(self, argumentsGoHere):",
            "        pass",
          ]
        : [
            "# function name must match the find_smallest_failure(...) call below, and must return the answer",
            "def solve(argumentsGoHere):",
            "    pass",
          ]),
      "",
      ...second,
    ].join("\n"),
    gen: [
      "# Every random choice must come from rand (rand.number, rand.value, rand.numbers, rand.distinct, rand.string,",
      "# rand.tree, rand.graph, ...), never from random.",
      "def gen_test(rand):",
      indent(body || "pass"),
      "    # add your own randomization logic here if needed, or skip invalid cases if needed, for example:",
      "    # if sum(A) > 25: raise ValueError",
      `    return [${args}]  # <- same order as the arguments of ${leetcode ? "your method" : "solve"} and ${judge}`,
    ].join("\n"),
    // inside an if / a namespace, so an editor can fold all of it into one line
    machinery: `if True:  ${banner("#", HIDDEN)}\n` + indent([
      "import os",
      "import random",
      "import signal",
      "import sys",
      "import math",
      "import functools",
      "import linecache",
      "from collections import Counter, defaultdict",
      "from inspect import signature",
      "from multiprocessing import Pipe",
      "from time import monotonic",
      "",
      PY_RAND + Object.keys(PY_RAND_EXTRA).filter((k) => uses.has(k)).map((k) => "\n" + PY_RAND_EXTRA[k]).join(""),
      "",
      PY_SHRINK_TOP.replaceAll("JUDGE", judge).replace("LEETCODE", leetcode ? PY_LEETCODE : "") +
        PY_JUDGE[judge] +
        PY_SHRINK_REST.replaceAll("JUDGE", judge).replace("LEETCODE_WRAP", leetcode ? PY_LEETCODE_WRAP : ""),
    ].join("\n")),
    run: [
      banner("#", RUN),
      "",
      ...(failures > 1 ? [`# failures=${failures}: up to ${failures} different smallest failing tests, not just the first`] : []),
      `find_smallest_failure(${leetcode ? "Solution" : "solve"}, ${judge}, gen_test${failures > 1 ? `, failures=${failures}` : ""})`,
    ].join("\n"),
  };
}

// ---- C++ ----

const CPP_RAND = String.raw`// a list of numbers that turns into a vector of any number type: vector<int> A = rand.numbers(n, 1, 10);
struct NumberList : vector<long long> {
    template <class T> operator vector<T>() const { return vector<T>(begin(), end()); }
};

struct Rand {
    // Hands out every random number of a test and writes it down in drawn, so the shrinker
    // can edit the numbers and have genTest rebuild a smaller test from them.
    vector<long long> drawn;
    vector<long long> replay;  // the numbers to hand out when replaying is true
    bool replaying = false;
    mt19937_64 rng{random_device{}()};

    // Each line of genTest that asks for numbers has its own cap: how far from the simplest
    // allowed number (the one closest to 0) it may go. That is what the search below grows.
    map<int, long long> caps;  // line -> cap
    int focus = 0;  // the line being grown, always used at its full cap
    set<int> noLeaps;  // lines of list values that must stay small
    map<int, long long> chosen;  // line -> the cap it got in this test
    set<int> leaped;  // lines of list values that got their real limits in this test
    set<int> cut;  // lines where the cap mattered (cleared by the search)

    // Edge cases: in about 1 in 4 tests (edgy), one or two lines of genTest lean to an extreme, like
    // all values equal or a straight-line tree. What they draw is written down as usual, so replaying and
    // shrinking work the same. rand.noEdgeCases({"sorted"}).numbers(...) turns some off for that one call.
    bool edgy = false;
    map<pair<int, string>, string> edges;  // (line, method) -> its edge case in this test, or ""
    vector<pair<int, string>> edgeCasesUsed;  // (line, edge case) for each one used in this test
    map<pair<int, string>, long long> same;  // (line, method) -> the value an "all equal" line repeats
    pair<int, string> lastKey;
    vector<string> turnedOff;  // set by noEdgeCases for the next call
    int depth = 0;  // how many of Rand's methods are running (1: called by genTest)
    struct Inside {
        int& depth;
        Inside(int& d) : depth(d) { depth++; }
        ~Inside() { depth--; }
    };

    void startRandom() {
        replaying = false;
        drawn.clear();
        chosen.clear();
        leaped.clear();
        edges.clear();
        edgeCasesUsed.clear();
        same.clear();
    }

    void startReplay(const vector<long long>& numbers) {
        replay = numbers;
        replaying = true;
        edgy = false;
        drawn.clear();
    }

    // the edge case a call of genTest gets in this test ("" for none). Calls from Rand's own methods
    // (tree asking distinct for labels, say) never get one
    string edge(int line, const string& method, const vector<string>& choices) {
        if (depth != 1) return "";
        vector<string> off = move(turnedOff);
        turnedOff.clear();
        if (!edgy || replaying) return "";
        auto key = lastKey = {line, method};
        auto it = edges.find(key);
        if (it == edges.end()) {
            vector<string> ok;
            for (auto& c : choices)
                if (find(off.begin(), off.end(), c) == off.end()) ok.push_back(c);
            string name = !ok.empty() && edgeCasesUsed.size() < 2 && rng() % 5 < 3 ? ok[rng() % ok.size()] : "";
            it = edges.emplace(key, name).first;
            if (!name.empty()) edgeCasesUsed.push_back({line, name});
        }
        return it->second;
    }

    // rand.noEdgeCases({"sorted", "reversed"}).numbers(n, 1, 10): that call, without those edge cases
    struct Without {
        Rand& rand;
        vector<string> off;
        long long number(long long lo, long long hi, int line = __builtin_LINE()) { return rand.turnedOff = off, rand.number(lo, hi, line); }
        long long value(long long lo, long long hi, int line = __builtin_LINE()) { return rand.turnedOff = off, rand.value(lo, hi, line); }
        NumberList numbers(long long count, long long lo, long long hi, long long sumAtMost = LLONG_MAX, long long sumAtLeast = LLONG_MIN, int line = __builtin_LINE()) {
            return rand.turnedOff = off, rand.numbers(count, lo, hi, sumAtMost, sumAtLeast, line);
        }
        NumberList distinct(long long count, long long lo, long long hi, int line = __builtin_LINE()) { return rand.turnedOff = off, rand.distinct(count, lo, hi, line); }
        string text(int length, const string& chars, int line = __builtin_LINE()) { return rand.turnedOff = off, rand.text(length, chars, line); }
        vector<pair<int, int>> tree(int numNodes, int firstNode, int line = __builtin_LINE()) { return rand.turnedOff = off, rand.tree(numNodes, firstNode, line); }
        vector<pair<int, int>> graph(int numNodes, int numEdges, int firstNode, bool connected, bool directed = false, bool loops = false, bool repeats = false, int line = __builtin_LINE()) {
            return rand.turnedOff = off, rand.graph(numNodes, numEdges, firstNode, connected, directed, loops, repeats, line);
        }
    };
    Without noEdgeCases(vector<string> off) { return {*this, off}; }

    // a number on its own: a length, k, a target, ... (line is filled in by the compiler)
    long long number(long long lo, long long hi, int line = __builtin_LINE()) {
        Inside in(depth);
        string e = edge(line, "number", {"smallest", "biggest"});
        tie(lo, hi) = near(lo, hi, line, false);
        if (e == "smallest") hi = lo;
        else if (e == "biggest" || (!replaying && focus && line == focus && rng() % 2)) lo = hi;  // (the focus tries the biggest one too, to see if it is too slow)
        return pick(lo, hi);
    }

    // a number inside a list, or a weight: big ones never make the test longer
    long long value(long long lo, long long hi, int line = __builtin_LINE()) {
        Inside in(depth);
        string e = edge(line, "value", {"lowest", "highest", "all equal"});
        if (e == "lowest") return pick(lo, lo);
        if (e == "highest") return pick(hi, hi);
        auto key = lastKey;
        auto [low, high] = near(lo, hi, line, true);
        if (e == "all equal" && same.count(key)) {
            long long x = min(max(same[key], lo), hi);
            return pick(x, x);
        }
        long long x = pick(low, high);
        if (e == "all equal") same[key] = x;
        return x;
    }

    pair<long long, long long> near(long long lo, long long hi, int line, bool isValue, long long atLeast = 0) {
        if (replaying) return {lo, hi};
        if (!chosen.count(line)) {
            long long cap = caps.emplace(line, 1).first->second;
            int bits = 64 - __builtin_clzll(cap);
            if (focus && line != focus) {  // smaller than usual, so a slow test is the focus's fault
                if (bits > 1) cap >>= 1 + rng() % (bits - 1);
            } else if (!focus) cap >>= rng() % bits;
            if (isValue && !noLeaps.count(line) && rng() % 4 == 0) {
                cap = 2e18;
                leaped.insert(line);
            }
            chosen[line] = cap;
        }
        long long cap = max(chosen[line], atLeast), simplest = min(max(0LL, lo), hi);
        pair<long long, long long> range = {max(lo, simplest - cap), min(hi, simplest + cap)};
        if (range != make_pair(lo, hi)) cut.insert(line);
        return range;
    }

    long long pick(long long lo, long long hi) {
        if (lo > hi) throw invalid_argument("impossible test: asked for a number from " + to_string(lo) + " to " + to_string(hi));
        long long x = 0;
        if (!replaying) x = uniform_int_distribution<long long>(lo, hi)(rng);
        else if (drawn.size() < replay.size()) x = replay[drawn.size()];
        x = min(max(x, lo), hi);
        drawn.push_back(x);
        return x;
    }

    // count numbers from lo to hi; with sumAtMost / sumAtLeast, their sum stays within those
    NumberList numbers(long long count, long long lo, long long hi, long long sumAtMost = LLONG_MAX, long long sumAtLeast = LLONG_MIN, int line = __builtin_LINE()) {
        Inside in(depth);
        bool sums = sumAtMost != LLONG_MAX || sumAtLeast != LLONG_MIN;
        vector<string> choices = {"all lowest", "all highest", "all equal"};
        if (!sums) choices.insert(choices.end(), {"sorted", "reversed"});
        string e = edge(line, "numbers", choices);
        auto [low, high] = near(lo, hi, line, true);
        NumberList out;
        if (!sums && e.empty()) {
            for (long long k = 0; k < count; k++) out.push_back(pick(low, high));
            return out;
        }
        long long most = min(count * hi, sumAtMost), least = max(count * lo, sumAtLeast);
        if (least > most)
            throw invalid_argument("impossible test: " + to_string(count) + " numbers from " + to_string(lo) + " to " + to_string(hi) + " can't fit the sum limits");
        long long total = 0;
        size_t start = drawn.size();
        for (long long k = 0; k < count; k++) {
            long long rest = count - 1 - k;  // leaves room for the ones still to come: each is at least lo and at most hi
            long long a = max(lo, least - total - rest * hi), b = min(hi, most - total - rest * lo);
            if (e == "all lowest" || e == "all highest") {
                long long x = e == "all lowest" ? a : b;
                out.push_back(pick(x, x));
            } else if (e == "all equal" && !out.empty()) {
                long long x = min(max(out[0], a), b);
                out.push_back(pick(x, x));
            } else {
                a = min(max(low, a), b);
                out.push_back(pick(a, max(a, min(high, b))));
            }
            total += out.back();
        }
        if (e == "sorted" || e == "reversed") {
            sort(out.begin(), out.end());
            if (e == "reversed") reverse(out.begin(), out.end());
            copy(out.begin(), out.end(), drawn.begin() + start);
        }
        return out;
    }

    string text(int length, const string& chars, int line = __builtin_LINE()) {
        Inside in(depth);
        string result;
        if (!edge(line, "text", {"one letter"}).empty() && length > 0) {
            long long k = pick(0, (int)chars.size() - 1);
            result += chars[k];
            for (int i = 1; i < length; i++) result += chars[pick(k, k)];
            return result;
        }
        for (int i = 0; i < length; i++) result += chars[pick(0, (int)chars.size() - 1)];
        return result;
    }

    // count new numbers from lo to hi, none of them in used (which gets them) and none twice. Each is
    // one entry of drawn. Replayed numbers that are taken move up to the next free one (after hi: from lo)
    NumberList fresh(long long lo, long long hi, long long count, unordered_set<long long>& used) {
        NumberList out;
        if (count <= 0) return out;
        if (count > hi - lo + 1 - (long long)used.size())
            throw invalid_argument("impossible test: asked for " + to_string(count) + " more different numbers from " + to_string(lo) + " to " + to_string(hi));
        if (!replaying) {
            if (hi - lo + 1 < 2 * (count + (long long)used.size()) + 16) {  // crowded: list the free ones and take random ones out
                vector<long long> pool;
                for (long long x = lo; x <= hi; x++)
                    if (!used.count(x)) pool.push_back(x);
                for (long long k = 0; k < count; k++) {
                    swap(pool[uniform_int_distribution<size_t>(0, pool.size() - 1)(rng)], pool.back());
                    out.push_back(pool.back()), pool.pop_back();
                }
                used.insert(out.begin(), out.end());
            } else {  // roomy: a random number, again if it is taken (rarely)
                while ((long long)out.size() < count) {
                    long long x = uniform_int_distribution<long long>(lo, hi)(rng);
                    if (used.insert(x).second) out.push_back(x);
                }
            }
            drawn.insert(drawn.end(), out.begin(), out.end());
            return out;
        }
        unordered_map<long long, long long> jump;  // a taken number -> a later number to look at instead (none of the ones skipped are free)
        auto nextFree = [&](long long x) {
            vector<long long> path;
            while (x <= hi && used.count(x)) {
                path.push_back(x);
                auto it = jump.find(x);
                x = it == jump.end() ? x + 1 : it->second;
            }
            for (long long y : path) jump[y] = x;
            return x;
        };
        for (long long k = 0; k < count; k++) {
            size_t at = drawn.size();
            long long x = nextFree(min(max(at < replay.size() ? replay[at] : 0LL, lo), hi));
            if (x > hi) x = nextFree(lo);
            used.insert(x), out.push_back(x), drawn.push_back(x);
        }
        return out;
    }

    NumberList distinct(long long count, long long lo, long long hi, int line = __builtin_LINE()) {
        Inside in(depth);
        string e = edge(line, "distinct", {"all lowest", "all highest", "sorted", "reversed"});
        if ((e == "all lowest" || e == "all highest") && count > 0 && count <= hi - lo + 1) {
            NumberList out;
            for (long long k = 0; k < count; k++) out.push_back(e == "all lowest" ? lo + k : hi - count + 1 + k);
            shuffle(out.begin(), out.end(), rng);
            drawn.insert(drawn.end(), out.begin(), out.end());
            return out;
        }
        size_t start = drawn.size();
        tie(lo, hi) = near(lo, hi, line, true, count);
        unordered_set<long long> taken;
        NumberList out = fresh(lo, hi, count, taken);
        if (e == "sorted" || e == "reversed") {
            sort(out.begin(), out.end());
            if (e == "reversed") reverse(out.begin(), out.end());
            copy(out.begin(), out.end(), drawn.begin() + start);
        }
        return out;
    }

    // the parent of position i in label: any earlier one, or the one just before (a line) or the first (a star)
    long long parent(int i, const string& e) { return e == "line" ? pick(i - 1, i - 1) : e == "star" ? pick(0, 0) : pick(0, i - 1); }

    vector<pair<int, int>> tree(int numNodes, int firstNode, int line = __builtin_LINE()) {
        Inside in(depth);
        string e = edge(line, "tree", {"line", "star"});
        auto label = distinct(numNodes, firstNode, firstNode + numNodes - 1);
        vector<pair<int, int>> out;
        for (int i = 1; i < numNodes; i++) out.push_back({label[parent(i, e)], label[i]});
        return out;
    }

    // no loops or repeated edges, and following the edges as {from, to} never makes a cycle, unless directed
    // (then some edges point back). Pair number j * (j - 1) / 2 + i is nodes {i, j} with i < j
    vector<pair<int, int>> graph(int numNodes, int numEdges, int firstNode, bool connected, bool directed = false, bool loops = false, bool repeats = false, int line = __builtin_LINE()) {
        Inside in(depth);
        string e = edge(line, "graph", connected ? vector<string>{"line", "star"} : vector<string>{});  // the shape of its tree part
        auto label = distinct(numNodes, firstNode, firstNode + numNodes - 1);
        // each edge is one number for a pair of positions in label: a < b (a <= b with loops)
        long long k = loops ? 1 : 0, pairs = (numNodes + k) * (numNodes + k - 1) / 2;
        if ((!repeats && numEdges > pairs) || (pairs == 0 && numEdges > 0)) throw invalid_argument("impossible test: too many edges for the nodes");
        vector<long long> used;
        if (connected)  // a random tree first
            for (int i = 1; i < numNodes; i++) used.push_back((i + k) * (i + k - 1) / 2 + parent(i, e));
        if (repeats)
            while ((long long)used.size() < numEdges) used.push_back(pick(0, pairs - 1));
        else {
            unordered_set<long long> taken(used.begin(), used.end());
            for (long long e : fresh(0, pairs - 1, numEdges - (long long)used.size(), taken)) used.push_back(e);
        }
        sort(used.begin(), used.end());
        vector<pair<int, int>> edges;
        for (long long e : used) {
            long long j = (1 + sqrtl(1.0L + 8.0L * e)) / 2;
            while (j * (j - 1) / 2 > e) j--;
            while ((j + 1) * j / 2 <= e) j++;
            int a = label[e - j * (j - 1) / 2], b = label[j - k];
            if (directed && pick(0, 1)) swap(a, b);
            edges.push_back({a, b});
        }
        return edges;
    }
EXTRA};`;

// Rand's methods that only some tests need
const CPP_RAND_EXTRA: Record<string, string> = {
  strings: String.raw`
    // count strings, each shortest to longest long; with totalLengthAtMost / AtLeast, their total length stays within those
    vector<string> strings(long long count, long long shortest, long long longest, const string& chars, long long totalLengthAtMost = LLONG_MAX, long long totalLengthAtLeast = LLONG_MIN) {
        Inside in(depth);
        long long most = min(count * longest, totalLengthAtMost), least = max(count * shortest, totalLengthAtLeast);
        if (least > most) throw invalid_argument("impossible test: " + to_string(count) + " strings can't fit the total length limits");
        vector<string> out;
        long long total = 0;
        for (long long k = 0; k < count; k++) {
            long long rest = count - 1 - k;  // leaves room for the ones still to come
            out.push_back(text(number(max(shortest, least - total - rest * longest), min(longest, most - total - rest * shortest)), chars));
            total += out.back().size();
        }
        return out;
    }`,
  palindrome: String.raw`
    string palindrome(int length, const string& chars) {
        Inside in(depth);
        string half = text((length + 1) / 2, chars);
        return half + string(half.rbegin() + length % 2, half.rend());
    }`,
  brackets: String.raw`
    // balanced brackets, like "(()[])"; pairs is "()" or "()[]{}". An odd length is one shorter
    string brackets(int length, const string& pairs) {
        length -= length % 2;
        string out, closers;
        for (int at = 0; at < length; at++)
            if (!closers.empty() && ((int)closers.size() == length - at || pick(0, 1) == 0)) out += closers.back(), closers.pop_back();
            else {
                int k = pairs.size() > 2 ? pick(0, (int)pairs.size() / 2 - 1) : 0;
                out += pairs[2 * k], closers += pairs[2 * k + 1];
            }
        return out;
    }`,
  unique: String.raw`
    // count different values made by make(); a test where it keeps making repeats is skipped
    template <class Make> auto unique(long long count, Make make) {
        vector<decltype(make())> out;
        set<decltype(make())> seen;
        for (long long tries = 0; (long long)out.size() < count && tries < 2 * count + 20; tries++)
            if (auto x = make(); seen.insert(x).second) out.push_back(x);
        if ((long long)out.size() < count) throw invalid_argument("too many repeats");
        return out;
    }`,
};

const CPP_SHOW = String.raw`// prints numbers, strings, pairs, and lists of them
template <class T> void show(const T& value);

template <class A, class B> void show(const pair<A, B>& value) {
    cout << "(";
    show(value.first);
    cout << ", ";
    show(value.second);
    cout << ")";
}

template <class... T> void show(const tuple<T...>& value) {
    cout << "(";
    int at = 0;
    apply([&](const auto&... items) { ((cout << (at++ ? ", " : ""), show(items)), ...); }, value);
    cout << ")";
}

template <class T> void show(const T& value) {
    if constexpr (is_same_v<T, bool>) cout << (value ? "true" : "false");
    else if constexpr (is_same_v<T, char>) cout << "'" << value << "'";
    else if constexpr (is_arithmetic_v<T>) cout << value;
    else if constexpr (is_convertible_v<T, string>) cout << '"' << value << '"';
    else {
        cout << "[";
        bool first = true;
        for (const auto& item : value) {
            if (!first) cout << ", ";
            first = false;
            show(item);
        }
        cout << "]";
    }
}`;

const CPP_JUDGE: Record<Judge, string> = {
  brute: String.raw`                auto expected = apply(brute, input);
                right = answer == expected;
                if (!right) *kind = orderKind(answer, expected);
                if (!right && print) {
                    cout << "brute returned: ";
                    show(expected);
                    cout << endl;
                }`,
  checker: String.raw`                right = apply(checker, input);
                if (!right) cout << "checker says that is wrong" << endl;`,
};

const CPP_SHRINK = String.raw`// line number line of this file, for saying which line an edge case came from ("" if the file can't be read)
string sourceLine(int line) {
    ifstream file(__FILE__);
    string text;
    for (int i = 0; i < line && getline(file, text); i++) {}
    size_t first = text.find_first_not_of(" \t");
    return first == string::npos ? "" : text.substr(first);
}

int failures = 1;  // how many different smallest failing tests to look for (1: stop at the first)

// how a test fails, so different failures can be told apart
const vector<string> KINDS = {"solve's answer is wrong", "solve's answer is too big", "solve's answer is too small", "solve crashed (exception)",
                              "solve crashed (segfault or similar)", "solve took over 2 seconds"};
template <class A, class B>
int orderKind(const A& answer, const B& expected) {
    if constexpr (is_arithmetic_v<A> && is_arithmetic_v<B> && !is_same_v<A, bool> && !is_same_v<B, bool>) return answer > expected ? 1 : 2;
    else return 0;
}

template <class Solve, class Judge, class GenTest>
void findSmallestFailure(Solve solve, Judge JUDGE, GenTest genTest, vector<string> names, double maxSeconds = 10) {
    Rand rand;
    using Numbers = vector<long long>;
    using Test = decltype(genTest(rand));
    // one name per value genTest returns (names you didn't list, say after adding a value by hand: value 1, value 2, ...)
    for (size_t i = names.size(); i < tuple_size_v<Test>; i++) names.push_back("value " + to_string(i + 1));
    enum Result { RIGHT = 10, WRONG = 11, OTHER_CRASHED = 12, TOO_SLOW };

    auto now = [] { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count(); };
    // set by the copy below once solve is done, so we know which of the two crashed or was slow
    auto solved = (volatile bool*)mmap(nullptr, 1, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANON, -1, 0);
    // how the last test failed (an index into KINDS), set by the copy too
    auto kind = (volatile int*)mmap(nullptr, sizeof(int), PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANON, -1, 0);
    int lastKind = 0;

    double patience = 0.5;  // seconds JUDGE gets for one test

    // Runs one test in a copy of the program, so a segfault or an endless loop can't take this one down.
    // What your code prints is only shown when print is true.
    auto check = [&](const Test& test, bool print) -> Result {
        auto limit = [](double seconds) {
            itimerval timer{};
            timer.it_value.tv_sec = (long)seconds;
            timer.it_value.tv_usec = (long)(seconds * 1e6) % 1000000;
            setitimer(ITIMER_REAL, &timer, nullptr);
        };
        *solved = false;
        *kind = 0;
        cout.flush();
        pid_t child = fork();
        if (child < 0) throw runtime_error("could not start a test (fork failed)");
        if (child == 0) {
            if (!print) {
                int nowhere = open("/dev/null", O_WRONLY);
                dup2(nowhere, 1);
                dup2(nowhere, 2);
            }
            bool right = false;
            try {
                limit(2);
                Test input = test;
                auto answer = apply(solve, input);
                *solved = true;
                limit(patience);
                input = test;
                if (print) {
                    cout << "solve returned: ";
                    show(answer);
                    cout << endl;
                }
BODY
            } catch (const exception& error) {
                if (!*solved) *kind = 3;
                cout << (*solved ? "JUDGE" : "solve") << " crashed: " << error.what() << endl;
                _exit(*solved ? OTHER_CRASHED : WRONG);
            }
            cout.flush();
            _exit(right ? RIGHT : WRONG);
        }
        int status = 0;
        waitpid(child, &status, 0);
        lastKind = *kind;
        if (WIFEXITED(status) && (WEXITSTATUS(status) == RIGHT || WEXITSTATUS(status) == WRONG)) return (Result)WEXITSTATUS(status);
        bool slow = WIFSIGNALED(status) && WTERMSIG(status) == SIGALRM;
        if (!*solved) lastKind = slow ? 5 : 4;
        bool outOfMemory = WIFSIGNALED(status) && WTERMSIG(status) == SIGKILL;
        if (*solved) return slow || outOfMemory ? TOO_SLOW : OTHER_CRASHED;
        if (print) cout << (slow ? "solve took over 2 seconds" : "solve crashed (segfault or similar)") << endl;
        return WRONG;
    };

    // fewer numbers is simpler, then numbers closer to 0
    auto simpler = [](const Numbers& a, const Numbers& b) {
        if (a.size() != b.size()) return a.size() < b.size();
        for (int i = 0; i < (int)a.size(); i++) {
            auto left = make_pair(llabs(a[i]), a[i] < 0), right = make_pair(llabs(b[i]), b[i] < 0);
            if (left != right) return left < right;
        }
        return false;
    };

    auto showTest = [&](const Test& test) {
        int at = 0;
        apply([&](const auto&... values) { ((cout << names[at++] << " = ", show(values), cout << "\n"), ...); }, test);
    };

    // Starts with every line of genTest tiny. They take turns growing a little. If growing one makes
    // JUDGE too slow, that one stays where it was and the others go on. Then it mixes all sizes up to those.
    Test test;
    Numbers numbers;
    vector<pair<int, string>> foundWith;  // the edge cases of the failing test found
    int foundKind = 0;  // and how it fails
    // wanted: which failures count (later searches want a new kind); seconds: how long to look
    auto search = [&](bool report, auto wanted, double seconds) {
        double start = now();
        rand.caps.clear();  // (shrinking changes these)
        rand.noLeaps.clear();
        rand.cut.clear();
        long long tests = 0;
        map<string, long long> edgeCount;
        set<int> stuck;
        vector<long long> reached(names.size());
        vector<bool> isList(names.size());

        // up to count random tests; stops at the first failing or slow one
        enum Outcome { NOTHING, FOUND, SLOW };
        auto batch = [&](int focus, int count, double seconds) {
            double batchStart = now();
            rand.focus = focus;
            for (int i = 0; i < count && now() - batchStart < seconds; i++) {
                rand.startRandom();
                rand.edgy = rand.rng() % 4 == 0;  // about 1 in 4 tests leans toward edge cases
                try {
                    test = genTest(rand);
                } catch (const invalid_argument&) {
                    continue;
                }
                Result result = check(test, false);
                if (result == OTHER_CRASHED) {
                    cout << "JUDGE crashed on this test:\n";
                    showTest(test);
                    check(test, true);
                    exit(1);
                }
                if (result == TOO_SLOW) {
                    if (!rand.edgeCasesUsed.empty()) continue;  // an edge case (big values, a long line) was too slow: not the sizes' fault
                    if (rand.leaped.empty()) return SLOW;
                    rand.noLeaps.insert(rand.leaped.begin(), rand.leaped.end());  // may be the big values, so those stay small from now on
                    continue;
                }
                if (result == WRONG && wanted(lastKind, rand.drawn)) {
                    numbers = rand.drawn;
                    foundWith = rand.edgeCasesUsed;
                    foundKind = lastKind;
                    return FOUND;
                }
                tests++;
                for (auto& [line, name] : rand.edgeCasesUsed) edgeCount[name]++;
                int at = 0;
                auto measure = [&](const auto& value) {
                    if constexpr (is_arithmetic_v<decay_t<decltype(value)>>) reached[at] = max(reached[at], (long long)value);
                    else {
                        isList[at] = true;
                        reached[at] = max(reached[at], (long long)value.size());
                    }
                    at++;
                };
                apply([&](const auto&... values) { (measure(values), ...); }, test);
            }
            return NOTHING;
        };

        Outcome outcome = batch(0, 300, 1);
        while (outcome == NOTHING && now() - start < seconds / 2) {
            vector<int> growing;
            for (auto [line, cap] : rand.caps)
                if (rand.cut.count(line) && !stuck.count(line)) growing.push_back(line);
            if (growing.empty()) break;
            rand.cut.clear();
            for (int line : growing) {
                long long before = rand.caps[line];
                rand.caps[line] += max(1LL, before / 2);
                outcome = batch(line, 30, 0.2);
                if (outcome == SLOW) {
                    rand.caps[line] = before;
                    stuck.insert(line);
                    outcome = NOTHING;
                }
                if (outcome == FOUND || now() - start > seconds / 2) break;
            }
        }
        while (outcome == NOTHING && now() - start < seconds) {
            rand.cut.clear();
            outcome = batch(0, 300, 0.5);
            if (outcome == SLOW) {  // too much at once: halve them all, then let them grow back slowly
                outcome = NOTHING;
                for (auto& [line, cap] : rand.caps) cap = max(1LL, cap / 2);
            } else if (outcome == NOTHING) {
                for (int line : rand.cut) rand.caps[line] += max(1LL, rand.caps[line] / 4);
            }
        }
        if (outcome == FOUND) return true;
        if (!report) return false;
        if (tests == 0) {
            cout << "no test could be made and finished: check the limits in genTest, and that JUDGE is fast on tiny tests" << endl;
            return false;
        }
        cout << "no failing test found in " << tests << " tests. Biggest ones tried:\n";
        for (int i = 0; i < (int)tuple_size_v<Test>; i++) cout << "  " << names[i] << ": " << (isList[i] ? "length " : "") << "up to " << reached[i] << endl;
        if (!edgeCount.empty()) {
            vector<pair<long long, string>> counts;
            for (auto& [name, n] : edgeCount) counts.push_back({-n, name});
            sort(counts.begin(), counts.end());
            cout << "Edge cases among them: ";
            for (size_t i = 0; i < counts.size(); i++) cout << (i ? ", " : "") << counts[i].second << " x" << -counts[i].first;
            cout << endl;
        }
        return false;
    };
    double deadline = 0;
    auto outOfTime = [&] { return now() > deadline; };
    int wantKind = -1;  // shrinking keeps only tests that fail this way (-1: any)
    set<Numbers> blocked;  // tests already shown, which shrinking must not end up on
    // two tests made of the same numbers in another order count as the same (coins {2, 3} and {3, 2})
    auto sameNumbers = [](Numbers a) {
        sort(a.begin(), a.end());
        return a;
    };
    // whether these numbers are a near copy of a shown test: the same numbers, or all but one the same ({2, 1, 1, 3} after {2, 1, 1, 2})
    auto near = [&](const Numbers& used, const set<Numbers>& shownKeys) {
        Numbers mine = sameNumbers(used);
        for (const Numbers& key : shownKeys) {
            if (key.size() != mine.size()) continue;
            Numbers extra;
            set_difference(key.begin(), key.end(), mine.begin(), mine.end(), back_inserter(extra));
            if (extra.size() <= 1) return true;
        }
        return false;
    };
    auto counts = [&](const Test& built, const Numbers& used) {
        return check(built, false) == WRONG && (wantKind < 0 || lastKind == wantKind) && !near(used, blocked);
    };

    // keeps the edited numbers if they make a simpler test that still fails
    auto keep = [&](const Numbers& edited) {
        rand.startReplay(edited);
        Test built;
        try {
            built = genTest(rand);
        } catch (const invalid_argument&) {
            return false;
        }
        Numbers used = rand.drawn;
        if (!simpler(used, numbers) || !counts(built, used)) return false;
        numbers = used;
        test = built;
        return true;
    };

    // makes one edit that works: move one number toward 0, remove one number, or lower one (it may be a
    // length) and remove one or two after it, or a run of 3 to 8 (a whole item of a list of tuples, say)
    auto shrinkOnce = [&] {
        int count = numbers.size();
        auto without = [](Numbers list, int i) {
            list.erase(list.begin() + i);
            return list;
        };
        for (int i = 0; i < count; i++) {
            long long x = numbers[i];
            Numbers edited = numbers;
            edited[i] = -x;
            if (x < 0 && keep(edited)) return true;
            for (long long step = llabs(x); step > 0; step /= 2) {
                edited[i] = x > 0 ? x - step : x + step;
                if (keep(edited)) return true;
                if (outOfTime()) return false;
            }
        }
        map<long long, int> copies;  // every copy of a repeated number at once, in case the test needs them equal
        for (long long x : numbers) copies[x]++;
        for (auto [x, n] : copies) {
            if (x == 0 || n < 2) continue;
            for (long long step = llabs(x); step > 0; step /= 2) {
                Numbers edited = numbers;
                for (long long& v : edited)
                    if (v == x) v = x > 0 ? x - step : x + step;
                if (keep(edited)) return true;
                if (outOfTime()) return false;
            }
        }
        for (int i = 0; i < count; i++)
            if (keep(without(numbers, i))) return true;
        for (int removed = 1; removed <= (count <= 60 ? 2 : 1); removed++)
            for (int i = 0; i < count; i++) {
                if (numbers[i] == 0) continue;
                Numbers lowered = numbers;
                lowered[i] += numbers[i] > 0 ? -1 : 1;
                for (int j = i + 1; j < count; j++) {
                    if (outOfTime()) return false;
                    Numbers edited = without(lowered, j);
                    if (removed == 1) {
                        if (keep(edited)) return true;
                    } else {
                        for (int k = j; k < (int)edited.size(); k++)
                            if (keep(without(edited, k))) return true;
                    }
                }
            }
        for (int i = 0; i < count; i++) {
            if (numbers[i] == 0) continue;
            Numbers lowered = numbers;
            lowered[i] += numbers[i] > 0 ? -1 : 1;
            for (int j = i + 1; j < count; j++)
                for (int run = 3; run <= 8 && j + run <= count; run++) {
                    if (outOfTime()) return false;
                    Numbers edited = lowered;
                    edited.erase(edited.begin() + j, edited.begin() + j + run);
                    if (keep(edited)) return true;
                }
        }
        return false;
    };

    // edits can get stuck, so then try new random tests of about this size, in case one is even simpler
    auto simplerRandomTest = [&] {
        long long biggest = 1;
        for (long long x : numbers) biggest = max(biggest, llabs(x));
        for (auto& [line, cap] : rand.caps) {
            cap = biggest;
            rand.noLeaps.insert(line);
        }
        rand.focus = 0;
        patience = 0.02;
        double stop = min(deadline, now() + 1);
        while (now() < stop) {
            rand.startRandom();
            Test built;
            try {
                built = genTest(rand);
            } catch (const invalid_argument&) {
                continue;
            }
            Numbers used = rand.drawn;
            if (simpler(used, numbers) && counts(built, used)) {
                numbers = used;
                test = built;
                return true;
            }
        }
        return false;
    };
    // The first is the smallest failing test of all. Each later one fails in a new way (too high instead of
    // too low, a crash, ...) if there is one; if not, it's another test that fails the same way
    if (failures > 1) cout << "looking for up to " << failures << " different failing tests, up to " << maxSeconds << " seconds each..." << endl;
    else cout << "looking for a failing test, up to " << maxSeconds << " seconds..." << endl;
    double begin = now();
    if (!search(true, [](int, const Numbers&) { return true; }, maxSeconds)) return;
    set<Numbers> shown;  // the failing tests shown so far
    set<int> kinds;  // and how they fail
    bool newKinds = true;  // false once a search for a new way to fail found none
    for (int rounds = 1;; rounds++) {
        deadline = now() + maxSeconds;
        blocked = shown;
        while (!outOfTime() && (shrinkOnce() || simplerRandomTest())) {}
        patience = 0.5;
        if (!near(numbers, shown)) {
            shown.insert(sameNumbers(numbers));
            check(test, false);  // (how it fails)
            kinds.insert(lastKind);
            for (auto& [line, name] : foundWith) cout << "(found with an edge case: " << name << ", from line " << line << ": " << sourceLine(line) << ")\n";
            if (failures == 1) cout << "FAILED. Smallest failing test found:\n";
            else {
                string title = " failing test " + to_string(shown.size()) + " of " + to_string(failures) + (shown.size() == 1 ? " (the smallest) " : " ");
                int left = (76 - (int)title.size()) / 2;
                cout << "\n" << string(left, '=') << title << string(76 - left - title.size(), '=') << "\n" << KINDS[lastKind] << "\n";
            }
            showTest(test);
            check(test, true);
        }
        // (a few tries, since a search can end up on one already shown, and about maxSeconds per test in all)
        if ((int)shown.size() >= failures || rounds >= 3 * failures || now() - begin > maxSeconds * (failures + 1)) break;
        cout << "\nlooking for a different failing test..." << endl;
        bool found = newKinds && search(false, [&](int how, const Numbers&) { return !kinds.count(how); }, maxSeconds);
        if (!found) {  // no new way to fail: another test that fails one of the same ways
            newKinds = false;
            found = search(false, [&](int, const Numbers& used) { return !near(used, shown); }, maxSeconds / 2);
        }
        if (!found) break;
        wantKind = foundKind;
    }
    if ((int)shown.size() < failures) cout << "no other different failing test found (" << shown.size() << " of " << failures << ")." << endl;
    else if (failures > 1) cout << string(76, '=') << endl;
}`;

// leetcode: the solution is a LeetCode class Solution, pasted as is, plus a solve line naming its method
export function cppShrinkFile(items: Ingredient[], judge: Judge, leetcode = false, failures = 1): ShrinkFile {
  const names = inputs(items).map((i) => i.name);
  const args = names.join(", ");
  const params = inputs(items).map((it) => `${cppType(it)} ${it.name}`);
  const { body, uses } = cppCode(items, "shrink");
  const second =
    judge === "brute"
      ? [
          "// 2. A slow solution you trust. Same inputs and return type, returns the right answer.",
          `long long brute(${params.join(", ")}) {`,
          `    throw logic_error("fill in brute");`,
          "}",
        ]
      : [
          "// 2. Same inputs as solve. Returns true or false: whether the answer is right.",
          `bool checker(${params.join(", ")}) {`,
          `    auto supposedAnswer = solve(${args});  // can edit this as needed`,
          "    // check the answer here",
          `    throw logic_error("fill in checker");`,
          "}",
        ];
  const head = [
    "#include <bits/stdc++.h>",
    "#include <fcntl.h>",
    "#include <sys/mman.h>",
    "#include <sys/time.h>",
    "#include <sys/wait.h>",
    "#include <unistd.h>",
    "using namespace std;",
    "",
    banner("//", FILL),
  ].join("\n");
  return {
    head,
    fillIn: [
      head,
      "// Keep the function names. Inputs can be named anything.",
      "",
      ...(leetcode
        ? [
            "// 1. Paste your LeetCode solution here as is. (ListNode and TreeNode are not supported.)",
            "class Solution {",
            "public:",
            `    long long methodName(${params.join(", ")}) {`,
            `        throw logic_error("fill in your solution");`,
            "    }",
            "};",
            "",
            "//    Change methodName to your method's name. Each test calls it on a fresh Solution.",
            `auto solve(${params.join(", ")}) { return Solution().methodName(${args}); }`,
          ]
        : [
            "// 1. The solution you're testing. Return the answer, don't print it.",
            "//    Change long long to whatever type your answer is.",
            `long long solve(${params.join(", ")}) {`,
            `    throw logic_error("fill in solve");`,
            "}",
          ]),
      "",
      ...second,
    ].join("\n"),
    gen: [
      "// Every random choice must come from rand (rand.number, rand.value, rand.numbers, rand.distinct, rand.text,",
      "// rand.tree, rand.graph, ...), never from rng or rand().",
      "auto genTest = [](auto& rand) {",
      indent(body),
      "    // add your own randomization logic here if needed, or skip invalid cases if needed, for example:",
      '    // if (accumulate(A.begin(), A.end(), 0LL) > 25) throw invalid_argument("too big");',
      `    return make_tuple(${args});  // <- same order as the arguments of ${leetcode ? "your method" : "solve"} and ${judge}`,
      "};",
    ].join("\n"),
    machinery: `namespace shrinker {  ${banner("//", HIDDEN)}\n` + indent([
      CPP_RAND.replace("EXTRA", () => Object.keys(CPP_RAND_EXTRA).filter((k) => uses.has(k)).map((k) => CPP_RAND_EXTRA[k] + "\n").join("")),
      "",
      CPP_SHOW,
      "",
      CPP_SHRINK.replaceAll("JUDGE", judge)
        .replace("BODY", () => CPP_JUDGE[judge]),
    ].join("\n")) + "\n}",
    run: [
      banner("//", RUN),
      "",
      "int main() {",
      ...(failures > 1 ? [`    shrinker::failures = ${failures};  // up to ${failures} different smallest failing tests, not just the first`] : []),
      `    shrinker::findSmallestFailure(solve, ${judge}, genTest, {${names.map((n) => JSON.stringify(n)).join(", ")}});  // the names are only for printing`,
      "}",
    ].join("\n"),
  };
}

// the whole file, which is what gets copied
export const joinShrinkFile = (file: ShrinkFile) => [file.fillIn + "\n\n" + file.gen, file.machinery, file.run].join("\n\n\n") + "\n";

// the same file with pasted code in place of the stubs, for the page's "Run it here" panel
export const runnableShrinkFile = (file: ShrinkFile, pasted: string) => joinShrinkFile({ ...file, fillIn: file.head + "\n" + pasted.trim() });

// a LeetCode C++ class Solution: the solve line that calls its method, or null if none is found. The method: the first
// public one that takes as many arguments as there are inputs, or else the first public one
export function cppLeetcodeSolve(items: Ingredient[], solution: string): string | null {
  const start = solution.search(/public\s*:/);
  if (start < 0) return null;
  const body = solution.slice(start).replace(/^public\s*:/, "");
  // how many arguments a parameter list has (commas inside <...> or (...) don't count)
  const count = (list: string) => {
    if (!list.trim()) return 0;
    let depth = 0, n = 1;
    for (const ch of list) {
      if (ch === "<" || ch === "(") depth++;
      else if (ch === ">" || ch === ")") depth--;
      else if (ch === "," && depth === 0) n++;
    }
    return n;
  };
  const methods = [...body.matchAll(/(?:^|[;{}\s])[\w:<>,\s*&]+?\s[*&]*(\w+)\s*\(((?:[^()]|\([^()]*\))*)\)\s*(?:const\s*)?\{/g)]
    .map((m) => ({ name: m[1], args: count(m[2]) }))
    .filter((m) => !["if", "for", "while", "switch", "return", "catch"].includes(m.name));
  const ins = inputs(items);
  const pick = methods.find((m) => m.args === ins.length) ?? methods[0];
  if (!pick) return null;
  const params = ins.map((it) => `${cppType(it)} ${it.name}`).join(", ");
  return `auto solve(${params}) { return Solution().${pick.name}(${ins.map((it) => it.name).join(", ")}); }`;
}
