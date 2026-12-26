# Advent of Code 2022 in CleverLang

Native solutions for all 49 computational parts, using CleverLang 0.4.2.
Day 25 has only part 1.

```sh
clever check solution.clvr
clever fmt --check solution.clvr
clever c solution.clvr --exe --release -o build/solution
build/solution --self-test
build/solution 22 2 < input.txt
```

The CLI accepts `DAY PART`, reads stdin, and prints `CleverLang: ANSWER`.
Multiline CRT output is preserved. Invalid arguments and malformed inputs exit
nonzero. Self-tests run native assertions, not formal proofs.

Monkey worry levels and expression fractions use native arbitrary-precision
integer arithmetic. Other puzzle arithmetic uses checked 64-bit integers.
Rock cycles are checked against the depths actually probed. Cube edges are
derived from the input net. Sensor searches use row 2000000 and bound 4000000.

Self-tests cover every part, all shared examples, and additional parser,
simulation, search, duplicate-value, signed-arithmetic, and cube-net edge cases.
