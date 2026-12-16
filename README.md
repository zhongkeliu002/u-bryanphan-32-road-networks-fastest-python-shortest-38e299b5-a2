# 32 Road Networks: Fastest Python Shortest Paths (a2)

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/zhongkeliu002/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5-a2/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/zhongkeliu002/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5-a2/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Entry for the make.fun bounty
[u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5):
for each of up to 32 directed road maps, report how many nodes are
reachable from the dispatch hubs and the sum of their shortest
distances.

## Algorithm

Single-file Python 3.13, standard library only, importing nothing but
`os` (so no `heapq` compile cost on the read-only grader filesystem).

- **Parsing:** the whole input file is read at once and turned into a
  flat list of ints with `list(map(int, data.split()))`.
- **CSR adjacency:** each map's roads are counting-sorted by source
  node into a flat `head` array plus one flat edge array, each road
  packed into a single int as `(w << 13) | v` (nodes are below 8192).
  Strided slices pull the u/v/w columns out of the flat integer list.
- **Multi-source Dijkstra over a binary radix heap** instead of a
  binary heap: distances stay below 2^33 (at most 4999 roads of at
  most 10^6 on a simple path), so 34 buckets suffice. Bucket *k* holds
  entries whose distance first differs from `last` (the last extracted
  minimum) at bit *k-1*; bucket 0 holds entries equal to `last`.
  Entries pack distance and node as `(d << 13) | v`. A bit mask tracks
  the non-empty buckets (setting a bit on every push is enough, since
  only bucket 0 and a refilled bucket ever empty). When bucket 0 runs
  dry, the lowest non-empty bucket's minimum becomes the new `last`
  and its entries are re-bucketed into strictly lower buckets, so each
  entry moves O(33) times at most. Outdated entries are skipped by
  comparing against the recorded distance, which also handles
  zero-length roads, self-loops and parallel roads. Distances and
  sums are exact Python ints, well past 2^32.

Input is read from the sole `.in` file in `MAKEFUN_INPUT_DIR`
(falling back to `/input`); answers are written to the same-named
`.out` file in `MAKEFUN_OUTPUT_DIR` (falling back to `/output`), one
`reachable sum` line per map.
