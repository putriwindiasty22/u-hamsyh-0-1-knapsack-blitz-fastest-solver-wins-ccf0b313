#!/usr/bin/env python3
"""0/1 knapsack blitz solver (make.fun bounty).

Reads a batch of cases from /input/<id>.in and writes one answer per case
to /output/<id>.out. For local testing: `python3 main.py <infile> <outfile>`.

Exact on every case. Every case meets at least one of four bounds, so the
solver picks, per case, the cheapest exact method:

  * every usable item fits  -> answer is the sum of values (O(n));
  * otherwise, an incremental Pareto-frontier DP first: it is usually
    tiny and beats both DPs by a wide margin, and aborts early (frontier
    > 1024 pairs) when it would explode, falling back to the cheapest of
  * n * W <= 2,000,000      -> DP over capacities (list-comprehension inner loop);
  * n * total value <= 2M   -> DP over values (same trick, min-weight table);
  * n <= 30                  -> meet in the middle (Pareto-pruned halves).

Value-0 items are dropped (they can never raise the answer) and items
heavier than W are unusable. No item is ever dropped for being "dominated":
a lighter-or-equal item of equal-or-greater value can still be needed
together with the item it dominates (e.g. W=9, (4,6) and (5,6) -> 12),
so no dominance pruning is applied.
"""

import os
import sys
from bisect import bisect_right

CAP = 2_000_000  # the bound the task guarantees for the DP methods


def cap_dp(items, W):
    """DP over capacities. dp[c] = best value with weight <= c."""
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[c] = max(dp[c], dp[c-w] + v); the slice copy on the right
        # keeps this a 0/1 update (each item used at most once).
        dp[w:] = [a if a > (c := b + v) else c for a, b in zip(dp[w:], dp)]
    return dp[W]


def val_dp(items, W, total_v):
    """DP over values. dp[v] = min weight achieving value v."""
    inf = 1 << 62
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a < (c := b + w) else c for a, b in zip(dp[v:], dp)]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _pareto(items, W):
    """All non-dominated (weight, value) subset sums, sorted by weight
    with strictly increasing values."""
    pairs = [(0, 0)]
    for wi, vi in items:
        pairs += [(w + wi, v + vi) for w, v in pairs if w + wi <= W]
    pairs.sort()
    out = []
    best_v = -1
    for w, v in pairs:
        if v > best_v:
            best_v = v
            out.append((w, v))
    return out


def mitm(items, W):
    """Meet in the middle over Pareto-pruned subset sums of each half."""
    half = len(items) // 2
    left = _pareto(items[:half], W)
    right = _pareto(items[half:], W)
    ws = [w for w, _ in left]
    vs = [v for _, v in left]
    best = 0
    for w, v in right:
        i = bisect_right(ws, W - w) - 1
        if i >= 0:
            tot = v + vs[i]
            if tot > best:
                best = tot
    return best


def frontier_dp(items, W, limit=None):
    """Incremental Pareto-frontier DP. Exact; keeps only non-dominated
    (weight, value) subset sums. With limit set, aborts (returns None) as
    soon as the frontier exceeds it, so a case whose frontier explodes
    (e.g. values perfectly correlated with weights) falls back to a DP
    instead of paying the frontier's worst case."""
    pairs = [(0, 0)]
    for wi, vi in items:
        merged = pairs + [(w + wi, v + vi) for w, v in pairs if w + wi <= W]
        merged.sort()
        pairs = []
        best_v = -1
        for w, v in merged:
            if v > best_v:
                best_v = v
                pairs.append((w, v))
        if limit is not None and len(pairs) > limit:
            return None
    return pairs[-1][1] if pairs else 0


def solve_case(items, W):
    """items: list of (weight, value). Returns the max total value."""
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:  # bound (4): everything fits
        return total_v

    n = len(usable)
    # Dispatch: tiny cases and small-W / small-total-value cases go
    # straight to the DP that is cheapest for them (the frontier's
    # per-item sort overhead loses there). Otherwise the Pareto frontier
    # is tried first: it is usually tiny and beats both DPs by a wide
    # margin, and aborts early (frontier > 1024 pairs) when it would
    # explode, falling back to the cheapest DP / meet in the middle.
    if n * W <= 4096:
        return cap_dp(usable, W)
    if W <= 128 and n * W <= CAP:
        return cap_dp(usable, W)
    if n * total_v <= CAP and total_v <= 4096:
        return val_dp(usable, W, total_v)
    ans = frontier_dp(usable, W, limit=1024)
    if ans is not None:
        return ans

    cap_cost = n * (W + 1) if n * W <= CAP else None
    val_cost = n * (total_v + 1) if n * total_v <= CAP else None
    mitm_cost = (1 << (n // 2 + 1)) if n <= 34 else None

    costs = [(c, m) for c, m in
             ((cap_cost, 0), (val_cost, 1), (mitm_cost, 2)) if c is not None]
    if not costs:  # unreachable under the stated guarantees
        return frontier_dp(usable, W)
    _, method = min(costs)
    if method == 0:
        return cap_dp(usable, W)
    if method == 1:
        return val_dp(usable, W, total_v)
    return mitm(usable, W)


def solve(data):
    """data: flat list of ints from the input file. Returns answer lines."""
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve_case(items, W)))
    return out


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = os.listdir("/input")
        in_path = os.path.join("/input", names[0])
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", os.path.splitext(names[0])[0] + ".out")
    with open(in_path, "rb") as f:
        data = list(map(int, f.read().split()))
    answers = solve(data)
    with open(out_path, "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv)
