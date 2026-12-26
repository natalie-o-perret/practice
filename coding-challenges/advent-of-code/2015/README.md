# Advent of Code 2015

Every computational part has `solution.blood` and `solution.clvr` beside the
other languages. Shared Blood solvers and tests live in `blood/`, with CleverLang in `common.clvr`.
The layout keeps all 49 parts in each language, including day 25 part 1.

## Blood

`package.blood` includes the year root and nested entries. Shared code lives in
`blood/`, with its existing namespaces and tests unchanged.
`blood/app.blood` provides the shared `runPart` input/output helper. Each part's
main provides only the concrete filesystem and output services it needs.
The manifest omits `entry` because this package has multiple entry points.
Select the shared CLI explicitly as `aoc2015.main` when running or building.

From this directory:

```sh
blood check
blood test
blood lint
blood build --release aoc2015.main -o build/blood-solution
blood run --release aoc2015.main -- DAY PART INPUT_PATH
```

From a part directory, run its namespace entry. It reads `../input.txt`:

```sh
cd 01/02
blood run --release aoc2015.day01.part02.main
```

## CleverLang

`common.clvr` is the `aoc2015` package. Each part's `clever.toml` imports this
local package, and its `solution.clvr` calls `runPart` with a fixed day and part.
The compiler supplies the bundled standard library.

CleverLang 0.4.2 restricts `Io` to `main`, so entries pass its separate input
and output capabilities to `runPart`. Imported packages also cannot specialise
map/set keys on named records. The affected keys use unambiguous string
encodings instead, without changing the searches or their validation.

From this directory:

```sh
clever check common.clvr
clever fmt --check common.clvr */*/solution.clvr
mkdir -p build
clever c common.clvr --exe --release -o build/cleverlang-solution
./build/cleverlang-solution --self-test
./build/cleverlang-solution DAY PART < /path/to/input.txt
```

From a part directory:

```sh
cd 01/02
clever c solution.clvr --exe --release -o ../../build/cleverlang-part
../../build/cleverlang-part < ../input.txt
```

Both languages print one labelled answer and preserve the existing validation,
checked arithmetic, native tests and solver-specific bounds. Input bounds and
expensive exact-search fallbacks remain beside the relevant solvers. These are
runtime tests, not a claim that the solvers have been formally proved.
Use disposable input copies when testing, never overwrite personal `input.txt`.
