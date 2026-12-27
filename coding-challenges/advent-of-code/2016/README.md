# Advent of Code 2016

[Official puzzles](https://adventofcode.com/2016)

Days 01-25 have native Python, F#, C#, Clojure, Rust, Zig, Go, Gleam, Blood and CleverLang solvers.
Day 25 has one computational part. Its final star is ceremonial.
Each part reads `../input.txt` from its own directory. Personal inputs are not included.

`examples.json` supplies shared CLI fixtures for all 49 computational parts.
Day 05 password searches and day 14 stretched hashing are marked slow.
Day 08 part 2 renders the full display with `#` and `.`.

## Shared primitives

`common/` contains MD5 and the assembunny VM used by days 12, 23 and 25.
The Gleam VM lives in the year-local `gleam/` package.
Zig uses the shared runner's `year` module from `common.zig`.
Each Blood `DAY/PART/solution.blood` contains its native solver and required helpers.
The year-root `package.blood` has `src: "."` and no pinned entry.
CleverLang imports the year-root `common.clvr` package through each part's `clever.toml`.
Both native languages have a `solution` entry beside the other languages in all 49 part directories.
Blood part entries provide only filesystem and stdio services, read `../input.txt` and print one `Blood: ANSWER`.
Their local `answer(source)` functions select a fixed part without calling another solver file.
`blood_cli.blood` contains only the compatibility CLI and dispatch to those local answers.
Cross-day native assertions live in `test_blood.blood`.
CleverLang part entries destructure `Io` and pass individual capabilities to `runPart`, since only `main` can receive `Io`.

Assembunny optimisations recognise the current instructions and validate positive, independent loop counters before skipping any work.
Clock detection accepts only a repeated full VM state with at least one intervening output.
It also tracks the next expected bit and rejects nonproductive cycles.
There is no finite-prefix acceptance or arbitrary instruction cutoff.
As with general program analysis, a candidate that runs forever without repeating its state can keep the clock search running.

Day 11 canonicalises element pairs during BFS.
Day 16 computes checksum block parity without materialising the large dragon disk.
Day 22 validates the capacity invariants before using a sliding-state search, with a full capacity-aware state search otherwise.

## Native checks

Run checks in a copied sandbox with synthetic parent inputs.
F# requires `dotnet fsi --define:DEBUG solution.fsx` to execute assertions.
Zig requires ReleaseSafe for both the root and shared year module.
Go requires the repository's Go 1.27 toolchain.
Use `ERL_FLAGS="+S 2:2"`, a private Zig cache, and the slot-0 lock when checking alongside other years.

From the year directory, run `blood check`, `blood test` and `blood lint`.
Run a Blood part from its directory with `blood run --release aoc2016.day01.part01.main`, adjusting the day and part.
Blood file mode does not load first-party packages, so use the namespace target.
For an isolated build, stage only one `solution.blood` with the year-root `package.blood` and optional lock, then build its explicit namespace target.

Check CleverLang with `clever check common.clvr` and `clever fmt --check common.clvr */*/solution.clvr`.
Build its shared CLI with `clever c common.clvr --exe --release -o build/cleverlang-solution`, then run `build/cleverlang-solution --self-test`.
From a part directory, build `clever c solution.clvr --exe --release -o ../../build/cleverlang-part` and run `../../build/cleverlang-part < ../input.txt`.
Create `build/` before compiling, and serialise heavyweight builds with `flock /tmp/opencode/aoc-native-build.lock` when checking alongside other years.

The Blood package has multiple entries, so select its shared CLI explicitly with `blood run --release aoc2016.main -- DAY PART INPUT_PATH`.
To build that CLI, run `blood build --release aoc2016.main -o build/blood-solution`.
The shared CleverLang CLI takes `DAY PART` with input on stdin.
