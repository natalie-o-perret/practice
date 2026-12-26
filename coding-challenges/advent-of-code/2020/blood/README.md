# Advent of Code 2020 in Blood

Native solvers for days 1-24, both parts. Day 25 returns an explicit unsupported error.

```sh
blood run aoc2020.main -- 1 2 /path/to/input.txt
blood check
blood test
blood lint
```

The cli prints one `Blood: ` answer. Invalid arguments and malformed inputs fail.
Day 9 uses the puzzle's 25-number preamble. Its unit tests also cover the 5-number sample.
Docking addresses stay symbolic, including masks with all 36 bits floating.
The first-party `uint` package supplies exact 128-bit docking totals and corner products.
Other integer arithmetic is checked 64-bit arithmetic.
