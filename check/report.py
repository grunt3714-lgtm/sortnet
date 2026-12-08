#!/usr/bin/env python3
"""Report every network's comparator count and exact correctness.

Used as a step of the `improve` check: it runs on the base tree and on the
candidate tree, and writes a deterministic JSON report to $SWARM_OUT/report.json
(or prints it if $SWARM_OUT is unset). Correctness is exact (the 0/1 principle:
ALL 2^n zero-one inputs, via check/verify.c compiled once with -O2); nothing
is sampled and nothing depends on the clock or the network.

Report shape:
  {"networks": {"2": {"status": "ok"|"not-sorting"|"invalid"|"missing",
                      "count": <int>|null, "detail": <str>|null}, ...},
   "extra_files": [<files in networks/ beyond n2..n24>]}
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NETDIR = os.path.join(ROOT, "networks")
NS = list(range(2, 25))


def compile_verifier():
    tmp = tempfile.mkdtemp(prefix="sortnet-report-")
    exe = os.path.join(tmp, "verify")
    r = subprocess.run(
        ["gcc", "-O2", "-o", exe, os.path.join(ROOT, "check", "verify.c")],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        sys.stderr.write("compiling check/verify.c failed:\n" + r.stderr)
        sys.exit(3)
    return exe


def count_lines(path):
    with open(path) as f:
        return sum(1 for ln in f if ln.strip())


def main():
    exe = compile_verifier()
    nets = {}
    for n in NS:
        path = os.path.join(NETDIR, "n%d.txt" % n)
        if not os.path.isfile(path):
            nets[str(n)] = {"status": "missing", "count": None, "detail": None}
            continue
        count = count_lines(path)
        r = subprocess.run([exe, str(n), path], capture_output=True, text=True)
        if r.returncode == 0:
            nets[str(n)] = {"status": "ok", "count": count, "detail": None}
        elif r.returncode == 1:
            nets[str(n)] = {"status": "not-sorting", "count": count,
                            "detail": r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "does not sort"}
        else:
            nets[str(n)] = {"status": "invalid", "count": None,
                            "detail": r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "invalid file"}
    try:
        extra = sorted(set(os.listdir(NETDIR)) - {"n%d.txt" % n for n in NS})
    except OSError:
        extra = []
    report = {"networks": nets, "extra_files": extra}
    out = os.environ.get("SWARM_OUT")
    text = json.dumps(report, sort_keys=True, indent=1)
    if out:
        with open(os.path.join(out, "report.json"), "w") as f:
            f.write(text)
    else:
        print(text)


if __name__ == "__main__":
    main()