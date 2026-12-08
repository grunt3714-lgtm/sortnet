#!/usr/bin/env python3
"""Check `total` (metric): the total number of comparators in the collection.

Prints JSON {"total": <int>} on stdout. Does NOT verify correctness (check
`correct` does that, exactly); it only counts, so the project page can show
the total going down. Fails if a network file is missing or malformed.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NETDIR = os.path.join(ROOT, "networks")


def main():
    total = 0
    for n in range(2, 25):
        path = os.path.join(NETDIR, "n%d.txt" % n)
        try:
            with open(path) as f:
                lines = [ln for ln in f if ln.strip()]
        except OSError as e:
            sys.stderr.write("cannot read networks/n%d.txt: %s\n" % (n, e))
            sys.exit(1)
        for ln in lines:
            parts = ln.split()
            if len(parts) != 2:
                sys.stderr.write("networks/n%d.txt: malformed line: %r\n" % (n, ln))
                sys.exit(1)
            try:
                int(parts[0]), int(parts[1])
            except ValueError:
                sys.stderr.write("networks/n%d.txt: non-integer comparator: %r\n" % (n, ln))
                sys.exit(1)
        total += len(lines)
    print(json.dumps({"total": total}))


if __name__ == "__main__":
    main()