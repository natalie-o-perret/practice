# Advent of Code 2019 in Blood

All 49 computational parts run natively, including the text adventure.
Shared Intcode supports sparse memory, relative addressing, pausing and independent snapshots.

```sh
blood check
blood test
blood lint
blood build --release -o build/solution
build/solution DAY PART INPUT_PATH
```

The CLI prints one `Blood: ` answer. Display answers retain their line breaks.
Invalid arguments or malformed puzzle input exit nonzero.
Day 25 only accepts part 1.

Puzzle constants match the original solutions: 25 by 6 image layers, 1000 moon steps,
100 FFT phases, a 100 by 100 tractor-beam square and 200 recursive bug minutes.
The adventure tests candidate items in disposable snapshots, including taking,
inventory checks and dropping. Bounded trials reject non-terminating items.
