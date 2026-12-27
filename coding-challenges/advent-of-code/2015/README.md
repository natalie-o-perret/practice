# Advent of Code 2015

Every computational part has `solution.blood` and `solution.clvr` beside the
other languages. Each Blood part contains its solver and helpers, with CleverLang in `common.clvr`.
The layout keeps all 49 parts in each language, including day 25 part 1.

## Blood

Every `DAY/PART/solution.blood` contains the native algorithm, its required
helpers and inline tests. Its `aoc2015.dayDD.partPP.answer(source)` computes
that fixed part without calling another source file. Each local main reads
`../input.txt` and provides only filesystem and output services.

`blood_cli.blood` contains only the compatibility CLI and generic dispatch to
the local answers. It preserves `aoc2015.solve(source, day, part)` and
`aoc2015.main`. Cross-day validation tests live in `test_blood.blood`.
The original day tests are kept in each applicable part, giving 53 native
tests after duplication. Algorithms and validation are unchanged, including
day 19's exact-search fallback and day 24's checked `i64` product limit.

`package.blood` includes the year root and nested entries with `src: "."`.
The manifest omits `entry` because this package has multiple entry points.
Select the shared CLI explicitly as `aoc2015.main` when running or building.

From this directory:

```sh
blood check
blood test
blood lint
mkdir -p build
blood build --release aoc2015.main -o build/blood-solution
blood run --release aoc2015.main -- DAY PART INPUT_PATH
```

From a part directory, run its namespace entry. It reads `../input.txt`:

```sh
cd 01/02
blood run --release aoc2015.day01.part02.main
```

Each part also builds in isolation with only its source and the year manifest.
From the year directory, stage an isolated package and select its namespace:

```sh
stage=$(mktemp -d "${TMPDIR:-/tmp}/aoc2015-part.XXXXXX")
cp package.blood "$stage/"
cp 01/02/solution.blood "$stage/"
(cd "$stage" && blood build --release aoc2015.day01.part02.main -o part)
```

The binary still resolves `../input.txt` from its working directory. File mode
(`blood run solution.blood`) does not load package dependencies, so use the
namespace target rather than file mode.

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
