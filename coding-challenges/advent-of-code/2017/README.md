# Advent of Code 2017

Blood and CleverLang cover all 49 computational parts: days 1-24 have two
parts, day 25 has one. Each `DAY/PART/` has `solution.blood` and `solution.clvr`
beside the other languages. Shared native solvers and tests live at year level.

## Blood

From this directory:

```sh
blood check
blood test
blood lint
blood run --release -- DAY PART INPUT_PATH
```

From a part directory, for example `01/02/`:

```sh
blood run --release aoc2017.day01.part02.main
```

Part entries read `../input.txt`. Both entry styles print one `Blood: ` answer
and reject invalid input. The shared CLI also rejects invalid arguments.
Part entries declare and wire the concrete filesystem and stdio services because
Blood 0.0.19 reserves `Host` wiring for the configured package entry.
Its linter reports these required declarations as `unused_needs` advice.
Day 20 uses the locked first-party `uint` package for exact quadratic arithmetic.
Other arithmetic and collision times use checked signed 64-bit integers.
Day 23 optimises only the complete recognised factor loop and interprets other programs.

## CleverLang

Uses CleverLang 0.4.2 and its bundled standard library.
From this directory, with `clever` on PATH:

```sh
clever check common.clvr
clever fmt --check common.clvr */*/solution.clvr
mkdir -p build
clever c common.clvr --exe --release -o build/cleverlang-solution
build/cleverlang-solution --self-test
build/cleverlang-solution DAY PART < INPUT_PATH
```

From a part directory, for example `01/02/`:

```sh
clever check solution.clvr
clever c solution.clvr --exe --release -o ../../build/cleverlang-part
../../build/cleverlang-part < ../input.txt
```

Each part's `clever.toml` imports the year-root `aoc2017` package.
Entries split `Io` into capabilities because CleverLang 0.4.2 only accepts
`Io` as a `main` parameter. The shared `runPart` helper takes those capabilities.
Both entry styles print one `CleverLang: ` answer and reject invalid arguments
or input. Arithmetic is checked, with 128-bit quadratic discriminants and
64-bit collision times. Day 23 optimises only the complete recognised factor
loop and interprets other programs.
