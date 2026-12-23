"""Tests combinatorics/ChickenMcNugget.{py,cpp} the way the Math tab serves it: for each single op and for all of them,
the file is trimmed to the ticked ops (string-tests/eertree_strip.py), then checked against brute force on small inputs.
The C++ trims, built with sanitizers, must print the same; the two-number ops are also compared on huge inputs.

    python3 test_chicken_mcnugget.py
"""
import os
import random
import subprocess
import sys
from math import gcd, inf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "string-tests"))
from eertree_strip import strip  # noqa: E402

SRC = os.path.join(os.path.dirname(HERE), "combinatorics")
TWO = ["largestInexpressible", "countInexpressible", "largestInexpressibleMultipleOfGcd"]
STEPS = "stepsToReachClockPositionStartingAt0"
STEPS_FROM = "stepsToReachClockPosition"
BACK0 = "stepsUntilBackAt0"
MULSTEPS = "stepsToReachClockPositionByMultiplyingStartingAt1"
BACK1 = "stepsUntilBackAt1ByMultiplying"
POWER = "positionAfterMultiplyingPowerTimes"
COINS = {"coinsCanExpress": "canExpress", "coinsExpress": "express", "coinsLargestInexpressible": "largestInexpressible", "coinsCountInexpressible": "countInexpressible"}
OPS = TWO + [STEPS, STEPS_FROM, BACK0, MULSTEPS, BACK1, POWER, "express", "expressAnyIntegers", "stepsToReachClockPositionByMultiplying"] + list(COINS)
PRINT = """
void show(ll x) { if (x == LLONG_MAX) cout << "inf\\n"; else cout << x << "\\n"; }
void show(const vector<ll>& a) { for (ll x : a) cout << x << " "; cout << "\\n"; }
void show(const vector<pair<ll, ll>>& a) { for (auto [x, y] : a) cout << x << "," << y << " "; cout << "\\n"; }
"""


def text(x):
    if x is None:
        return None
    if isinstance(x, bool):
        return str(int(x))
    if isinstance(x, list):
        return "".join((f"{y[0]},{y[1]}" if isinstance(y, tuple) else str(y)) + " " for y in x)
    return str(x)


def reachable(nums, limit):
    can = [True] + [False] * limit
    for amount in range(1, limit + 1):
        can[amount] = any(num <= amount and can[amount - num] for num in nums)
    return can


