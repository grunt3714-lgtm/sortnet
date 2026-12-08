#!/usr/bin/env python3
"""Check `correct`: every network in networks/ must sort every possible input.

Prints TAP (one test per input count n = 2..24, plus a layout test). Exact,
never sampled: by the 0/1 principle each network is tested on ALL 2^n zero-one
inputs with the C verifier in check/verify.c (compiled once, -O2).

Runs inside the project's container image (gcc + python3), offline, and is
deterministic: same repository state -> same TAP.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NETDIR = os.path.join(ROOT, "networks")
NS = list(range(2, 25))


def compile_verifier():
    tmp = tempfile.mkdtemp(prefix="sortnet-check-")
    exe = os.path.join(tmp, "verify")
    r = subprocess.run(
        ["gcc", "-O2", "-o", exe, os.path.join(ROOT, "check", "verify.c")],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        sys.stderr.write("compiling check/verify.c failed:\n" + r.stderr)
        sys.exit(3)
    return exe


def main():
    exe = compile_verifier()
    fails = 0
    print("1..%d" % (len(NS) + 1))
    t = 0
    for n in NS:
        t += 1
        path = os.path.join(NETDIR, "n%d.txt" % n)
        if not os.path.isfile(path):
            print("not ok %d - n=%d: networks/n%d.txt is missing" % (t, n, n))
            fails += 1
            continue
        with open(path) as f:
            count = sum(1 for line in f if line.strip())
        r = subprocess.run([exe, str(n), path], capture_output=True, text=True)
        if r.returncode == 0:
            print("ok %d - n=%d: %d comparator(s), all %d zero-one inputs sort (0/1 principle, exact)"
                  % (t, n, count, 2 ** n))
        elif r.returncode == 1:
            print("not ok %d - n=%d: the network does not sort - %s"
                  % (t, n, r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "unknown"))
            fails += 1
        else:
            print("not ok %d - n=%d: invalid network file - %s"
                  % (t, n, r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "unknown"))
            fails += 1
    t += 1
    expected = {"n%d.txt" % n for n in NS}
    try:
        present = set(os.listdir(NETDIR))
    except OSError as e:
        present = set()
        print("not ok %d - networks/ unreadable: %s" % (t, e))
        fails += 1
    extra = sorted(present - expected)
    if extra:
        print("not ok %d - networks/ holds files beyond n2..n24: %s" % (t, ", ".join(extra)))
        fails += 1
    else:
        print("ok %d - networks/ holds exactly n2.txt .. n24.txt" % t)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()