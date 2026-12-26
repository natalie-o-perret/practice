# Advent of Code 2024 in Blood

All 49 computational parts use native Blood algorithms.

```sh
blood run -- 1 1 /absolute/path/to/input.txt
blood check
blood test
blood lint
blood build --release -o build/solution
build/solution 1 1 /absolute/path/to/input.txt
```

The CLI takes `DAY PART INPUT_PATH` and prints `Blood: ANSWER`.
Day 25 only accepts part 1.
Malformed input exits nonzero.

Day 14 uses the puzzle's 101 by 103 room and maximises adjacency over one full period, breaking ties by unique occupancy and then earliest time.
Day 18 uses the puzzle's 71 by 71 grid and 1024-byte prefix.
Day 24 repairs four disjoint output swaps in a ripple-carry adder and checks every sum and carry structurally, not just sample inputs.
Day 17 validates the contracting-loop shape before using suffix search.
Other VM shapes use exhaustive search and can be slow.

Stone values use exact decimal strings, so blinking does not overflow a machine-sized stone value.
Other arithmetic uses checked 64-bit integers, sufficient for the puzzle inputs.
