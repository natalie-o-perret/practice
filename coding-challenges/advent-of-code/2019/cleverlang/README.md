# Advent of Code 2019 in CleverLang

All 49 computational parts run natively with CleverLang 0.4.2.
The shared Intcode interpreter supports sparse memory, relative addressing,
pausing and independent snapshots.

```sh
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
build/solution --self-test
build/solution DAY PART < input.txt
```

The CLI prints one `CleverLang: ` answer. Display answers retain their line breaks.
Invalid arguments or malformed puzzle input exit nonzero.
Day 25 only accepts part 1.

Puzzle constants match the original solutions: 25 by 6 image layers, 1000 moon steps,
100 FFT phases, a 100 by 100 tractor-beam square and 200 recursive bug minutes.
The adventure tests items in disposable snapshots. Bounded trials reject looping items.
