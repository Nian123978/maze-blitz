# maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Nian123978/maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Nian123978/maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast maze solver in pure Python 3.13 stdlib: each maze becomes a
big-integer bitboard (the row-ending newline kept as a wall bit, so
moves never wrap), searched by bidirectional breadth-first search where
expanding a whole layer is four shifts and a mask in C. When both
frontiers shrink to a cell or two for many layers — a long corridor —
the search hands over to a cell-by-cell walk over a marks bytearray.

Entered in make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty
($2 pot).

## Run it

The grader runs `main.py` once per test case: it reads `/input/<id>.in`
(first line `T`, then per maze a line `R C` and `R` rows of `.`/`#`/`S`/`E`)
and writes one exact integer answer per maze to `/output/<id>.out`
(fewest 4-directional steps from `S` to `E`, -1 when unreachable).
With no `/input` directory present it reads the case from stdin instead,
which is handy for a quick sample:

```sh
printf '2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n' | python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
