# Advent of Code 2025 in Blood

Native solutions for days 1-11, both parts, and day 12, part 1.

```sh
blood run aoc2025.main -- DAY PART INPUT_PATH
blood check
blood test
blood lint
```

The CLI prints one `Blood: ANSWER` line and rejects invalid arguments or inputs.
`uint` is Blood's first-party package for checked 128-bit arithmetic.

The algorithms include interval unions and Mobius sums for repeated IDs,
coordinate compression for filled rectangles, exact parity lifting for button
presses, and rotation/reflection-aware backtracking for present packing.
Day 8 uses the puzzle's 1000-pair setting for part 1.

Input limits match the existing native solutions: day 2 IDs have at most 18
digits, day 8 has 2-3000 boxes with coordinates within +/-10^9, day 9 has
2-2000 distinct points within 0..10^9 and at most four million compressed
cells, and day 10 has at most 20 buttons, 60 lights and targets up to 10^9.
Day 5 IDs are unsigned 64-bit values. Wide sums, worksheet arithmetic and
path counts use checked unsigned 128-bit values. Overflow is rejected.
Exact day 10 and day 12 searches can be exponential on difficult inputs.
