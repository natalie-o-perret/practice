# Advent of Code 2020 in CleverLang

Native solvers for days 1-24, both parts. Day 25 returns an explicit unsupported error.

```sh
clever check solution.clvr
clever fmt --check solution.clvr
mkdir -p build
clever c solution.clvr --exe --release -o build/solution
build/solution --self-test
build/solution 1 2 < /path/to/input.txt
```

The cli prints one `CleverLang: ` answer. Invalid arguments and malformed inputs fail.
Day 9 uses the puzzle's 25-number preamble. Native self-tests also cover the 5-number sample.
Docking addresses stay symbolic, including masks with all 36 bits floating.
Docking totals and corner products use checked 128-bit arithmetic. Other integers use checked 64-bit arithmetic.
The 256 MiB heap limit accommodates the 30-million-turn memory game.
