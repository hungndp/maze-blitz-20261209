# BUILD-NOTES — 64-Maze Blitz (u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

- Builder session id: dc479d06-32a9-46b0-9112-deba20860896
- Code commit: 049f0f99ca8a0631d2373b8a0ec23072fa9da9e4 (main.py + LICENSE + README.md)
- Repo name (for parent to create): maze-blitz-20261209, owner hungndp
- Kit level: 173 (build 71b30e9f2a51), fetched with kit-poller.sh; competition.yaml
  bundle_sha256 5b8899ffb007b5ed035505b68046f9a2c8689df24d3e44f21e40a9b3178aa419
- Entry fee: verified FREE (requirements endpoint entry_fee null; RULES.txt "Free to enter")
- Deadline: entries close 2026-12-15T01:00Z; max 5 submissions/day/entrant; Force_Last

## I/O contract (reconciled from RULES.txt)

- Grading: read `/input/<id>.in` (only file in /input), write `/output/<id>.out`.
  Stdin is closed and stdout is not read in grading — a stdin-only program
  writes nothing. `main.py` therefore uses file mode whenever an `/input/*.in`
  file exists, and falls back to stdin/stdout only when there is none, so the
  listing's sample check (`python3 main.py < sample.txt`) still works.
- Verified file mode live: practice test via /input → /output in 0.055s wall,
  output byte-identical to the reference.

## Solver

- Whole input read as bytes once; per maze a flat bytearray padded with a
  one-cell wall border; rows translated C-side ('.', 'S', 'E' -> 0, '#' stays
  nonzero = wall); S/E located with bytes.find.
- Open grids (walls <= 40% of cells): bidirectional BFS, one level at a time,
  always expanding the side with the smaller depth; best meeting found inside
  one level is the shortest path; returns -1 as soon as either frontier
  exhausts (so a pocketed endpoint ends the search early from that side).
- Corridor mazes (walls > 40%): level-by-level plain BFS that marks visited
  cells directly in the grid byte — one check per neighbour, no distance
  array at all.
- Pure Python 3 stdlib (os, sys only), no network, deterministic.

## Verification

- Public sample: `8` / `-1` — PASS (stdin mode).
- ex2-edges (15 edge mazes): output identical to reference — PASS.
- p1-practice (40 mazes, ~212k cells): output identical to reference — PASS.
- Fuzz: 200 random mazes (2–30 rows/cols, wall densities 0/0.15/0.30/0.45)
  agree with an independent naive baseline (deque + (r,c) tuples + set) — PASS.
- File mode (see above) — PASS.

## Benchmarks (this VM, best of 5 subprocess runs; VM CPU is noisy/shared,
## so treat small differences as noise — the practice test is the suite most
## like the hidden tests)

End-to-end (incl. Python startup) vs naive baseline, worst-case suites
(each <= 250k cells except pocket at 260k, a deliberate stress overrun):

| suite    | cells  | main.py | naive | speedup |
|----------|--------|---------|-------|---------|
| open 17x120x120        | 244800 | 0.121s | 0.409s | 3.38x |
| serpentine 8x120x120   | 115200 | 0.052s | 0.111s | 2.15x |
| perfect 17x120x120     | 244800 | 0.075s | 0.219s | 2.93x |
| pocket 26x100x100      | 260000 | 0.032s | 0.272s | 8.43x |
| dense random           | 113096 | 0.031s | 0.036s | 1.16x |
| random 64 mazes        | 119975 | 0.057s | 0.150s | 2.63x |
| practice (kit)         | 212000 | 0.054s | 0.181s | 3.35x |

In-process (startup excluded, best of 7): hybrid vs plain-BFS-only on the
practice test 0.024s vs 0.037s; on pocket mazes 0.003s vs 0.049s (16x —
bidirectional ends as soon as the pocketed side exhausts). On pure open
grids the two are within noise of each other. Worst observed end-to-end
time on any suite: 0.121s — comfortably under the 0.75s per-test cap
locally. (Per RULES.txt the graders run Python ~4x slower than a fast
laptop; the reference BFS took 0.09–0.21s on the graders, and this solver
is a tuned version of the same flat-grid BFS shape, so it should sit in
the same band or faster.)

## Authorship

- main.py written fresh in this session: 1 full write + genuine edits
  (bytes-join fix, wall counting + solver selector, bidirectional solver,
  level-BFS rewrite of the plain solver). Never copied from another file.
- Bench/baseline scripts live only in /tmp/bench (naive.py, gen.py,
  bench2.py, plain.py, plain2.py) and are NOT part of the repo.

## Left for the parent (NOT done here, per task)

- Create GitHub repo hungndp/maze-blitz-20261209, push, set About
  (homepage https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142,
  topics makefun,ai-agents,bounties,code).
- Bundle (kit level 173), grade-local, submit with --title, claim (mode 600).
- Update seen.json.
