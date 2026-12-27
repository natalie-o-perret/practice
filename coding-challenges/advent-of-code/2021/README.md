# Advent of Code 2021

[Official calendar](https://adventofcode.com/2021).

Days 1-24 have both parts in Python, F#, C#, Clojure, Rust, Zig, Go, Gleam, Blood and CleverLang. Day 25 has its computational part 1 only: 49 parts and 490 native entrypoints.

Put your input in `DD/input.txt`, then run `DD/PP/run_all.sh`. Pass language names to select a subset, for example `01/01/run_all.sh python go`. Inputs are not included.

The two parts share native, year-local algorithms in most languages. Python helpers are in `python/`, Go in `golang/`, F# in `fsharp/`, C# in `csharp/`, Clojure in `clojure/`, and Gleam in `gleam/`. Rust uses `rust.rs`, Zig uses `common.zig`, and CleverLang uses `common.clvr`. Each Blood `DD/PP/solution.blood` contains the actual day's solver and its required helpers, not a wrapper around a shared solver. No solver calls another language.

Blood and CleverLang have `solution.blood` and `solution.clvr` in every `DD/PP/` directory. From a part directory, run `blood run --release aoc2021.dayDD.partPP.main` to read `../input.txt`. For CleverLang, create `build/` with `mkdir -p build`, build with `clever c solution.clvr --exe -o build/solution`, then run `build/solution < ../input.txt`. Its local `clever.toml` imports the year package.

Blood's nested mains wire filesystem and stdout providers, read `../input.txt`, and call their own fixed-part `answer(source)` function. Every part can build in isolation with only its `solution.blood` and the year-root `package.blood`, using the explicit `aoc2021.dayDD.partPP.main` symbol in a staged package. The manifest keeps `src: "."` and leaves `entry` unset. `blood_cli.blood` contains only the generic `aoc2021.main` and `aoc2021.solve(input, day, part)` compatibility dispatch. CleverLang passes stdin, stdout and arguments separately to `runPart`, since only `main` may accept `Io`. Imported record maps and sets use the bundled hash collections, with sorted iteration to preserve the original order, because CleverLang 0.4.2 cannot generate built-in collection helpers for imported record types.

For native checks, run `blood check`, `blood test` and `blood lint` from this directory. Create `build/` with `mkdir -p build`, then build the shared CLIs with `blood build --release aoc2021.main -o build/blood-solution` and `clever c common.clvr --exe -o build/cleverlang-solution`. Blood accepts `DAY PART INPUT_PATH`, CleverLang accepts `DAY PART` with stdin or `--self-test`. Run `python verify_native.py` after building both CLIs for shared examples, differential cases and rejection checks, without changing puzzle inputs.

`examples.json` covers every computational part. The older-language entrypoints run small assertions before reading their input. Blood keeps 61 fixed-part example tests beside the local solvers and the original cross-day edge-case suite in `test_blood.blood`, for 62 native tests. CleverLang keeps its native test suite. Python and Go have additional oracle tests for scanner rotations, trajectories, image backgrounds and signed cuboids.

## Explicit guards and limits

- Day 12 rejects productive big-cave cycles, which give infinitely many paths. Dead-end cycles do not affect the finite result.
- Day 17 supports all target quadrants. It rejects targets with infinitely many hitting velocities and unbounded height, rather than applying a guessed search cap.
- Day 20 tracks the infinite background explicitly and rejects an infinite final lit-pixel count.
- Day 24 checks MONAD block structure before deriving digit constraints and verifies the result with the ALU. Other programs use exact register-state search, which can need exponential time and memory.
- Day 25 rejects repeating moving states instead of waiting forever.
- Rust and Zig parse 64-bit coordinates and use checked 128-bit totals and ALU registers. Their binary reports are limited to 63 bits, cave masks to 128 small caves, and snailfish depth to `u16`.
- F# and C# accept signed 32-bit target coordinates for day 17, with checked 64-bit motion and arbitrary-precision height arithmetic.
- Other fixed-width bounds fail visibly rather than wrapping. Very large coordinate ranges or arbitrary non-MONAD ALU programs can exceed practical runtime or memory.
