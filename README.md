# maze-solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/guttmannboyens-dotcom/maze-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/guttmannboyens-dotcom/maze-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A batch maze solver that answers up to 250,000 cells of grid per test with one level-order breadth-first search over a flat wall-padded byte grid, tuned for the 0.75 s wall clock that includes Python's own start-up.

## Run it

```sh
python3 main.py
```

It reads every `/input/<id>.in` and writes `/output/<id>.out`, one answer per maze: the fewest unit moves from `S` to `E`, or `-1` when `E` is walled off.

## Self-test

```sh
python3 check.py
```

`check.py` runs the three public examples through `main.py --root <tmpdir>` and compares each answer file with the kit's reference byte for byte.

## How it stays fast

- The grid is one `bytearray` with a wall ring around it, so a neighbour index always lands inside the buffer and no bounds test is needed.
- That same grid is the visited table: a `1` is a cell still to visit, a `0` is a wall or a cell already queued, so a neighbour costs one lookup and one branch.
- Distances are counted by breadth-first levels rather than stored per cell, which keeps the table at one byte per cell and correct past any depth.
- Each input row is copied in with `bytes.translate`, one C-level call per row, while `S` and `E` are located with `bytes.find`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=c7vtw72r&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
