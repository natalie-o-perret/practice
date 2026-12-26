# Advent of Code

Solutions with example assertions, organised as `year/day/part`, with shared
year-specific code where useful. Each part's runner reads `../input.txt` and
prints its language and answer.

## Coverage

The original eight languages cover all 513 computational parts from 2015 through
2025. Blood and CleverLang each cover 512 parts across the same years.
2020 day 25 is explicitly unsupported in those two ports and exits with an error.
It is not counted as solved or silently skipped.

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
`blood`, `cleverlang`. The default remains the original eight languages.
Missing tools and failed assertions stop the runner rather than being silently skipped.
F# scripts run with `DEBUG` defined so their `assert` checks actually execute.

### Blood port

Each year has a native package under `YEAR/blood/`, with shared helpers and
solvers under `src/`. Blood is opt-in, so the existing default stays unchanged.
Missing code or tools fail rather than falling back to another language.

```sh
bash advent-of-code/2015/01/01/run_all.sh blood
python3 advent-of-code/test_solutions.py --year 2025 --language blood --slow
```

From a year's `blood/` directory, run `blood check`, `blood test` and `blood lint`.
The CLI also runs directly with `blood run --release -- DAY PART INPUT_PATH`.
Some years pin first-party packages for wide integers or exact fractions.
Puzzle algorithms remain in Blood.

### CleverLang port

CleverLang 0.4.2 is also opt-in. Each year has a native standalone entry at
`YEAR/cleverlang/solution.clvr`, using the compiler's bundled standard library.

```sh
bash advent-of-code/2015/01/01/run_all.sh cleverlang
python3 advent-of-code/test_solutions.py --year 2025 --language cleverlang --slow
python3 -m unittest discover -s advent-of-code -p test_runner.py
```

The runner compiles a native executable in a separate temporary directory for
each invocation, reads the day's input through stdin, and removes the executable
afterwards. Missing sources, tools, inputs and compiler errors fail the run.
Personal inputs are never copied into the repository or overwritten by tests.

From a year's `cleverlang/` directory, check and run the standalone self-tests:

```sh
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
./build/solution --self-test
```

The executable also accepts `DAY PART < input.txt`. Puzzle algorithms remain in
CleverLang. The example checker builds each selected year once in its disposable
sandbox, runs its native self-tests, and reuses that executable for the fixtures.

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
