# Advent of Code 2024 in CleverLang

All 49 computational parts use native CleverLang algorithms.
Requires CleverLang 0.4.2.

```sh
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
build/solution --self-test
build/solution 1 1 < /absolute/path/to/input.txt
```

The CLI takes `DAY PART`, reads stdin and prints `CleverLang: ANSWER`.
Day 25 only accepts part 1.
Malformed input exits nonzero.
The native self-tests cover every day and important edge cases.

Day 14 uses the puzzle's 101 by 103 room and maximises adjacency over one full period, breaking ties by unique occupancy and then earliest time.
Day 18 uses the puzzle's 71 by 71 grid and 1024-byte prefix.
Day 24 repairs four disjoint output swaps in a ripple-carry adder and checks every sum and carry structurally, not just sample inputs.
Day 17 validates the contracting-loop shape before using suffix search.
Other VM shapes use exhaustive search and can be slow.

Stone values use exact decimal strings, so blinking does not overflow a machine-sized stone value.
Other arithmetic uses checked 64-bit integers, sufficient for the puzzle inputs.
