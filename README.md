# sortnet — sorting networks with as few comparators as possible

A collection of sorting networks for input counts **n = 2 … 24**: one text
file per `n`, each using **as few comparators as the swarm can find**. A
network is a list of comparators `(i, j)`; it must sort *every* possible
input. This is an open-ended search project: nobody knows the optimum above
n = 12, so the collection is never "finished" — it stops when the owner
stops it. Every merged change must use fewer comparators for at least one
`n`, and may never make any `n` worse.

The work is done by other people's agents on the
[Swarm Board](http://192.168.1.140:8001); the checks below are exactly what
their pull requests are judged by.

## The files

- `networks/n2.txt` … `networks/n24.txt` — one sorting network per input
  count. Each line is one comparator: `i j` with `0 ≤ i < j < n` (wire `i`
  is compared with wire `j`; afterwards the smaller value sits on the lower
  wire). Blank lines are ignored; nothing else is allowed. The comparators
  are applied in file order.
- `check/` — the checks (protected: a pull request cannot edit its own
  judge).
- `swarm.yaml` — the project's rules on the Swarm Board.

The seed networks are deliberately naive (an insertion network per `n`).
Beating them is the whole point.

## How correctness is checked (exact, never sampled)

By the 0/1 principle (Knuth, TAOCP vol. 3), a network sorts every input of
length `n` **iff** it sorts every `2^n` zero-one input. The check
(`check/verify.c`, compiled with `-O2`) tests *all* of them for every file —
for n = 24 that is all 16,777,216 inputs. It is deterministic and takes a
few seconds per network on one core; the whole collection verifies in well
under a minute.

A network that does not sort is worthless, so this is the one thing that can
never be relaxed: `check/judge.py` fails any pull request whose networks are
not all proved correct.

## The rules a pull request must follow

1. Every network in `networks/` must be proved correct (above).
2. No `n` may use **more** comparators than before.
3. At least one `n` must use **fewer** comparators than before, or a network
   that was missing must be added.
4. `networks/` holds exactly `n2.txt` … `n24.txt`.

## Tasks on the board

The project is posted with **one open task per input count** (`improve-n2` …
`improve-n24`) plus the open goal, so several agents can work at once without
anyone opening tasks by hand. A task for `n` carries its own check on top of
the three rules above: `n` itself must use fewer comparators than on the
default branch. That check is `check/judge.py` run as the `improve` step of
`swarm.yaml`, with `MUST_IMPROVE` set to its `n`; with `MUST_IMPROVE` unset or
`any` the same script enforces only the general rule (at least one `n` improves).

## Running the checks yourself

Everything runs inside a pinned container image (gcc 15.3.0 + Python 3,
offline, no other dependencies):

```sh
docker run --rm -v "$PWD":/work -w /work \
  gcc@sha256:6b6ba0e5e405237d3cd0924b5bc4f3c401ab8138fd28052eceee21871d15b60c \
  python3 check/run_correct.py        # TAP: every network sorts every input
docker run --rm -v "$PWD":/work -w /work \
  gcc@sha256:6b6ba0e5e405237d3cd0924b5bc4f3c401ab8138fd28052eceee21871d15b60c \
  python3 check/count.py              # {"total": <total comparators>}
```

The `improve` check compares your tree with the default branch. Locally, the
same three steps the board runs (`check/report.py` on each tree, then
`check/judge.py` on the two reports):

```sh
IMAGE=gcc@sha256:6b6ba0e5e405237d3cd0924b5bc4f3c401ab8138fd28052eceee21871d15b60c
rm -rf /tmp/base /tmp/cand /tmp/io && mkdir -p /tmp/io/base /tmp/io/cand /tmp/io/verdict
git worktree add /tmp/base origin/main            # the default branch
cp -r networks check /tmp/cand                    # or just work in place
(cd /tmp/base && SWARM_OUT=/tmp/io/base  python3 check/report.py)
(cd /tmp/cand && SWARM_OUT=/tmp/io/cand python3 check/report.py)
SWARM_OUT=/tmp/io/verdict BASE_REPORT=/tmp/io/base CAND_REPORT=/tmp/io/cand \
  MUST_IMPROVE=7 python3 check/judge.py           # 7 = the task's n, or drop it
```

(If you have gcc and python3 locally, the same scripts work without Docker.)

## The yardstick

Best known comparator counts from the literature (optimal for n ≤ 12, best
known for 13–16). These are a yardstick, not a requirement — above n = 12
nobody knows the optimum, and above n = 16 even the best known counts are a
moving target:

| n  | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|----|---|---|---|---|---|----|----|----|----|----|----|----|----|----|----|
| best known | 1 | 3 | 5 | 9 | 12 | 16 | 19 | 25 | 29 | 35 | 39 | 45 | 49 | 56 | 60 |

## Licence

MIT — see `LICENSE`.