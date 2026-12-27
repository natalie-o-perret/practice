# Advent of Code 2019

[Official calendar](https://adventofcode.com/2019)

Each computational part has native Python, F#, C#, Clojure, Rust, Zig, Go, Gleam, Blood and CleverLang entrypoints. `examples.json` contains synthetic inputs and public examples, not personal puzzle inputs.

The year-local Intcode helpers share sparse memory, queued input and resumable output, blocked and halted events. Copying a VM also copies its pending input. Invalid instructions, write modes and negative addresses fail visibly. The bounded runner additionally returns `Running`, which lets day 25 reject non-terminating item traps in disposable snapshots.

Fixed-width VM variants use signed 64-bit words and checked arithmetic. Sparse memory has no fixed allocation or puzzle-specific address limit.

The VM self-checks cover relative addressing, sparse addresses, a quine, large multiplication, blocking, resuming, independent copies and repeated halts. Run the F# entrypoints with `dotnet fsi --define:DEBUG solution.fsx` to enable their assertions. Zig uses the year module supplied by the shared runner and `ReleaseSafe` for both modules.

Day 25 automatically explores rooms, tests item safety and searches inventory subsets. It caps silent computation and response size for trap detection. These limits can be raised for a larger adventure. The final part 2 is ceremonial and has no solver.

The general FFT path and exact full-cell tractor-beam search can be slow on large inputs. The beam search makes a quadratic number of probes in the search radius, without assuming convexity or monotonicity. Real-input runtimes have not been benchmarked.

## Blood and CleverLang

All 49 computational parts have `solution.blood` and `solution.clvr` beside the other languages. Each Blood file contains its actual solver, required helpers and a native answer test. Intcode, maze searches, scaffold planning and adventure exploration stay local to each part that needs them. Each file builds with just the year-root `package.blood`, without other puzzle sources. The year-root `blood_cli.blood` only dispatches to each part's `answer(source)` function. Cross-day native assertions live in `test_blood.blood`, with scaffold planner tests beside both local solvers.

Blood retains its existing monotone-boundary beam search for day 19 part 2, rather than the general full-cell search described above. Adventure trials retain their 1,000,000-instruction silent budget, 100,000-byte response limit and fewer-than-63-items subset bound.

CleverLang's shared native code lives in year-root `common.clvr`. CleverLang requires version 0.4.2. Its entries destructure `Io` and pass individual capabilities to `runPart`, since only `main` can receive `Io`.

Blood 0.0.19 refuses the existing Zig/Gleam symlinks before checking their file types. The shared runner automatically stages only native sources, compiles there, and runs the binary from the original part directory. It never copies inputs or changes unrelated links.

From a part directory, use the shared runner for Blood. For example, from `01/02`:

```sh
bash run_all.sh blood
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p ../../build
clever c solution.clvr --exe --release -o ../../build/cleverlang-part
../../build/cleverlang-part < ../input.txt
```

From the year root, the shared CLIs and native regression tests remain available. Blood is a multi-entry package, so the compatibility build names `aoc2019.main` explicitly. A part build uses its namespace, such as `aoc2019.day01.part02.main`, and the binary reads `../input.txt` from its working directory. File-mode `blood run solution.blood` does not load package dependencies, so build an explicit namespace target in a staged package instead:

```sh
bash ../stage_blood_package.sh "$PWD" check
bash ../stage_blood_package.sh "$PWD" test
bash ../stage_blood_package.sh "$PWD" lint
mkdir -p build
bash ../stage_blood_package.sh "$PWD" build --release aoc2019.main -o "$PWD/build/blood-solution"
build/blood-solution DAY PART INPUT_PATH
clever check common.clvr
clever fmt --check common.clvr */*/solution.clvr
clever c common.clvr --exe --release -o build/cleverlang-solution
build/cleverlang-solution --self-test
build/cleverlang-solution DAY PART < INPUT_PATH
```

Each CLI prints one `Blood: ` or `CleverLang: ` answer. Display answers retain their line breaks. Invalid arguments or malformed puzzle input exit nonzero. Day 25 only accepts part 1.

The shared native Intcode interpreters support sparse memory, relative addressing, pausing and independent snapshots. Puzzle constants match the original solutions: 25 by 6 image layers, 1000 moon steps, 100 FFT phases, a 100 by 100 tractor-beam square and 200 recursive bug minutes. The adventure tests candidate items in disposable snapshots, including taking, inventory checks and dropping. Bounded trials reject non-terminating items.
