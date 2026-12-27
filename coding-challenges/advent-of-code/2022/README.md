# Advent of Code 2022 native solutions

Blood and CleverLang each cover all 49 computational parts. Day 25 has only
part 1. Each part's `solution.blood` and `solution.clvr` sits beside the other
languages. Each Blood file contains its native solver and required helpers.
CleverLang shares `common.clvr`, with manifests at the year root.

Blood part entries provide concrete filesystem and stdout layers. Each local
`answer(source)` computes its fixed part without calling another solver file.
The manifest leaves `entry` unset so the package can expose multiple native
mains. Use `aoc2022.main` explicitly for the shared CLI.

## Blood

From a part directory, read `../input.txt` and print `Blood: ANSWER`:

```sh
cd 22/02
blood run --release aoc2022.day22.part02.main
```

The shared CLI and native checks run from the year root:

```sh
blood run aoc2022.main -- 22 2 /path/to/input.txt
mkdir -p build
blood build --release aoc2022.main -o build/blood-solution
blood check
blood test
blood lint
```

The compatibility CLI in `blood_cli.blood` accepts `DAY PART INPUT_PATH` and
only dispatches to the local answer functions. Multiline CRT output is preserved.
Invalid arguments and malformed inputs exit nonzero.

Each part also builds in a fresh directory containing only its `solution.blood`,
the year-root `package.blood` and `package.lock`. Use the explicit namespace main
shown above, not file mode, so Blood loads the pinned first-party dependency.

Monkey worry levels use standard-library big integers. Monkey expressions use
the pinned first-party `rational` package for exact fractions. Other puzzle
arithmetic uses checked 64-bit integers.

The rock simulation only skips a repeated state after checking that no collision
probe reached below its matching window. Cube edges are derived from the input
net, not from a fixed layout. Sensor searches use the puzzle's row 2000000 and
bound 4000000.

Native tests live beside each local solver, with dispatch checks in
`test_blood.blood`. They cover every part, the shared examples, self-targeting
monkeys, duplicate packets and values, alternate cube nets, negative
balanced-base numbers, and exact arithmetic above 64 bits.

## CleverLang

Using CleverLang 0.4.2, compile and run a part from its directory:

```sh
cd 22/02
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
build/solution < ../input.txt
```

The local `clever.toml` imports `aoc2022.runPart` from the year-root package.
It passes stdin, stdout, stderr and arguments separately because only `main`
may receive CleverLang's `Io` bundle. Collections containing imported records use
the standard-library `HashMap` and `HashSet`, avoiding CleverLang 0.4.2's built-in
`Map` and `Set` import limitation.
Part entries take no arguments, read stdin, and print `CleverLang: ANSWER`.
Multiline CRT output is preserved. Invalid arguments and malformed inputs exit
nonzero.

The shared CLI and native checks run from the year root:

```sh
clever check common.clvr
clever fmt --check common.clvr */*/solution.clvr
mkdir -p build
clever c common.clvr --exe --release -o build/cleverlang-solution
build/cleverlang-solution --self-test
build/cleverlang-solution 22 2 < 22/input.txt
```

The shared CLI accepts `DAY PART` and reads stdin. Self-tests run native
assertions, not formal proofs.

Monkey worry levels and expression fractions use native arbitrary-precision
integer arithmetic. Other puzzle arithmetic uses checked 64-bit integers.
Rock cycles are checked against the depths actually probed. Cube edges are
derived from the input net. Sensor searches use row 2000000 and bound 4000000.

Self-tests cover every part, all shared examples, and additional parser,
simulation, search, duplicate-value, signed-arithmetic, and cube-net edge cases.
