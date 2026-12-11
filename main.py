"""Exact minimum spanning tree solver — make.fun "Minimum Spanning Tree
Blitz" entry.

Reads one graph from the single file in /input and writes the exact MST
total weight (or -1 when disconnected) to /output/<id>.out. Standard
input/output are not used in the grading sandbox; when /input is absent
it falls back to stdin/stdout so the program can be tried locally.

Input: first line "n m", then m lines "u v w" (0-based endpoints,
0 <= w < 2^62, loops and repeated edges allowed, n <= 50000,
m <= 100000). The answer can exceed 2^63 and is written in full;
Python's exact integers handle that, and weights are never read as
floats.

Method: Kruskal with union-find (union by size, path halving). The
constant factors are what matter at these sizes, so the hot paths are
kept in C where possible:

  * Parsing is one data.split() plus list(map(int, ...)); the three
    columns come out as strided slices, no per-line Python work.
  * Edges are ordered by sorted(range(m), key=W.__getitem__) — sorting
    indices by weight in C beats sorting (w, u, v) tuples, whose
    comparisons walk into the endpoints on every equal weight.
  * The scan stops the moment n-1 edges are taken.
  * Dense graphs (m >> n) only need the lightest few edges: a sampled
    weight threshold selects a first batch of about 6n edges with
    itertools.compress (C), that batch is sorted and scanned, and only
    if it does not connect the graph are the remaining edges (all at
    least as heavy, so global order is preserved) sorted and scanned.
    This is exact either way; the batch is just a head start.
  * Cheap exact early exits: one vertex answers 0, fewer than n-1
    edges answers -1, and a vertex appearing in no edge answers -1
    (checked with a C set union, skipped on the dense path where the
    threshold filter already avoids the full sort).

Deterministic, standard library only, no network.
"""

import os
import sys
from itertools import compress


def _scan(order, U, V, W, parent, size, total, taken, need):
    """Kruskal scan over edge indices in nondecreasing weight order."""
    p = parent
    s = size
    for i in order:
        u = U[i]
        v = V[i]
        ru = u
        while p[ru] != ru:
            p[ru] = p[p[ru]]
            ru = p[ru]
        rv = v
        while p[rv] != rv:
            p[rv] = p[p[rv]]
            rv = p[rv]
        if ru != rv:
            if s[ru] < s[rv]:
                ru, rv = rv, ru
            p[rv] = ru
            s[ru] += s[rv]
            total += W[i]
            taken += 1
            if taken == need:
                break
    return total, taken


def solve(data):
    """Exact MST total for the graph in bytes `data`, or -1."""
    # Header first: two answers need no edge parsing at all.
    head = data.split(b"\n", 1)[0].split()
    if len(head) < 2:
        return -1
    n = int(head[0])
    m = int(head[1])
    if n <= 1:
        return 0
    need = n - 1
    if m < need:
        return -1

    nums = list(map(int, data.split()))
    U = nums[2::3]
    V = nums[3::3]
    W = nums[4::3]
    del nums

    parent = list(range(n))
    size = [1] * n

    if m > 6 * n and m > 4096:
        # Dense: sample a threshold for a first batch of ~6n lightest
        # edges. Sampling every step-th weight keeps the sample sort
        # tiny; the exactness never depends on the sample, only speed.
        step = m // 2048 or 1
        sample = sorted(W[::step])
        target = 6 * n
        thr = sample[min(len(sample) - 1, target * len(sample) // m)]
        batch = list(compress(range(m), map(thr.__ge__, W)))
        batch.sort(key=W.__getitem__)
        total, taken = _scan(batch, U, V, W, parent, size, 0, 0, need)
        if taken == need:
            return total
        rest = list(compress(range(m), map(thr.__lt__, W)))
        rest.sort(key=W.__getitem__)
        total, taken = _scan(rest, U, V, W, parent, size, total, taken, need)
        return total if taken == need else -1

    # A vertex in no edge at all can never be spanned.
    seen = set(U)
    seen.update(V)
    if len(seen) < n:
        return -1
    del seen

    order = sorted(range(m), key=W.__getitem__)
    total, taken = _scan(order, U, V, W, parent, size, 0, 0, need)
    return total if taken == need else -1


def main():
    # The sandbox mounts the case at /input and collects /output; the
    # kit's process driver instead names those directories in the
    # environment. Honour both, then stdin/stdout for local runs.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_path = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = next((x for x in names if x.endswith(".in")), names[0])
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        out_path = os.path.join(out_dir, out_name)
    else:
        data = sys.stdin.buffer.read()
    text = str(solve(data)) + "\n" if data.strip() else ""
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
