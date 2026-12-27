"""Run native solutions against shared examples without touching personal inputs."""

import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parent
LANGUAGES = {
    "fsharp": "F#",
    "csharp": "C#",
    "python": "Python",
    "clojure": "Clojure",
    "rust": "Rust",
    "zig": "Zig",
    "go": "Go",
    "gleam": "Gleam",
    "blood": "Blood",
    "cleverlang": "CleverLang",
}


def load_examples(root, year=None):
    pattern = str(year) if year is not None else "[0-9][0-9][0-9][0-9]"
    paths = [root / "examples.json", *sorted(root.glob(pattern + "/examples.json"))]
    return [
        example
        for path in paths
        for example in json.loads(path.read_text())
        if year is None or example["year"] == year
    ]


def answer_matches(output, label, answer):
    lines = output.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(label)]
    expected = f"{label} {answer}".splitlines()
    return len(starts) == 1 and lines[starts[0] : starts[0] + len(expected)] == expected


def missing_examples(examples, year=None, days=None):
    required = set()
    for selected_year in [year] if year is not None else range(2015, 2026):
        last_day = 12 if selected_year == 2025 else 25
        for day in range(1, last_day + 1):
            if days is not None and day not in days:
                continue
            required.add((selected_year, day, 1))
            if day != last_day:
                required.add((selected_year, day, 2))
    declared = {
        (example["year"], example["day"], part)
        for example in examples
        for part in range(1, len(example["answers"]) + 1)
    }
    return required - declared


def copy_solutions(source, sandbox, years):
    artifacts = {
        "input.txt",
        "build",
        "target",
        "bin",
        "obj",
        ".zig-cache",
        "zig-out",
        "__pycache__",
        ".cpcache",
        ".blood",
    }

    def excluded(directory, names):
        return {
            name
            for name in names
            if name in artifacts
            or (Path(directory) == source and name.isdecimal() and name not in years)
        }

    shutil.copytree(source, sandbox, symlinks=True, ignore=excluded)


def run_command(command, cwd, environment, input_text=None):
    with subprocess.Popen(
        command,
        cwd=cwd,
        env=environment,
        stdin=subprocess.PIPE if input_text is not None else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    ) as process:
        try:
            stdout, stderr = process.communicate(input=input_text, timeout=300)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            stdout, stderr = process.communicate()
            return subprocess.CompletedProcess(
                command, 124, stdout, stderr + "\nTimed out after 300 seconds\n"
            )
        return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)


def build_blood(source, binary, environment):
    if not source.is_file():
        raise SystemExit(f"FAIL blood: missing native source {source}")
    binary.parent.mkdir(parents=True, exist_ok=True)
    day, part = source.parent.parent.name, source.parent.name
    year = source.parent.parent.parent.name
    helper = Path(__file__).with_name("stage_blood_package.sh")
    result = run_command(
        [
            "bash", str(helper), str(source), "build", "--release",
            f"aoc{year}.day{day}.part{part}.main", "-o", str(binary),
        ],
        source.parent,
        environment,
    )
    if result.returncode:
        raise SystemExit(
            f"FAIL blood compile {source} (exit {result.returncode})\n"
            f"{result.stdout}{result.stderr}"
        )
    return binary


def compile_cleverlang(source, binary, environment):
    if not source.is_file():
        raise SystemExit(f"FAIL cleverlang: missing native source {source}")
    binary.parent.mkdir(parents=True, exist_ok=True)
    result = run_command(
        ["clever", "c", str(source), "--exe", "--release", "-o", str(binary)],
        source.parent,
        environment,
    )
    if result.returncode:
        raise SystemExit(
            f"FAIL cleverlang compile {source} (exit {result.returncode})\n"
            f"{result.stdout}{result.stderr}"
        )
    return binary


