# maze-blitz-20261209

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hungndp/maze-blitz-20261209/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hungndp/maze-blitz-20261209/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast, exact shortest-path solver for batches of grid mazes, built for make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty. Pure Python 3 standard library, no network, deterministic. For each maze it returns the fewest 4-directional steps from `S` to `E`, or `-1` if `E` is unreachable.

How it stays fast: the whole input is read as bytes once; each maze is laid out once in a flat bytearray padded with a one-cell wall border (so neighbour checks never need bounds tests); open grids are searched from both ends at once (bidirectional BFS, level by level, best meeting in a level wins), while corridor mazes use a level-by-level plain BFS that marks visited cells straight in the grid byte — one check per neighbour and no distance array at all.

## Run it

```sh
python3 main.py < sample.txt
```

In grading, `main.py` reads the batch from `/input/<id>.in` (the only file in `/input`) and writes one answer per maze to `/output/<id>.out`. With no `/input` file present it reads stdin and writes stdout instead, so the public sample check above works unchanged.

Sample input (`sample.txt`):

```text
2
4 5
S.#..
..#..
.#..E
.....
3 3
S#E
###
...
```

Expected output:

```text
8
-1
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
