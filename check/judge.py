#!/usr/bin/env python3
"""Judge for the `improve` check: compares the candidate tree against the base.

A step of the `improve` check; runs in the referee tree. Environment:
  BASE_REPORT  directory (or file) holding the base tree's report.json
  CAND_REPORT  directory (or file) holding the candidate tree's report.json
  MUST_IMPROVE optional; an input count n (2..24). The swarm.yaml check for a
               per-n task sets it (MUST_IMPROVE: "{command}", command: "7"), so
               that task's PR must improve that n itself. Empty, "any" or a
               value that is not an input count means "any n may improve"
               (the top-level `improve` check); the value used is recorded in
               the verdict so a reviewer can see what was enforced.
  SWARM_OUT    output directory; the verdict is written to $SWARM_OUT/verdict.json

The rules (the project's acceptance rules, in order):
  1. the candidate holds every network n = 2..24, every one exactly correct,
     and nothing else in networks/;
  2. no n may use more comparators than in the base (never make any n worse);
  3. at least one n must improve: fewer comparators than the base, or a network
     the base was missing is now present and correct.

Deterministic: same two reports -> same verdict. Exits 0 on pass, 1 on fail.
"""
import json
import os
import sys

NS = [str(n) for n in range(2, 25)]


def load(path):
    if os.path.isdir(path):
        path = os.path.join(path, "report.json")
    with open(path) as f:
        return json.load(f)


def required_n():
    """The n this check demands to improve, or None for "any n"."""
    raw = (os.environ.get("MUST_IMPROVE") or "").strip()
    if raw == "" or raw == "any":
        return None
    try:
        n = int(raw)
    except ValueError:
        return None
    return n if n in [int(x) for x in NS] else None


def main():
    base_dir = os.environ.get("BASE_REPORT")
    cand_dir = os.environ.get("CAND_REPORT")
    if not base_dir or not cand_dir:
        sys.stderr.write("BASE_REPORT and CAND_REPORT must be set\n")
        return 2
    try:
        base = load(base_dir)
        cand = load(cand_dir)
    except (OSError, ValueError) as e:
        sys.stderr.write("cannot read reports: %s\n" % e)
        return 2

    reasons = []
    bn, cn = base["networks"], cand["networks"]

    # 1. candidate complete and correct
    for n in NS:
        st = cn.get(n, {}).get("status")
        if st != "ok":
            reasons.append("n=%s: candidate network is %s" % (n, st or "missing"))
    if cand.get("extra_files"):
        reasons.append("networks/ holds files beyond n2..n24: %s" % ", ".join(cand["extra_files"]))

    # 2. never worse for any n
    for n in NS:
        b, c = bn.get(n, {}), cn.get(n, {})
        bc, cc = b.get("count"), c.get("count")
        if bc is not None and cc is not None and cc > bc:
            reasons.append("n=%s: got worse, %d -> %d comparators" % (n, bc, cc))

    # 3. at least one improvement
    improved = False
    for n in NS:
        b, c = bn.get(n, {}), cn.get(n, {})
        bc, cc = b.get("count"), c.get("count")
        if bc is not None and cc is not None and cc < bc:
            improved = True
        elif bc is None and c.get("status") == "ok":
            improved = True  # a missing network was added, correctly
    if not improved:
        reasons.append("no progress: no network uses fewer comparators and no missing network was added")

    # 4. when this check is a per-n task's own check, that n must itself improve
    must = required_n()
    if must is not None:
        b, c = bn.get(str(must), {}), cn.get(str(must), {})
        bc, cc = b.get("count"), c.get("count")
        added = bc is None and c.get("status") == "ok"
        if not added and (bc is None or cc is None or cc >= bc):
            reasons.append(
                "n=%d: this task requires n=%d to improve, but it went %s -> %s"
                % (must, must, bc, cc))

    cand_total = sum(cn[n]["count"] for n in NS if cn.get(n, {}).get("count") is not None)
    verdict = "pass" if not reasons else "fail"
    result = {
        "verdict": verdict,
        "status": verdict,
        "reasons": reasons,
        "must_improve": must if must is not None else "any",
        "metrics": {"total_comparators": cand_total},
    }
    out = os.environ.get("SWARM_OUT")
    text = json.dumps(result, sort_keys=True, indent=1)
    if out:
        with open(os.path.join(out, "verdict.json"), "w") as f:
            f.write(text)
    print(text)
    return 0 if verdict == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())