def build_cleverlang(sandbox, year, environment):
    year_directory = sandbox / str(year)
    binary = compile_cleverlang(
        year_directory / "common.clvr",
        year_directory / "build/cleverlang-solution",
        environment,
    )
    result = run_command([str(binary), "--self-test"], sandbox, environment)
    if result.returncode:
        raise SystemExit(
            f"FAIL {year} cleverlang self-tests (exit {result.returncode})\n"
            f"{result.stdout}{result.stderr}"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--language",
        nargs="+",
        choices=LANGUAGES,
        default=[
            language for language in LANGUAGES if language not in {"blood", "cleverlang"}
        ],
    )
    parser.add_argument("--year", type=int)
    parser.add_argument("--day", type=int, nargs="+")
    parser.add_argument(
        "--slow", action="store_true", help="include expensive full-scale examples"
    )
    args = parser.parse_args()
    available = load_examples(ROOT, args.year)
    missing = missing_examples(available, args.year, args.day)
    if missing:
        names = ", ".join(
            f"{year}/{day:02d}/{part:02d}" for year, day, part in sorted(missing)
        )
        parser.error("missing example coverage: " + names)
    examples = [
        example
        for example in available
        if (args.day is None or example["day"] in args.day)
        and (args.slow or not example.get("slow"))
    ]
    if not examples:
        parser.error("no examples match the selection")

    runs = 0
    environment = {**os.environ, "DOTNET_CLI_TELEMETRY_OPTOUT": "1"}
    with tempfile.TemporaryDirectory(prefix="aoc-test-") as temporary:
        environment["ZIG_GLOBAL_CACHE_DIR"] = str(Path(temporary) / "zig-cache")
        sandbox = Path(temporary) / "advent-of-code"
        copy_solutions(ROOT, sandbox, {str(example["year"]) for example in examples})
        clever_binaries = {}
        blood_binaries = {}
        clever_years = set()
        for example in examples:
            day = sandbox / str(example["year"]) / f"{example['day']:02d}"
            (day / "input.txt").write_text(example["input"])
            for part, answer in enumerate(example["answers"], start=1):
                for language in args.language:
                    if language == "blood":
                        part_directory = day / f"{part:02d}"
                        if part_directory not in blood_binaries:
                            blood_binaries[part_directory] = build_blood(
                                part_directory / "solution.blood",
                                sandbox / str(example["year"]) / "build"
                                / f"blood-{example['day']:02d}-{part:02d}",
                                environment,
                            )
                        result = run_command(
                            [str(blood_binaries[part_directory])],
                            part_directory,
                            environment,
                        )
                    elif language == "cleverlang":
                        year = example["year"]
                        if year not in clever_years:
                            build_cleverlang(sandbox, year, environment)
                            clever_years.add(year)
                        part_directory = day / f"{part:02d}"
                        if part_directory not in clever_binaries:
                            clever_binaries[part_directory] = compile_cleverlang(
                                part_directory / "solution.clvr",
                                sandbox / str(year) / "build"
                                / f"cleverlang-{example['day']:02d}-{part:02d}",
                                environment,
                            )
                        result = run_command(
                            [str(clever_binaries[part_directory])],
                            part_directory,
                            environment,
                            example["input"],
                        )
                    else:
                        result = run_command(
                            ["bash", str(day / f"{part:02d}" / "run_all.sh"), language],
                            sandbox,
                            environment,
                        )
                    output = result.stdout + result.stderr
                    label = LANGUAGES[language] + ":"
                    expected = f"{label} {answer}"
                    if result.returncode or not answer_matches(output, label, answer):
                        raise SystemExit(
                            f"FAIL {example['year']}/{example['day']:02d}/{part:02d} {language}"
                            f" (exit {result.returncode}, expected {expected!r})\n{output}"
                        )
                    runs += 1
            print(
                f"PASS {example['year']}/{example['day']:02d}: {len(args.language)} languages",
                flush=True,
            )
    print(f"PASS {runs} solver runs")


if __name__ == "__main__":
    main()
