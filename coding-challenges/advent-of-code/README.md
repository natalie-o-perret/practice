# Advent of Code

Small, standalone solutions with example assertions, organised as `year/day/part`.
Each part reads `../input.txt` and prints its language and answer.

## Coverage

Solutions cover every computational part from 2015 through 2025 in all eight
languages: 513 parts and 4,104 native implementations, each checked with CLI examples.

| Puzzles | Status |
| --- | --- |
| 2015-2024 days 1-25 | Implemented: 49 computational parts per year, all eight languages |
| 2025 days 1-12 | Implemented: 23 computational parts, all eight languages |

## Run

Put your input in the day's `input.txt`, then run from the `coding-challenges` folder:

```sh
bash advent-of-code/2015/01/01/run_all.sh
```

Or pick languages:

```sh
bash advent-of-code/2015/01/01/run_all.sh python gleam
```

Available names: `fsharp`, `csharp`, `python`, `clojure`, `rust`, `zig`, `go`, `gleam`.
Missing tools and failed assertions stop the runner rather than being silently skipped.
F# scripts run with `DEBUG` defined so their `assert` checks actually execute.

### Blood port

Blood is opt-in while the port is in progress. The default eight languages are
unchanged. All 49 computational parts of 2015 have native Blood solutions in
`2015/blood/src/dayNN.blood`, with a shared CLI in `2015/blood/src/app.blood`.
The 2016-2025 Blood solutions are not implemented yet. Selecting `blood` for an
unimplemented year fails rather than falling back to another language.

```sh
bash advent-of-code/2015/01/01/run_all.sh blood
python3 advent-of-code/test_solutions.py --year 2015 --language blood
python3 advent-of-code/test_solutions.py --year 2015 --language blood --slow
```

From `advent-of-code/2015/blood`, run `blood check`, `blood test` and `blood lint`.
The CLI also runs directly with `blood run --release -- DAY PART INPUT_PATH`.
Blood's checked 64-bit arithmetic rejects out-of-range numbers rather than
silently wrapping. The port does not copy personal inputs or puzzle descriptions.

### CleverLang port

CleverLang 0.4.2 is also opt-in, with native solutions for all 49 computational
parts of 2015 in `2015/cleverlang/solution.clvr`. The default eight languages
stay unchanged. The 2016-2025 CleverLang solutions are not implemented yet.

```sh
bash advent-of-code/2015/01/01/run_all.sh cleverlang
python3 advent-of-code/test_solutions.py --year 2015 --language cleverlang --slow
python3 -m unittest discover -s advent-of-code -p test_runner.py
```

The runner compiles a native executable in a separate temporary directory for
each invocation, reads the day's input through stdin, and removes the executable
afterwards. Missing sources, tools, inputs and compiler errors fail the run.
Personal inputs are never copied into the repository or overwritten by tests.

From `advent-of-code/2015/cleverlang`, check and run the standalone self-tests:

```sh
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
./build/solution --self-test
```

The executable also accepts `DAY PART < input.txt`. Arithmetic is checked,
with 64-bit puzzle values and 128-bit package products. JSON sums preserve
integer precision rather than rounding through floating point. Tests cover MD5
block boundaries, grammar cycles, invalid inputs and the shared examples.
These are runtime tests, not a claim that the solvers have been formally proved.

Toolchains used here: .NET 10, Python 3, Clojure 1.12, Rust, Zig 0.16, Go 1.27,
Gleam 1.18 and Erlang/OTP 28. C# uses .NET's file-based apps, not `dotnet-script`.
Rust's MD5 and JSON solutions use Cargo. JSON dependencies for Clojure and Gleam
are declared beside their solutions.
Gleam uses a small local package for file IO and Erlang's MD5 implementation.
Puzzle algorithms stay in Gleam.

Shared year-specific code stays in that year's directory. If `common.zig` exists
at the year root, Zig parts can access it with `@import("year")`.

The final day has one computational part: day 25 through 2024, or day 12 in 2025.
Its ceremonial star doesn't need another solver.

Go's shared input parser uses Go 1.27 generic methods. Older compilers fail rather
than automatically downloading another toolchain. On Nix:

```sh
nix shell nixpkgs#go_1_27 --command bash advent-of-code/2015/01/01/run_all.sh go
```

## Check

The shared examples run every native implementation in a temporary copy.
They never overwrite personal inputs, and a missing implementation is a failure.
Only selected years are copied. Generated Gleam package caches can be reused,
but compiled solver outputs are excluded.
Examples are loaded from `examples.json` and each year's `examples.json`.
Multiline display answers are checked without stripping their pixels or spaces.
The selected scope must include examples for every computational part. The
default scope is 2015-2025, so missing years cannot silently pass as complete.

```sh
python3 -m unittest discover -s advent-of-code -p test_runner.py
python3 advent-of-code/test_solutions.py
python3 advent-of-code/test_solutions.py --year 2015 --language go gleam --day 1 2 3
python3 advent-of-code/test_solutions.py --year 2025
python3 advent-of-code/test_solutions.py --slow
```

Expensive fixtures are skipped by default. `--slow` includes full MD5 mining and
other full-scale examples.
Run the checks inside `nix shell nixpkgs#go_1_27` if your normal Go is older.

New personal inputs are ignored by Git. Puzzle descriptions and new puzzle inputs
aren't redistributed. Follow the links on [Advent of Code](https://adventofcode.com/events)
for the puzzles.
