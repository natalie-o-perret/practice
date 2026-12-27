# Advent of Code 2024

All 49 computational parts have native Blood and CleverLang entries beside the other languages in `DAY/PART/`.
Each Blood `solution.blood` contains its day's algorithm, required helpers and native tests.
The CleverLang `aoc2024` package lives in year-root `common.clvr`.
Blood part entries wire filesystem and stdio services explicitly and call their own local `answer` function.
Only CleverLang's `main` can receive `Io`, so part entries pass its capabilities separately to `runPart`.
Record-key collections use the bundled hash collections because CleverLang 0.4.2 cannot import record keys in its built-in ordered collections.
Day 25 only accepts part 1.
Malformed input exits nonzero.

## Blood

Each part is self-contained with the year-root `package.blood`.
Its `answer(source)` function selects the fixed part and strips carriage returns before solving.
`blood_cli.blood` only dispatches to these local answer functions, with no shared puzzle algorithms.
Inline tests stay with each local algorithm, and `test_blood.blood` checks local answers, carriage returns and CLI dispatch for every day.

From a part directory, read `../input.txt` and print `Blood: ANSWER`:

```sh
cd 01/01
blood run --release aoc2024.day01.part01.main
```

From the year root, the compatibility CLI still takes `DAY PART INPUT_PATH`:

```sh
blood run aoc2024.main -- 1 1 /absolute/path/to/input.txt
blood check
blood test
blood lint
blood build --release aoc2024.main -o build/blood-solution
build/blood-solution 1 1 /absolute/path/to/input.txt
```

## CleverLang

Requires CleverLang 0.4.2.
From a part directory, compile its entry, read stdin and print `CleverLang: ANSWER`:

```sh
cd 01/01
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
build/solution < ../input.txt
```

From the year root, the shared CLI still takes `DAY PART` and reads stdin:

```sh
clever check common.clvr
clever fmt --check common.clvr */*/solution.clvr
mkdir -p build
clever c common.clvr --exe --release -o build/cleverlang-solution
build/cleverlang-solution --self-test
build/cleverlang-solution 1 1 < /absolute/path/to/input.txt
```

The native self-tests cover every day and important edge cases.

## Puzzle limits

Day 14 uses the puzzle's 101 by 103 room and maximises adjacency over one full period, breaking ties by unique occupancy and then earliest time.
Day 18 uses the puzzle's 71 by 71 grid and 1024-byte prefix.
Day 24 repairs four disjoint output swaps in a ripple-carry adder and checks every sum and carry structurally, not just sample inputs.
Day 17 validates the contracting-loop shape before using suffix search.
Other VM shapes use exhaustive search and can be slow.

Stone values use exact decimal strings, so blinking does not overflow a machine-sized stone value.
Other arithmetic uses checked 64-bit integers, sufficient for the puzzle inputs.