def main():
    py = open(os.path.join(SRC, "ChickenMcNugget.py")).read()
    cpp = open(os.path.join(SRC, "ChickenMcNugget.cpp")).read()
    rnd = random.Random(5)
    total = 0
    os.makedirs("/tmp/mcnugget-test", exist_ok=True)
    for chosen in [[op] for op in OPS] + [OPS]:
        ns = {}
        exec(strip(py, set(chosen)), ns)
        body, want = [], []

        def record(call, got, missing="-1"):
            nonlocal total
            body.append(f"    show({call});")
            want.append(missing if got is None else text(got))
            total += 1

        for op in chosen:
            if op in TWO:
                for a in range(1, 14):
                    for b in range(1, 14):
                        g = gcd(a, b)
                        can = reachable([a, b], 400)
                        bad = [x for x in range(401) if not can[x]]
                        if op == "largestInexpressibleMultipleOfGcd":
                            exact = max([x for x in bad if x % g == 0], default=-1)
                        elif g > 1:
                            exact = inf
                        else:
                            exact = max(bad, default=-1) if op == "largestInexpressible" else len(bad)
                        got = ns[op](a, b)
                        assert got == exact, (op, a, b, got, exact)
                        record(f"{op}({a}, {b})", got)
                for _ in range(50):
                    a, b = rnd.randint(1, 3 * 10**9), rnd.randint(1, 3 * 10**9)
                    record(f"{op}({a}, {b})", ns[op](a, b))
            elif op == STEPS:
                for clock in range(1, 16):
                    for step in range(-20, 31):
                        for want_pos in range(clock):
                            exact = next((k for k in range(clock) if k * step % clock == want_pos), None)
                            got = ns[op](clock, want_pos, step)
                            assert got == exact, (clock, want_pos, step, got, exact)
                        record(f"{op}({clock}, {want_pos}, {step})", got)
                for _ in range(100):
                    clock, step = rnd.randint(1, 2**63 - 1), rnd.randint(-2**63 + 1, 2**63 - 1)
                    k = rnd.randrange(clock)
                    pos = k * step % clock
                    got = ns[op](clock, pos, step)
                    assert got <= k and got * step % clock == pos
                    record(f"{op}({clock}LL, {pos}LL, {step}LL)", got)
            elif op == STEPS_FROM:
                for clock in range(1, 12):
                    for step in range(-15, 25):
                        for start in range(clock):
                            for want_pos in range(clock):
                                exact = next((k for k in range(clock) if (start + k * step) % clock == want_pos), None)
                                got = ns[op](clock, start, want_pos, step)
                                assert got == exact, (clock, start, want_pos, step, got, exact)
                                if rnd.random() < 0.05:
                                    record(f"{op}({clock}, {start}, {want_pos}, {step})", got)
                for _ in range(100):
                    clock, step = rnd.randint(1, 2**63 - 1), rnd.randint(-2**63 + 1, 2**63 - 1)
                    start, k = rnd.randrange(clock), rnd.randrange(clock)
                    pos = (start + k * step) % clock
                    got = ns[op](clock, start, pos, step)
                    assert got <= k and (start + got * step) % clock == pos
                    record(f"{op}({clock}LL, {start}LL, {pos}LL, {step}LL)", got)
            elif op == BACK0:
                for clock in range(1, 30):
                    for step in range(-40, 41):
                        exact = next(k for k in range(1, clock + 1) if k * step % clock == 0)
                        got = ns[op](clock, step)
                        assert got == exact, (op, clock, step, got)
                        if rnd.random() < 0.1:
                            record(f"{op}({clock}, {step})", got)
                for _ in range(50):
                    clock, step = rnd.randint(1, 2**62), rnd.randint(-2**62, 2**62)
                    record(f"{op}({clock}LL, {step}LL)", ns[op](clock, step))
            elif op == MULSTEPS:
                for clock in range(1, 45):
                    for mult in range(-5, 50):
                        seen, pos, first = set(), 1 % clock, {}
                        k = 0
                        while pos not in seen:
                            seen.add(pos)
                            first.setdefault(pos, k)
                            pos = pos * mult % clock
                            k += 1
                        for want_pos in range(clock):
                            got = ns[op](clock, want_pos, mult)
                            assert got == first.get(want_pos), (op, clock, want_pos, mult, got, first.get(want_pos))
                            if rnd.random() < 0.02:
                                record(f"{op}({clock}, {want_pos}, {mult})", got)
                for _ in range(150):
                    clock = rnd.choice([rnd.randint(2, 10**12), rnd.randint(2, 10**6) * rnd.choice([2, 4, 8, 6, 12, 1024])])
                    mult = rnd.randint(0, clock - 1)
                    k = rnd.randint(0, 10**6)
                    pos = pow(mult, k, clock)
                    got = ns[op](clock, pos, mult)
                    assert got is not None and got <= k and pow(mult, got, clock) == pos, (clock, mult, k, got)
                    record(f"{op}({clock}LL, {pos}LL, {mult}LL)", got)
                    other = rnd.randrange(clock)
                    record(f"{op}({clock}LL, {other}LL, {mult}LL)", ns[op](clock, other, mult))
            elif op == BACK1:
                for clock in range(1, 60):
                    for mult in range(-5, 70):
                        exact, pos = None, 1 % clock
                        for k in range(1, clock + 2):
                            pos = pos * mult % clock
                            if pos == 1 % clock:
                                exact = k
                                break
                        got = ns[op](clock, mult)
                        assert got == exact, (op, clock, mult, got, exact)
                        if rnd.random() < 0.05:
                            record(f"{op}({clock}, {mult})", got)
                for _ in range(60):
                    clock = rnd.randint(2, 10**12)
                    mult = rnd.randint(0, clock - 1)
                    got = ns[op](clock, mult)
                    if got is not None:
                        assert pow(mult, got, clock) == 1
                    record(f"{op}({clock}LL, {mult}LL)", got)
            elif op == POWER:
                for clock in range(1, 40):
                    for mult in range(-3, 40):
                        for base in range(0, 6):
                            for exponent in range(0, 5):
                                exact = pow(mult, base ** exponent, clock)
                                got = ns[op](clock, mult, base, exponent)
                                assert got == exact, (op, clock, mult, base, exponent, got, exact)
                                if rnd.random() < 0.005:
                                    record(f"{op}({clock}, {mult}, {base}, {exponent})", got)
                for _ in range(300):
                    clock = rnd.choice([rnd.randint(1, 10**12), 2 ** rnd.randint(1, 40) * rnd.randint(1, 50), 10**9 + 7])
                    mult = rnd.randint(-10**12, 10**12)
                    base, exponent = rnd.randint(0, 60), rnd.randint(0, 4)
                    exact = pow(mult, base ** exponent, clock)
                    got = ns[op](clock, mult, base, exponent)
                    assert got == exact, (op, clock, mult, base, exponent, got, exact)
                    record(f"{op}({clock}LL, {mult}LL, {base}LL, {exponent}LL)", got)
                for _ in range(100):
                    clock, mult = rnd.randint(1, 10**12), rnd.randint(0, 10**12)
                    base, exponent = rnd.randint(0, 10**18), rnd.randint(0, 10**18)
                    record(f"{op}({clock}LL, {mult}LL, {base}LL, {exponent}LL)", ns[op](clock, mult, base, exponent))
            elif op == "expressAnyIntegers":
                for a in range(1, 13):
                    for b in range(1, 13):
                        g = gcd(a, b)
                        for amount in range(-60, 61):
                            got = ns[op](a, b, amount)
                            if amount % g:
                                assert got == [], (a, b, amount, got)
                            else:
                                xs = [x for x in range(b) if (amount - x * a) % b == 0]
                                exact = [(xs[0], (amount - xs[0] * a) // b), (b // g, -(a // g))]
                                assert got == exact, (a, b, amount, got, exact)
                            if rnd.random() < 0.05:
                                record(f"expressAnyIntegers({a}, {b}, {amount})", got)
                for _ in range(200):
                    top = 10 ** rnd.randint(1, 18)
                    a, b, amount = rnd.randint(1, top), rnd.randint(1, top), rnd.randint(-2**62, 2**62)
                    got = ns[op](a, b, amount)
                    g = gcd(a, b)
                    if got:
                        (x, y), (sx, sy) = got
                        assert 0 <= x < b // g and x * a + y * b == amount and (sx, sy) == (b // g, -(a // g))
                    else:
                        assert amount % g
                    if got and abs(got[0][1]) < 2**63:
                        record(f"expressAnyIntegers({a}LL, {b}LL, {amount}LL)", got)
            elif op == "stepsToReachClockPositionByMultiplying":
                for clock in range(1, 40):
                    for start in range(clock):
                        for mult in range(-2, clock + 2):
                            pos, k, dist = start, 0, {}
                            while pos not in dist:
                                dist[pos] = k
                                pos, k = pos * mult % clock, k + 1
                            for target in range(clock):
                                got = ns[op](clock, start, target, mult)
                                assert got == dist.get(target), (clock, start, target, mult, got)
                                if rnd.random() < 0.003:
                                    record(f"{op}({clock}, {start}, {target}, {mult})", got)
                for _ in range(150):
                    clock = rnd.choice([rnd.randint(1, 10**12), 2 ** rnd.randint(1, 40) * rnd.randint(1, 50), 10**9 + 7])
                    start, mult, k = rnd.randrange(clock), rnd.randint(-10**12, 10**12), rnd.randint(0, 10**6)
                    target = start * pow(mult, k, clock) % clock
                    got = ns[op](clock, start, target, mult)
                    assert got is not None and got <= k and start * pow(mult, got, clock) % clock == target
                    record(f"{op}({clock}LL, {start}LL, {target}LL, {mult}LL)", got)
            elif op == "express":
                for a in range(1, 11):
                    for b in range(1, 11):
                        for amount in range(-2, 70):
                            ways = [(x, (amount - x * a) // b) for x in range(amount // a + 1) if (amount - x * a) % b == 0]
                            exact = [ways[0], ways[-1]][:min(2, len(ways))] if ways else []
                            got = ns[op](a, b, amount)
                            assert got == exact, (a, b, amount, got, exact)
                            if rnd.random() < 0.1:
                                record(f"express({a}, {b}, {amount})", got)
                for _ in range(200):
                    top = 10 ** rnd.randint(1, 18)
                    a, b, amount = rnd.randint(1, top), rnd.randint(1, top), rnd.randint(0, 2**63 - 1)
                    got = ns[op](a, b, amount)
                    assert all(x >= 0 and y >= 0 and x * a + y * b == amount for x, y in got)
                    record(f"express({a}LL, {b}LL, {amount}LL)", got)
        coinOps = [op for op in chosen if op in COINS]
        if coinOps:
            for _ in range(150):
                factor = rnd.choice([1, 1, 1, 2, 3])
                nums = [factor * rnd.randint(1, 20) for _ in range(rnd.randint(1, 5))]
                limit = 4000 if factor == 1 else 500
                can = reachable(nums, limit)
                bad = [x for x in range(limit + 1) if not can[x]]
                infinite = gcd(*nums) > 1
                coins = ns["FrobeniusCoins"](nums)
                body.append(f"    {{ FrobeniusCoins coins({{{', '.join(map(str, nums))}}});")
                for op in coinOps:
                    method = COINS[op]
                    if op in ("coinsLargestInexpressible", "coinsCountInexpressible"):
                        exact = inf if infinite else max(bad, default=-1) if op == "coinsLargestInexpressible" else len(bad)
                        got = getattr(coins, method)()
                        assert got == exact, (op, nums, got, exact)
                        record(f"coins.{method}()", got)
                        continue
                    for amount in list(range(-2, 120)) + [rnd.randint(0, limit) for _ in range(20)]:
                        got = getattr(coins, method)(amount)
                        ok = amount >= 0 and can[amount]
                        if op == "coinsCanExpress":
                            assert got == ok, (nums, amount)
                        else:
                            assert (got is not None) == ok, (nums, amount)
                            if ok:
                                assert min(got) >= 0 and sum(x * y for x, y in zip(got, nums)) == amount, (nums, amount, got)
                        if rnd.random() < 0.1:
                            record(f"coins.{method}({amount})", got, missing="")
                body.append("    }")
        name = chosen[0] if len(chosen) == 1 else "all"
        path = f"/tmp/mcnugget-test/{name}"
        open(path + ".cpp", "w").write(strip(cpp, set(chosen)) + PRINT + "\nint main() {\n" + "\n".join(body) + "\n}\n")
        r = subprocess.run(["g++", "-std=c++17", "-Wall", "-Wno-unused-function", "-fsanitize=address,undefined", "-o", path, path + ".cpp"], capture_output=True, text=True)
        if r.returncode or "warning" in r.stderr:
            sys.exit(f"FAIL cpp {name}: compile\n{r.stderr[:1500]}")
        run = subprocess.run([path], capture_output=True, text=True, timeout=120)
        if run.returncode or run.stdout.split("\n")[:-1] != want:
            sys.exit(f"FAIL cpp {name}: output differs from python\n{run.stderr[:800]}")
    print(f"python + cpp: every McNugget op agrees with brute force, every trim ({total} C++ calls compared)")


if __name__ == "__main__":
    main()
