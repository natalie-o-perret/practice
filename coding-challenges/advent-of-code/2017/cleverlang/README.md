# Advent of Code 2017 in CleverLang

All 49 computational parts: days 1-24 have two parts, day 25 has one.
Uses CleverLang 0.4.2 and its bundled standard library.

From this directory, with `clever` on PATH:

```sh
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
build/solution --self-test
build/solution DAY PART < INPUT_PATH
```

The CLI prints one `CleverLang: ` answer and rejects invalid arguments or input.
Arithmetic is checked, with 128-bit quadratic discriminants and 64-bit collision times.
Day 23 optimises only the complete recognised factor loop and interprets other programs.
