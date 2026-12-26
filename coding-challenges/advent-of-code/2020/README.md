# Advent of Code 2020 native solutions

Blood and CleverLang solve days 1-24, both parts. Their day 25 entries return an explicit unsupported error without reading input.
Each part has `solution.blood`, `solution.clvr` and a local `clever.toml`. Shared Blood helpers and tests live in `blood/`, with CleverLang in `common.clvr`.

## Blood

From this directory:

```sh
blood run aoc2020.main -- 1 2 /path/to/input.txt
mkdir -p build
blood build --release aoc2020.main -o build/blood-solution
blood check
blood test
blood lint
```

From a part directory, for example `01/02`:

```sh
blood run --release aoc2020.day01.part02.main
```

The part entry reads `../input.txt`. The cli prints one `Blood: ` answer. Invalid arguments and malformed inputs fail.
Day 9 uses the puzzle's 25-number preamble. Its unit tests also cover the 5-number sample.
Docking addresses stay symbolic, including masks with all 36 bits floating.
The first-party `uint` package supplies exact 128-bit docking totals and corner products.
Other integer arithmetic is checked 64-bit arithmetic.

## CleverLang

From this directory:

```sh
clever check common.clvr
clever fmt --check common.clvr
mkdir -p build
clever c common.clvr --exe --release -o build/cleverlang-solution
build/cleverlang-solution --self-test
build/cleverlang-solution 1 2 < /path/to/input.txt
```

From a part directory, for example `01/02`:

```sh
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
build/solution < ../input.txt
```

The compiler supplies the bundled standard library. The cli prints one `CleverLang: ` answer. Invalid arguments and malformed inputs fail.
Day 9 uses the puzzle's 25-number preamble. Native self-tests also cover the 5-number sample.
Docking addresses stay symbolic, including masks with all 36 bits floating.
Docking totals and corner products use checked 128-bit arithmetic. Other integers use checked 64-bit arithmetic.
The 256 MiB heap limit accommodates the 30-million-turn memory game.

## Compiler compatibility

Blood's nested mains wire the concrete filesystem and stdio providers. The shared `runPart` helper declares those service needs and handles input and output without changing the shared cli entry.
The multi-entry manifest omits `entry`, so select `aoc2020.main` explicitly for the shared cli. Setting one manifest entry prevents the other mains from wiring their providers in Blood 0.0.19.
CleverLang 0.4.2 only lets `main` receive `Io`, so `runPart` takes its individual capabilities instead.
Each local CleverLang entry repeats the 256 MiB heap limit, since imported limits do not carry over.
That compiler also rejects imported record keys in maps and sets. Coordinate keys use lossless fixed-width bytes, or comma-separated unsigned coordinates for monster coverage. The neighbour-counting and coverage algorithms stay the same.
