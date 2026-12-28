// Shrinker for the test generator: a whole file that runs a solution on random tests until one fails and then makes
// that test as small as it can. The shrinker never looks at the test itself. Every random number the generator asks
// for is written down; the shrinker removes some or moves them closer to 0, and the generator rebuilds a test from
// what is left, so any mix of ingredients works.
//
// The file has three parts: what the user fills in, the machinery (never touched, folded on the page), and the run line.

import { cpp, cppBlock, expandChars, py, quote, type Ingredient } from "./test-gen";

// how a wrong answer is noticed: compared with a brute force, or by a function that says if an answer is right
export type Judge = "brute" | "checker";

// fillIn: solve and brute / checker; gen: gen_test (folded on the page, but easy to open and edit)
export type ShrinkFile = { fillIn: string; gen: string; machinery: string; run: string };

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

    def distinct(self, count, lo, hi):
        lo, hi = self.near(lo, hi, is_value=True, at_least=count)
        return self.fresh(lo, hi, count, set())

    def tree(self, num_nodes, first_node):
        label = self.distinct(num_nodes, first_node, first_node + num_nodes - 1)
        return [(label[self.pick(0, i - 1)], label[i]) for i in range(1, num_nodes)]

    # no loops or repeated edges, and following the edges as (from, to) never makes a cycle. Pair number
    # j * (j - 1) / 2 + i is nodes (i, j) with i < j
    def graph(self, num_nodes, num_edges, first_node, connected):
        label = self.distinct(num_nodes, first_node, first_node + num_nodes - 1)
        used = []
        if connected:  # a random tree first
            used = [i * (i - 1) // 2 + self.pick(0, i - 1) for i in range(1, num_nodes)]
        used += self.fresh(0, num_nodes * (num_nodes - 1) // 2 - 1, num_edges - len(used), set(used))
        edges = []
        for e in sorted(used):
            j = (1 + math.isqrt(1 + 8 * e)) // 2
            edges.append((label[e - j * (j - 1) // 2], label[j]))
        return edges`;

const PY_SHRINK_TOP = `class TooSlow(Exception):
    pass

def find_smallest_failure(solve, JUDGE, gen_test, max_seconds=10):
    # the test this makes, or None if its numbers can't make one
    def build(rand):
        try:
            return gen_test(rand)
        except ValueError:
            return None

    # runs one test: "ok", "wrong" or "crashed" (JUDGE did), and what to print about it
    def judge_test(test, solved):
        try:
            answer = solve(*deepcopy(test))
        except Exception as error:
            return "wrong", f"solve crashed: {error!r}"
        solved()
        try:
`;

const PY_JUDGE: Record<Judge, string> = {
  brute: `            expected = brute(*deepcopy(test))
        except Exception as error:
            return "crashed", f"{error!r}"
        return "ok" if answer == expected else "wrong", f"solve returned: {answer!r}\\nbrute returned: {expected!r}"
`,
  checker: `            right = checker(*deepcopy(test), answer)
        except Exception as error:
            return "crashed", f"{error!r}, solve returned {answer!r}"
        return "ok" if right else "wrong", f"solve returned: {answer!r}\\nchecker says that is wrong"
`,
};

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
                test = theirs.recv()
                signal.alarm(4)  # if the main program gets killed, this one ends by itself too
                result = judge_test(test, lambda: theirs.send("solved"))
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

    # None if solve is right on this test, otherwise what went wrong. TooSlow if JUDGE runs out of patience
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
                    raise TooSlow from None  # JUDGE ran out of memory
                return "solve ended the program (out of memory, exit(), ...)"
            verdict, text = result
        if verdict == "crashed":
            stop_helper()
            raise RuntimeError(f"JUDGE crashed on this test: {test}: {text}")
        return text if verdict == "wrong" else None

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
    for f, given in (solve, values), CHECKED:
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
            print("no test could be made and finished: check the limits in gen_test, and that JUDGE is fast on tiny tests")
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
    return test`;

function pythonGen(items: Ingredient[]): string {
  const out: string[] = [];
  for (const it of items) {
    const n = it.name, N = py(it.len), first = it.zero ? 0 : 1, lo = py(it.lo), hi = py(it.hi);
    const edges = (call: string) =>
      it.weighted ? `[(node1, node2, rand.value(${lo}, ${hi})) for node1, node2 in ${call}]` : call;
    if (it.kind === "number") out.push(`${n} = rand.number(${lo}, ${hi})`);
    else if (it.kind === "list") {
      const list = `rand.${it.distinct ? "distinct" : "numbers"}(${N}, ${lo}, ${hi})`;
      out.push(`${n} = ${it.sorted ? `sorted(${list})` : list}`);
    } else if (it.kind === "string") out.push(`${n} = rand.string(${N}, ${quote(expandChars(it.chars))})`);
    else if (it.kind === "perm") out.push(`${n} = rand.distinct(${N}, ${first ? `1, ${N}` : `0, ${N} - 1`})`);
    else if (it.kind === "tree") out.push(`${n} = ${edges(`rand.tree(${N}, first_node=${first})`)}`);
    else if (it.kind === "graph")
      out.push(`${n} = ${edges(`rand.graph(${N}, ${py(it.m)}, first_node=${first}, connected=${it.connected ? "True" : "False"})`)}`);
    else out.push(`${n} = [rand.string(${py(it.m)}, ${quote(expandChars(it.chars))}) for _ in range(${N})]`);
  }
  return out.join("\n");
}

export function pythonShrinkFile(items: Ingredient[], judge: Judge): ShrinkFile {
  const names = items.map((i) => i.name);
  const args = names.join(", ");
  const second =
    judge === "brute"
      ? [
          "# function name must match the find_smallest_failure(...) call below, and must return the answer",
          "def brute(argumentsGoHere):",
          "    pass",
        ]
      : [
          "# function name must match the find_smallest_failure(...) call below. Gets what solve returned last,",
          "# and must return True if that answer is right",
          "def checker(argumentsGoHere, answerFromSolve):",
          "    pass",
        ];
  return {
    fillIn: [
      banner("#", FILL),
      "# function name must match the find_smallest_failure(...) call below, and must return the answer",
      "def solve(argumentsGoHere):",
      "    pass",
      "",
      ...second,
    ].join("\n"),
    gen: [
      `# Makes one random test. Use the problem's REAL limits: tests start tiny and grow until ${judge} is too slow.`,
      "# Every random choice must come from rand (rand.number, rand.numbers, rand.distinct, ...), never from random.",
      "# A test that breaks a rule you can't build in: raise ValueError, and the shrinker skips it.",
      "def gen_test(rand):",
      indent(pythonGen(items) || "pass"),
      "    # add your own logic here if needed. A test that breaks a rule? Skip it, for example:",
      "    # if sum(A) > 25: raise ValueError",
      `    return [${args}]  # <- same order as the arguments of solve and ${judge}`,
    ].join("\n"),
    // inside an if / a namespace, so an editor can fold all of it into one line
    machinery: `if True:  ${banner("#", HIDDEN)}\n` + indent([
      "import os",
      "import random",
      "import signal",
      "import sys",
      "import math",
      "from collections import defaultdict",
      "from copy import deepcopy",
      "from inspect import signature",
      "from multiprocessing import Pipe",
      "from time import monotonic",
      "",
      PY_RAND,
      "",
      PY_SHRINK_TOP.replaceAll("JUDGE", judge) + PY_JUDGE[judge] + PY_SHRINK_REST.replaceAll("JUDGE", judge).replace("CHECKED", judge === "brute" ? "(brute, values)" : "(checker, values + [None])"),
    ].join("\n")),
    run: [banner("#", RUN), "", `find_smallest_failure(solve, ${judge}, gen_test)`].join("\n"),
  };
}

// ---- C++ ----

const CPP_RAND = String.raw`struct Rand {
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

    void startRandom() {
        replaying = false;
        drawn.clear();
        chosen.clear();
        leaped.clear();
    }

    void startReplay(const vector<long long>& numbers) {
        replay = numbers;
        replaying = true;
        drawn.clear();
    }

    // a number on its own: a length, k, a target, ... (line is filled in by the compiler)
    long long number(long long lo, long long hi, int line = __builtin_LINE()) {
        tie(lo, hi) = near(lo, hi, line, false);
        if (!replaying && focus && line == focus && rng() % 2) lo = hi;  // try the biggest one too, to see if it is too slow
        return pick(lo, hi);
    }

    // a number inside a list, or a weight: big ones never make the test longer
    long long value(long long lo, long long hi, int line = __builtin_LINE()) {
        tie(lo, hi) = near(lo, hi, line, true);
        return pick(lo, hi);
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

    string text(int length, const string& chars) {
        string result;
        for (int i = 0; i < length; i++) result += chars[pick(0, (int)chars.size() - 1)];
        return result;
    }

    // count new numbers from lo to hi, none of them in used (which gets them) and none twice. Each is
    // one entry of drawn. Replayed numbers that are taken move up to the next free one (after hi: from lo)
    vector<long long> fresh(long long lo, long long hi, long long count, unordered_set<long long>& used) {
        vector<long long> out;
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

    vector<long long> distinct(int count, long long lo, long long hi, int line = __builtin_LINE()) {
        tie(lo, hi) = near(lo, hi, line, true, count);
        unordered_set<long long> used;
        return fresh(lo, hi, count, used);
    }

    vector<pair<int, int>> tree(int numNodes, int firstNode) {
        auto label = distinct(numNodes, firstNode, firstNode + numNodes - 1);
        vector<pair<int, int>> edges;
        for (int i = 1; i < numNodes; i++) edges.push_back({label[pick(0, i - 1)], label[i]});
        return edges;
    }

    // no loops or repeated edges, and following the edges as {from, to} never makes a cycle. Pair number
    // j * (j - 1) / 2 + i is nodes {i, j} with i < j
    vector<pair<int, int>> graph(int numNodes, int numEdges, int firstNode, bool connected) {
        auto label = distinct(numNodes, firstNode, firstNode + numNodes - 1);
        vector<long long> used;
        if (connected)  // a random tree first
            for (int i = 1; i < numNodes; i++) used.push_back(1LL * i * (i - 1) / 2 + pick(0, i - 1));
        unordered_set<long long> taken(used.begin(), used.end());
        for (long long e : fresh(0, 1LL * numNodes * (numNodes - 1) / 2 - 1, numEdges - (long long)used.size(), taken)) used.push_back(e);
        sort(used.begin(), used.end());
        vector<pair<int, int>> edges;
        for (long long e : used) {
            long long j = (1 + sqrtl(1.0L + 8.0L * e)) / 2;
            while (j * (j - 1) / 2 > e) j--;
            while ((j + 1) * j / 2 <= e) j++;
            edges.push_back({label[e - j * (j - 1) / 2], label[j]});
        }
        return edges;
    }
};`;

const CPP_SHOW = String.raw`// prints numbers, strings, pairs, and lists of them
template <class T> void show(const T& value);

template <class A, class B> void show(const pair<A, B>& value) {
    cout << "(";
    show(value.first);
    cout << ", ";
    show(value.second);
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
                if (!right) {
                    cout << "brute returned: ";
                    show(expected);
                    cout << endl;
                }`,
  checker: String.raw`                right = apply(checker, tuple_cat(input, make_tuple(answer)));
                if (!right) cout << "checker says that is wrong" << endl;`,
};

const CPP_SHRINK = String.raw`template <class Solve, class Judge, class GenTest>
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
                cout << (*solved ? "JUDGE" : "solve") << " crashed: " << error.what() << endl;
                _exit(*solved ? OTHER_CRASHED : WRONG);
            }
            cout.flush();
            _exit(right ? RIGHT : WRONG);
        }
        int status = 0;
        waitpid(child, &status, 0);
        if (WIFEXITED(status) && (WEXITSTATUS(status) == RIGHT || WEXITSTATUS(status) == WRONG)) return (Result)WEXITSTATUS(status);
        bool slow = WIFSIGNALED(status) && WTERMSIG(status) == SIGALRM;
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
    auto search = [&] {
        double start = now();
        long long tests = 0;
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
                    if (rand.leaped.empty()) return SLOW;
                    rand.noLeaps.insert(rand.leaped.begin(), rand.leaped.end());  // may be the big values, so those stay small from now on
                    continue;
                }
                if (result == WRONG) {
                    numbers = rand.drawn;
                    return FOUND;
                }
                tests++;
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
        while (outcome == NOTHING && now() - start < maxSeconds / 2) {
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
                if (outcome == FOUND || now() - start > maxSeconds / 2) break;
            }
        }
        while (outcome == NOTHING && now() - start < maxSeconds) {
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
        if (tests == 0) {
            cout << "no test could be made and finished: check the limits in genTest, and that JUDGE is fast on tiny tests" << endl;
            return false;
        }
        cout << "no failing test found in " << tests << " tests. Biggest ones tried:\n";
        for (int i = 0; i < (int)tuple_size_v<Test>; i++) cout << "  " << names[i] << ": " << (isList[i] ? "length " : "") << "up to " << reached[i] << endl;
        return false;
    };
    cout << "looking for a failing test, up to " << maxSeconds << " seconds..." << endl;
    if (!search()) return;
    double deadline = now() + maxSeconds;
    auto outOfTime = [&] { return now() > deadline; };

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
        if (!simpler(used, numbers) || check(built, false) != WRONG) return false;
        numbers = used;
        test = built;
        return true;
    };

    // makes one edit that works: move one number toward 0, remove one number, or lower one
    // (it may be a length) and remove one or two after it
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
            if (simpler(used, numbers) && check(built, false) == WRONG) {
                numbers = used;
                test = built;
                return true;
            }
        }
        return false;
    };
    while (!outOfTime() && (shrinkOnce() || simplerRandomTest())) {}

    patience = 0.5;
    cout << "FAILED. Smallest failing test found:\n";
    showTest(test);
    check(test, true);
}`;

const isLong = (it: Ingredient) => /^(vector<)?long long/.test(cppBlock([{ ...it, distinct: false }]));

function cppType(it: Ingredient): string {
  if (it.kind === "number") return isLong(it) ? "long long" : "int";
  if (it.kind === "list") return isLong(it) ? "vector<long long>" : "vector<int>";
  if (it.kind === "string") return "string";
  if (it.kind === "perm") return "vector<int>";
  if (it.kind === "grid") return "vector<string>";
  return it.weighted ? "vector<array<int, 3>>" : "vector<pair<int, int>>";
}

function cppGen(items: Ingredient[]): string {
  const out: string[] = [];
  for (const it of items) {
    const n = it.name, N = cpp(it.len), first = it.zero ? 0 : 1, lo = cpp(it.lo), hi = cpp(it.hi), T = cppType(it);
    if (it.kind === "number") out.push(`${T} ${n} = rand.number(${lo}, ${hi});`);
    else if (it.kind === "list" || it.kind === "perm") {
      if (it.kind === "list" && !it.distinct) {
        out.push(`${T} ${n}(${N});`);
        out.push(`for (auto& x : ${n}) x = rand.value(${lo}, ${hi});`);
      } else {
        const [from, to] = it.kind === "list" ? [lo, hi] : first ? ["1", N] : ["0", `${N} - 1`];
        out.push(`${T} ${n};`);
        out.push(`for (long long x : rand.distinct(${N}, ${from}, ${to})) ${n}.push_back(x);`);
      }
      if (it.kind === "list" && it.sorted) out.push(`sort(${n}.begin(), ${n}.end());`);
    } else if (it.kind === "string") out.push(`${T} ${n} = rand.text(${N}, ${quote(expandChars(it.chars))});`);
    else if (it.kind === "grid") {
      out.push(`${T} ${n}(${N});`);
      out.push(`for (auto& row : ${n}) row = rand.text(${cpp(it.m)}, ${quote(expandChars(it.chars))});`);
    } else {
      const call =
        it.kind === "tree"
          ? `rand.tree(${N}, /*firstNode=*/${first})`
          : `rand.graph(${N}, ${cpp(it.m)}, /*firstNode=*/${first}, /*connected=*/${it.connected})`;
      if (it.weighted) {
        out.push(`${T} ${n};`);
        out.push(`for (auto [node1, node2] : ${call}) ${n}.push_back({node1, node2, (int)rand.value(${lo}, ${hi})});`);
      } else out.push(`${T} ${n} = ${call};`);
    }
  }
  return out.join("\n");
}

export function cppShrinkFile(items: Ingredient[], judge: Judge): ShrinkFile {
  const names = items.map((i) => i.name);
  const args = names.join(", ");
  const params = items.map((it) => `${cppType(it)} ${it.name}`);
  const second =
    judge === "brute"
      ? [
          "// 2. A slow solution you trust. Same inputs and return type, returns the right answer.",
          `long long brute(${params.join(", ")}) {`,
          `    throw logic_error("fill in brute");`,
          "}",
        ]
      : [
          "// 2. Gets the same inputs plus what solve returned. Returns true if that answer is right.",
          "//    Give answerFromSolve the same type solve returns.",
          `bool checker(${[...params, "long long answerFromSolve"].join(", ")}) {`,
          `    throw logic_error("fill in checker");`,
          "}",
        ];
  return {
    fillIn: [
      "#include <bits/stdc++.h>",
      "#include <fcntl.h>",
      "#include <sys/mman.h>",
      "#include <sys/time.h>",
      "#include <sys/wait.h>",
      "#include <unistd.h>",
      "using namespace std;",
      "",
      banner("//", FILL),
      "// Keep the function names. Inputs can be named anything.",
      "",
      "// 1. The solution you're testing. Return the answer, don't print it.",
      "//    Change long long to whatever type your answer is.",
      `long long solve(${params.join(", ")}) {`,
      `    throw logic_error("fill in solve");`,
      "}",
      "",
      ...second,
    ].join("\n"),
    gen: [
      `// Makes one random test. Use the problem's REAL limits: tests start tiny and grow until ${judge} is too slow.`,
      "// Every random choice must come from rand (rand.number, rand.value, rand.distinct, ...), never from rng or rand().",
      "// A test that breaks a rule you can't build in: throw invalid_argument, and the shrinker skips it.",
      "auto genTest = [](auto& rand) {",
      indent(cppGen(items)),
      "    // add your own logic here if needed. A test that breaks a rule? Skip it, for example:",
      '    // if (accumulate(A.begin(), A.end(), 0LL) > 25) throw invalid_argument("too big");',
      `    return make_tuple(${args});  // <- same order as the arguments of solve and ${judge}`,
      "};",
    ].join("\n"),
    machinery: `namespace shrinker {  ${banner("//", HIDDEN)}\n` + indent([
      CPP_RAND,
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
      `    shrinker::findSmallestFailure(solve, ${judge}, genTest, {${names.map((n) => JSON.stringify(n)).join(", ")}});  // the names are only for printing`,
      "}",
    ].join("\n"),
  };
}

// the whole file, which is what gets copied
export const joinShrinkFile = (file: ShrinkFile) => [file.fillIn + "\n\n" + file.gen, file.machinery, file.run].join("\n\n\n") + "\n";
