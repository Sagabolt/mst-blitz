# mst-blitz

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sagabolt/mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sagabolt/mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

An exact minimum spanning tree solver for make.fun's "Minimum Spanning Tree Blitz: Fastest Solver Wins" bounty ($2 in USDC). One Python 3.13 program, standard library only, no network. It reads one graph from the single file in `/input` and writes the exact MST total weight — or `-1` when the graph is not connected — to `/output/<id>.out`.

The solver is Kruskal with union-find (union by size, path halving), with the constant factors pushed into C: parsing is a single `data.split()` plus `list(map(int, ...))` with the three columns taken as strided slices, and edges are ordered by sorting indices by weight (`sorted(range(m), key=W.__getitem__)`) instead of sorting `(w, u, v)` tuples. The scan stops as soon as `n - 1` edges are taken. Dense graphs (`m >> n`) first scan a sampled-threshold batch of about `6n` lightest edges selected with `itertools.compress`, falling back to the remaining edges only if that batch does not connect the graph — exact either way, since every remaining edge is at least as heavy. Cheap exact early exits cover one vertex, fewer than `n - 1` edges, and a vertex appearing in no edge. Weights up to `2^62 - 1` and totals past `2^63` stay exact Python integers throughout; loops and repeated edges are handled naturally. Verified against an independent Prim reference on random and hidden-style graphs (dense, many equal weights, long chain, star, loops and repeats, zeros and giants, disconnected) and against the kit's public examples.

## Run it

```sh
python3.13 main.py
```

Reads the graph from the single file in `/input` (or stdin when run locally without `/input`), writes one answer line to `/output/<id>.out` (or stdout locally). Python 3.13, standard library only.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
