# Advent of Code 2017 in Blood

All 49 computational parts: days 1-24 have two parts, day 25 has one.

From this directory:

```sh
blood check
blood test
blood lint
blood run --release -- DAY PART INPUT_PATH
```

The CLI prints one `Blood: ` answer and rejects invalid arguments or input.
Day 20 uses the locked first-party `uint` package for exact quadratic arithmetic.
Other arithmetic and collision times use checked signed 64-bit integers.
Day 23 optimises only the complete recognised factor loop and interprets other programs.
