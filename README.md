# Exact Set Cover Benchmark (Python)

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/sosafeng/makefun-exact-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/sosafeng/makefun-exact-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)


[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Exact](https://img.shields.io/badge/solution-exact%20optimal-brightgreen)](#algorithm)

Exact minimum set cover solver for the
[make.fun bounty](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
(free entry). Standard library only, no network.

## Interface

`main.py` reads a batch from stdin and writes one integer per line —
the exact minimum number of subsets covering `{0..U-1}`, or `-1` if
impossible.

```
T                  number of test cases (1..64)
U M                universe size (1..40), subset count (1..64)
k e1 e2 ... ek     M lines, element indices in [0, U-1]
```

## Run

```bash
python3 main.py < sample_in.txt | diff -u - sample_out.txt
```

Sample input yields `2` then `-1`.

## Algorithm

Branch-and-bound over uncovered-element bitmasks (Python ints):

- dominated subsets (subsets of another subset) removed up front;
- greedy solution as the initial upper bound;
- lower bounds: a greedy packing bound (uncovered elements no single
  subset covers two of each need a distinct subset) and
  `ceil(remaining / max new coverage)`;
- branching on the uncovered element with the fewest covering subsets
  (a count of 1 is a forced move), best-coverage branch first,
  branches whose new coverage is dominated by another branch pruned;
- memoisation on the uncovered mask (a state revisited at no better
  depth is pruned).

This proves optimality — it is not a heuristic — while the bounds and
MRV branching keep the search tree small for `U <= 40, M <= 64`.

## Tests

```bash
python3 -m pytest tests/ -q
```

Covers the official sample, edge cases, 400 random small instances
checked against brute force, and a planted `U=40` instance.

## License

MIT — see [LICENSE](LICENSE).
