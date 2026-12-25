# Advent of Code 2022 in Blood

Native solutions for all 49 computational parts. Day 25 has only part 1.

```sh
blood run aoc2022.main -- 22 2 /path/to/input.txt
blood check
blood test
blood lint
```

The CLI accepts `DAY PART INPUT_PATH` and prints `Blood: ANSWER`, including
multiline CRT output. Invalid arguments and malformed inputs exit nonzero.

Monkey worry levels use standard-library big integers. Monkey expressions use
the pinned first-party `rational` package for exact fractions. Other puzzle
arithmetic uses checked 64-bit integers.

The rock simulation only skips a repeated state after checking that no collision
probe reached below its matching window. Cube edges are derived from the input
net, not from a fixed layout. Sensor searches use the puzzle's row 2000000 and
bound 4000000.

Native tests cover every part, the shared examples, and edge cases including
self-targeting monkeys, duplicate packets and values, alternate cube nets,
negative balanced-base numbers, and exact arithmetic above 64 bits.
