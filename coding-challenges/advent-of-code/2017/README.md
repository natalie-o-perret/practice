# Advent of Code 2017

Blood and CleverLang cover all 49 computational parts: days 1-24 have two
parts, day 25 has one. Each `DAY/PART/` has `solution.blood` and `solution.clvr`
beside the other languages. Each Blood part contains its native solver, required
helpers and day tests. CleverLang lives in `common.clvr`.

## Blood

From this directory:

```sh
blood check
blood test
blood lint
blood run --release aoc2017.main -- DAY PART INPUT_PATH
mkdir -p build
blood build --release aoc2017.main -o build/blood-solution
```

From a part directory, for example `01/02/`:

```sh
blood run --release aoc2017.day01.part02.main
```

Part entries read `../input.txt`. Each local `answer(source)` computes its fixed
part without another source file. Both entry styles print one `Blood: ` answer
and reject invalid input. The generic `blood_cli.blood` preserves the year CLI
and `aoc2017.solve` interface, including invalid-argument rejection.
Day tests live in both local part files, with cross-day validation in
`test_blood.blood`: 50 native tests in total, including the duplicated day tests.
For an isolated build, stage only one `solution.blood` alongside the year-root
`package.blood` and `package.lock`, then build its namespace target. File-mode
`blood run solution.blood` does not load the first-party dependency.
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
