# Advent of Code

Solutions with example assertions, organised as `year/day/part`, with shared
year-specific code where useful. Each part's runner reads `../input.txt` and
prints its language and answer.
Entry files sit directly in each part folder: `solution.blood`, `solution.clvr`,
`solution.gleam`, `solution.rs`, `solution.go` and the other language files.

## Coverage

The original eight languages cover all 513 computational parts from 2015 through
2025. Blood and CleverLang each cover 512 parts across the same years.
2020 day 25 is explicitly unsupported in those two ports and exits with an error.
It is not counted as solved or silently skipped, including in the default run.

| Years | Parts per original language | Blood | CleverLang |
| --- | ---: | ---: | ---: |
| 2015-2019 | 245 | 245 | 245 |
| 2020 | 49 | 48 | 48 |
| 2021-2024 | 196 | 196 | 196 |
| 2025 | 23 | 23 | 23 |
| Total | 513 | 512 | 512 |

## Run

Put your input in the day's `input.txt`, then run from the `coding-challenges` folder:

```sh
bash advent-of-code/2015/01/01/run_all.sh
```

Or pick languages:

```sh
bash advent-of-code/2015/01/01/run_all.sh python gleam
```

Available names: `fsharp`, `csharp`, `python`, `clojure`, `rust`, `zig`, `go`, `gleam`,
`blood`, `cleverlang`. Without language arguments, the runner runs all ten.
Missing tools and failed assertions stop the runner rather than being silently skipped.
F# scripts run with `DEBUG` defined so their `assert` checks actually execute.

### Blood port

Each part's `solution.blood` contains its solver, validation and required helpers,
just like the other standalone solutions. It reads `../input.txt` and prints the
answer directly. Puzzle algorithms aren't gathered in shared year-level source files.
Missing code or tools fail rather than falling back to another language.

```sh
bash advent-of-code/2015/01/01/run_all.sh blood
python3 advent-of-code/test_solutions.py --year 2025 --language blood --slow
```

From a year's root, run `blood check`, `blood test` and `blood lint`.
The runner selects that part's `aocYEAR.dayDD.partPP.main` entry.
The compatibility CLI in `blood_cli.blood` only dispatches to the local solutions.
It remains available from the year root with
`blood run --release aocYEAR.main -- DAY PART INPUT_PATH`.
Some years pin first-party packages for wide integers or exact fractions.
Puzzle algorithms remain in Blood.

The runner compiles only the selected `solution.blood`, with the year's dependency
manifest and optional lockfile, in a temporary package. It runs the binary from
the original part folder. No other solver sources or inputs are copied.
This also avoids Blood 0.0.19's rejection of unrelated Zig/Gleam source symlinks.
The example checker caches these isolated part builds across fixtures.
From a year root, native-only checks are also available:

```sh
bash ../stage_blood_package.sh "$PWD" check
bash ../stage_blood_package.sh "$PWD" test
bash ../stage_blood_package.sh "$PWD" lint
```

### CleverLang port

Use CleverLang 0.4.2. Each part has a local `solution.clvr` and
`clever.toml`, using the year's shared `common.clvr` and the bundled standard library.

```sh
bash advent-of-code/2015/01/01/run_all.sh cleverlang
python3 advent-of-code/test_solutions.py --year 2025 --language cleverlang --slow
python3 -m unittest discover -s advent-of-code -p 'test_*.py'
```

The runner compiles a native executable in a separate temporary directory for
each invocation, reads the day's input through stdin, and removes the executable
afterwards. Missing sources, tools, inputs and compiler errors fail the run.
Personal inputs are never copied into the repository or overwritten by tests.

From a year's root, check and run the shared native self-tests:

```sh
clever check common.clvr
clever fmt --check common.clvr
mkdir -p build
clever c common.clvr --exe --release -o build/cleverlang-solution
./build/cleverlang-solution --self-test
```

That shared executable also accepts `DAY PART < input.txt`. The local part
executables read stdin without day/part arguments. Puzzle algorithms remain in
CleverLang. The example checker runs each year's native self-tests, then builds
and exercises the actual per-part entries, reusing each executable across fixtures.

Both ports use checked arithmetic, with wide integers or exact rational arithmetic
where needed. Input bounds and expensive exact-search fallbacks are documented
beside the relevant solvers. These are runtime tests, not a claim that the solvers
have been formally proved.

Toolchains used here: .NET 10, Python 3, Clojure 1.12, Rust, Zig 0.16, Go 1.27,
Gleam 1.18 and Erlang/OTP 28. C# uses .NET's file-based apps, not `dotnet-script`.
Rust's MD5 and JSON solutions use Cargo. JSON dependencies for Clojure and Gleam
are declared beside their solutions.
Gleam uses a small local package for file IO and Erlang's MD5 implementation.
Puzzle algorithms stay in Gleam.
Its `solution.gleam` and native helper files live beside the other solutions.
The runner creates Gleam's required `src/` layout in a temporary project and
removes it afterwards, preserving local dependencies and the original input.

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
Only selected years are copied. Source symlinks are preserved, while build outputs
and compiler caches are excluded.
Examples are loaded from `examples.json` and each year's `examples.json`.
Multiline display answers are checked without stripping their pixels or spaces.
The selected scope must include examples for every computational part. The
default scope is 2015-2025, so missing years cannot silently pass as complete.

```sh
python3 -m unittest discover -s advent-of-code -p 'test_*.py'
python3 advent-of-code/test_solutions.py
python3 advent-of-code/test_solutions.py --year 2015 --language go gleam --day 1 2 3
python3 advent-of-code/test_solutions.py --year 2025
python3 advent-of-code/test_solutions.py --slow
```

Run the full supported Blood and CleverLang coverage explicitly:

```bash
for year in {2015..2025}; do
    days=()
    if [[ "$year" == 2020 ]]; then
        days=(--day {1..24})
    fi
    python3 advent-of-code/test_solutions.py --year "$year" --language blood cleverlang --slow "${days[@]}"
done
```

The 2020 selection leaves out its explicitly unsupported day 25. Requesting that
day directly still fails. Python is only a test harness for these native ports.

Expensive fixtures are skipped by default. `--slow` includes full MD5 mining and
other full-scale examples.
Run the checks inside `nix shell nixpkgs#go_1_27` if your normal Go is older.

New personal inputs are ignored by Git. Puzzle descriptions and new puzzle inputs
aren't redistributed. Follow the links on [Advent of Code](https://adventofcode.com/events)
for the puzzles.
