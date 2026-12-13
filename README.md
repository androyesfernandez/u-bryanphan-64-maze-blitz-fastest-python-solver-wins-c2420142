# u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/androyesfernandez/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/androyesfernandez/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fast exact maze solver (Python 3.13, standard library only). Reads the
single file in `/input/<id>.in` and writes shortest-path lengths
(4-directional, `-1` if unreachable) to `/output/<id>.out`.

Approach: each maze is padded to an odd stride so flat-index parity is
the checkerboard colour, then split into two half-width bitboards (one
big int per colour). A BFS layer is three shifts, a few ORs and an AND
against the colour's unseen mask, which is updated by XOR. Both ends
are probed for a few layers first; the search then commits to one
direction — the narrower frontier, or the shrinking one when a pocket
is suspected — avoiding bidirectional meeting-parity pitfalls. If both
probe frontiers stay at most two cells wide in a large maze, a lazily
compiled corridor solver (Dijkstra over junction heads with degree-2
chain walks) handles serpentine/perfect layouts where per-layer BFS
would need thousands of layers.

## Run

```sh
python3 main.py
```

with the input file placed in `/input/`; the answer file appears in
`/output/` with the same stem.
