# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![Competition](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/musefireflyy/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![Reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/musefireflyy/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

An exact minimum spanning tree solver for large weighted graphs, written in
Python 3.13 with the standard library only and tuned for CPU time.

## Algorithm

Kruskal: sort every edge by weight, then take edges in order while they join
two different components. The union-find uses iterative path halving (never
recursion, so a 50,000-vertex chain cannot hit the recursion limit) plus
union by size, and the loop stops the moment `n - 1` edges are taken.

Speed comes from keeping the hot paths in C:

- Parsing is one `bytes.split()` plus one `map(int, ...)` pass, then slicing
  rebuilds the three columns and `zip` + `sorted()` builds and sorts the
  `(weight, u, v)` tuples — no per-edge Python loop runs before the sort.
- The sort is a single Timsort on `(weight, u, v)` tuples.
- Both finds are inlined in the main loop (no helper calls).

## Exactness

Python ints throughout. Weights run to `2**62 - 1` and the answer can pass
`2**63`, so nothing is ever cast to float or truncated to 32/53 bits. Loops
are rejected by the find itself, repeated edges are handled naturally, and a
graph with fewer than `n - 1` edges is answered `-1` without sorting.

## Contract

`main.py` reads the single graph in `<input>/<id>.in` and writes one line —
the exact MST total, or `-1` when the graph is not connected — to
`<output>/<id>.out`. Input/output dirs come from `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` when the driver sets them, else the literal `/input`
and `/output` the server grading uses.

## Verification

- All 7 public examples match their references byte-identical, including the
  practice test (17,600 vertices, 50,600 edges).
- Stress-tested at max scale (50,000 vertices / 100,000 edges) and on
  dense, long-chain, star, disconnected, and equal-weight shapes — every
  answer matches an independent Prim (heapq) implementation, including
  answers past `2**63`.
- Output is byte-identical across repeated runs.
