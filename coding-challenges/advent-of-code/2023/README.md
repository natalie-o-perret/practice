# Advent of Code 2023

Days 01-25 have native Python, F#, C#, Clojure, Rust, Zig, Go, Gleam, Blood and CleverLang solvers.
Day 25 has one computational part. Its final star is ceremonial.

Each part reads `../input.txt` and prints one labelled answer.
Existing language entries also run their example assertions. Blood keeps its native tests beside each part's local solver. CleverLang keeps its native tests in its year-local helper.
Inputs aren't included. Run `DD/PP/run_all.sh` with an optional language name.

The two parts share year-local native helpers:

| Language | Helper |
| --- | --- |
| Python | `python/solver.py` |
| F# | `fsharp/solver.fsx` |
| C# | `csharp/Solver.cs` |
| Clojure | `clojure/solver.clj` |
| Rust | `rust/src/lib.rs` |
| Zig | `common.zig` |
| Go | `aoc2023/solver.go` |
| Gleam | `gleam/src/aoc2023.gleam` |
| CleverLang | `common.clvr`, with `clever.toml` at the year root |

Blood and CleverLang entries live beside the other languages as `DD/PP/solution.blood` and `DD/PP/solution.clvr`.
Each Blood file contains the day's actual algorithm and its required helpers, with a fixed-part `answer(source)` and `main` in `aoc2023.dayDD.partPP`.
It builds alone with the year-root `package.blood`, which keeps `src: "."` and no pinned entry.
`blood_cli.blood` contains only the compatibility CLI and dispatch to those local answer functions.
From a part directory, run `blood run --release aoc2023.dayDD.partPP.main`.
For CleverLang, compile `solution.clvr` with `clever c solution.clvr --exe -o ../../build/cleverlang-part`, then run `../../build/cleverlang-part < ../input.txt`.
Create the year-root `build/` directory before compiling there.
Each part's `clever.toml` imports the year-local package without textual imports or local stdlib paths.
CleverLang only accepts `Io` on `main`, so entries pass its input and output capabilities separately to `runPart`.

## Correctness details

- Day 05 preserves every unmapped interval gap.
- Day 08 combines preperiod hits and recurring destination phases with generalised crt.
- Day 10 infers the start pipe and uses integer polygon area.
- Day 12 memoises spring states and unfolds part 2 five times.
- Day 17 tracks direction and run length, including the final minimum run.
- Day 19 splits symbolic ranges and rejects nonterminating cycles.
- Day 20 preserves FIFO pulse order and conjunction memory between presses.
  Its branch fast path checks independence, discovers complete branch cycles and combines phases.
  Event paths preserve the global FIFO ordering when branches are combined.
  Other networks use exact full-state cycle detection.
- Day 21 validates an infinite shortest-distance certificate before counting periodic tiles.
  The certificate checks every representative edge and descending neighbour, not fitted sample points.
  Grids without that certificate fall back to exact distance search.
- Day 23 compresses corridors without changing slope directions or simple-path constraints.
- Day 24 uses exact rational arithmetic and verifies the rock against every hailstone.
- Day 25 uses the deterministic Stoer-Wagner global minimum cut.

## Checks and limits

`examples.json` covers every computational part and includes phase, gap, cycle and large-coordinate regressions.
`python3 test_regressions.py` also checks small independent enumeration oracles.
The shared test driver can run the native command-line programs with `--year 2023`.
F# assertions require `dotnet fsi --define:DEBUG`.
Go requires the repository's 1.27 toolchain.
Zig checks use `ReleaseSafe` and the shared runner's `year` module import.

The exact day 20 fallback can explore exponentially many circuit states.
Day 21's exact fallback can require quadratic space in the step count.
Day 23's longest-path search is exponential in the compressed junction count.
The validated periodic fast paths avoid those costs for suitable puzzle structures.
Rust and Zig reject arithmetic overflow rather than returning a wrapped answer.
Go uses 64-bit counters for bounded puzzle totals.
Gleam uses Erlang's standard `json` module for assertion fixtures, requiring otp 27 or later.

From the year root, run `blood check`, `blood test` and `blood lint`.
The 25 original native day tests are preserved in both parts where available, giving 49 local tests plus one cross-day dispatch test in `test_blood.blood`.
The Blood package leaves `entry` unset so the shared CLI and part mains are independent program roots.
Run the shared CLI with `blood run --release aoc2023.main -- DAY PART INPUT_PATH`.
Build it with `blood build --release aoc2023.main -o build/blood-solution`, then run `build/blood-solution DAY PART INPUT_PATH`.
For a single-source build, copy just one `solution.blood` and the year-root `package.blood` into a fresh directory, then run `blood build --release aoc2023.dayDD.partPP.main` there.
Use the namespace target, not `blood run solution.blood`, so package dependencies remain available.
CleverLang 0.4.2 provides its bundled stdlib automatically.
Check `common.clvr` and each part entry with `clever check`, and check formatting with `clever fmt --check`.
Compile the shared CLI with `clever c common.clvr --exe -o build/cleverlang-solution`.
Run `build/cleverlang-solution --self-test` for the native regression assertions, or `build/cleverlang-solution DAY PART < INPUT_PATH` for a specific answer.
Blood and CleverLang preserve the exact fallbacks and search limits above, and use arbitrary-precision arithmetic for day 24.
