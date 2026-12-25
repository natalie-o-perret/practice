"""Check both prebuilt native executables without changing puzzle inputs.

Run from any directory after building blood/build/solution and
cleverlang/build/solution. Python is used only as a test oracle.
"""

import importlib.util
import itertools
from pathlib import Path
import random
import subprocess
import sys
import tempfile

YEAR = Path(__file__).resolve().parents[1]
ROOT = YEAR.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from test_solutions import answer_matches, load_examples


def reference(day):
    path = YEAR / "python" / f"day{day:02}.py"
    spec = importlib.util.spec_from_file_location(f"reference{day}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.solve


def main():
    binaries = {
        "Blood": YEAR / "blood/build/solution",
        "CleverLang": YEAR / "cleverlang/build/solution",
    }
    runs = 0
    with tempfile.TemporaryDirectory(prefix="aoc-2021-", dir="/tmp/opencode") as directory:
        path = Path(directory) / "input.txt"

        def check(day, part, source, answer=None, invalid=False):
            nonlocal runs
            path.write_text(source)
            for label, binary in binaries.items():
                command = [str(binary), str(day), str(part)]
                if label == "Blood":
                    command.append(str(path))
                result = subprocess.run(
                    command,
                    input=source,
                    text=True,
                    capture_output=True,
                    timeout=120,
                )
                output = result.stdout + result.stderr
                if invalid:
                    assert result.returncode != 0, (label, day, part, source)
                else:
                    assert result.returncode == 0 and answer_matches(output, label + ":", answer), (
                        label, day, part, answer, result.returncode, output
                    )
                runs += 1

        examples = load_examples(ROOT, 2021)
        for example in examples:
            for part, answer in enumerate(example["answers"], 1):
                check(example["day"], part, example["input"], answer)
        print(f"PASS shared examples: {sum(len(e['answers']) for e in examples)} per language")

        cases = [
            (9, "01221012210"),
            (9, "0109010"),
            (12, "start-A\nA-B\nB-end"),
            (12, "start-A\nA-B\nstart-end"),
            (12, "start-a\na-A\nA-B\na-end"),
            (16, "D2FE29"),
            (16, "D2FE"),
            (16, "38006F45291201"),
            (18, "[1,2,3]"),
            (18, "[true,2]"),
            (18, "[-1,2]"),
            (18, "3"),
            (20, "#" * 512 + "\n\n.\n"),
            (24, "inp w\ndiv w 0"),
            (24, "add z 0"),
            (25, ">."),
            (25, "."),
        ]
        rng = random.Random(2021)
        for x, y in itertools.product(range(-4, 5), repeat=2):
            cases.append((17, f"target area: x={x}..{x}, y={y}..{y}"))
        for _ in range(20):
            instructions = []
            for _ in range(20):
                axes = []
                for axis in "xyz":
                    low, high = sorted((rng.randrange(-5, 6), rng.randrange(-5, 6)))
                    axes.append(f"{axis}={low}..{high}")
                instructions.append(rng.choice(("on ", "off ")) + ",".join(axes))
            cases.append((22, "\n".join(instructions)))
        for _ in range(12):
            algorithm = "".join(rng.choice(".#") for _ in range(512))
            cases.append((20, algorithm + "\n\n#..\n.##\n#.#\n"))
        for _ in range(10):
            rules = [a + b + " -> " + rng.choice("ABC") for a, b in itertools.product("ABC", repeat=2)]
            cases.append((14, "ABAC\n\n" + "\n".join(rules)))
            rows = ["".join(str(rng.randrange(1, 10)) for _ in range(4)) for _ in range(3)]
            cases.append((15, "\n".join(rows)))
        for day, source in cases:
            solve = reference(day)
            for part in range(1, 2 if day == 25 else 3):
                try:
                    answer = solve(source, part)
                except ValueError:
                    check(day, part, source, invalid=True)
                else:
                    check(day, part, source, answer)
        print(f"PASS differential and error cases: {len(cases)} inputs")

        malformed = {
            1: "-1", 2: "backwards 2", 3: "01\n1", 4: "1\n\n1 2",
            5: "0,0 -> 1,2", 6: "9", 7: "x", 8: "ab | ab",
            9: "1x", 10: ")x", 11: "ab", 12: "a-b", 13: "1,2",
            14: "AB\nAB -> C\nAB -> D", 15: "0", 16: "X2FE28",
            17: "target area: x=2..1, y=0..0", 18: "[1,2,3]",
            19: "--- scanner 0 ---\n1,2,3\n1,2,3", 20: ".\n\n.",
            21: "Player 1 starting position: 11\nPlayer 2 starting position: 1",
            22: "on x=2..1,y=0..0,z=0..0", 23: "bad", 24: "inp q", 25: "x",
        }
        for day, source in malformed.items():
            check(day, 2 if day != 25 else 1, source, invalid=True)
        for day in range(1, 26):
            check(day, 1, "", invalid=True)
        for day, part in [(0, 1), (26, 1), (1, 0), (1, 3), (25, 2)]:
            check(day, part, "1", invalid=True)
    print(f"PASS {runs} native CLI runs")


if __name__ == "__main__":
    main()
