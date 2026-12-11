"""Minimum Spanning Tree Blitz — exact MST solver, tuned for speed.

Algorithm: Kruskal. Sort every edge by weight, then take edges in order
while they join two different components. The union-find below uses
iterative path halving (never recursion, so a 50k-vertex chain cannot blow
the recursion limit) plus union by size, so each find/union is almost
constant time and the sort dominates the run.

Speed notes, in order of cost on a 100k-edge test:
  * Parsing: one bytes.split() plus one map(int, ...) pass turns the whole
    file into ints; slicing then rebuilds the three columns in C, and
    zip + sorted() builds and sorts the (weight, u, v) tuples in C too.
    No per-edge Python loop runs before the sort.
  * Sorting: a single Timsort on (weight, u, v) tuples. Ties on weight are
    broken by endpoint, which is deterministic and irrelevant to the total
    (every MST of one graph has the same total weight).
  * Union-find: both finds are inlined in the main loop (no helper calls),
    with path halving and union by size, and the loop stops the moment
    n - 1 edges are taken — the tail of the sorted list is never walked.
  * Exactness: Python ints throughout. Weights run to 2**62 - 1 and the
    answer can pass 2**63, so nothing is ever cast to float or truncated
    to 32/53 bits; loops (u == v) are rejected by the find itself.

Contract: read the single graph in <input>/<id>.in, write one line — the
exact MST total, or -1 when the graph is not connected — to
<output>/<id>.out. Input/output dirs come from MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR when the driver sets them, else the literal /input
and /output the server grading uses.
"""

import os

def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))

    n = nums[0]
    m = nums[1]
    need = n - 1

    # Fewer edges than a tree needs means disconnected, no sort required.
    if m < need:
        ans = -1
    else:
        # Columns of the flat token list: u at 2, 5, 8, ...; v at 3, 6, 9,
        # ...; w at 4, 7, 10, .... Slicing is C-speed; zip pairs them up.
        edges = sorted(zip(nums[4::3], nums[2::3], nums[3::3]))
        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        for w, u, v in edges:
            # Find u, halving the path on the way up.
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            # Find v the same way.
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                # Union by size: hang the smaller tree under the larger.
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                # The tree is complete: the rest of the sorted list can only
                # be heavier, and none of it can join anything new.
                if taken == need:
                    break
        ans = total if taken == need else -1

    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(str(ans))

main()
