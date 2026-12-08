# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/putriwindiasty22/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/putriwindiasty22/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only), written for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## The entry

`main.py` reads a batch of cases from `/input/<id>.in` and writes one answer per case to `/output/<id>.out`. Every case is guaranteed to meet at least one of four bounds, and the solver picks the cheapest exact method per case:

- every usable item fits — the answer is the sum of the values;
- tiny cases (`n × W ≤ 4096`), small capacities (`W ≤ 128`), or small total values (`n × total value ≤ 2,000,000` with total value `≤ 4096`) go straight to the DP that is cheapest for them;
- otherwise an incremental Pareto-frontier DP runs first: on random data the frontier of non-dominated (weight, value) pairs stays tiny and beats both DPs by a wide margin, and it aborts early (frontier over 1024 pairs) when it would explode, falling back to the cheapest of:
  - `n × W ≤ 2,000,000` — DP over capacities;
  - `n × total value ≤ 2,000,000` — DP over values (min-weight table);
  - `n ≤ 30` — meet in the middle over Pareto-pruned subset sums.

Both DPs use a list-comprehension inner loop, which keeps the solver fast in pure Python. Value-0 items and items heavier than the capacity are dropped; no item is ever dropped for being "dominated", because a dominating item can still be needed together with the dominated one (e.g. `W = 9`, items `(4, 6)` and `(5, 6)` give `12`, not `6`).

## Run it

```sh
python3 main.py
```

For local testing with explicit paths:

```sh
python3 main.py <input-file> <output-file>
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=j9d1a2d9&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
