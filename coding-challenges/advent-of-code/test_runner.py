import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from test_solutions import (
    answer_matches,
    build_blood,
    build_cleverlang,
    copy_solutions,
    load_examples,
    main as check_solutions,
    missing_examples,
    run_command,
)


class LayoutTest(unittest.TestCase):
    def test_native_entries_sit_beside_the_other_languages(self):
        root = Path(__file__).resolve().parent
        parts = sorted(root.glob("[0-9][0-9][0-9][0-9]/[0-9][0-9]/[0-9][0-9]/run_all.sh"))
        self.assertEqual(len(parts), 513)
        for wrapper in parts:
            for name in ("solution.blood", "solution.clvr", "solution.gleam", "clever.toml"):
                with self.subTest(part=wrapper.parent.relative_to(root), source=name):
                    self.assertTrue((wrapper.parent / name).is_file())
            self.assertFalse((wrapper.parent / "src/solution.gleam").exists())
            source = (wrapper.parent / "solution.blood").read_text()
            year = wrapper.parent.parent.parent.name
            with self.subTest(part=wrapper.parent.relative_to(root)):
                self.assertIn("pub fn answer(", source)
                self.assertNotIn(f"aoc{year}.runPart(", source)
                self.assertNotIn(f"aoc{year}.solve(", source)
        for year in range(2015, 2026):
            with self.subTest(year=year):
                self.assertTrue((root / str(year) / "package.blood").is_file())
                self.assertTrue((root / str(year) / "blood_cli.blood").is_file())
                self.assertFalse([
                    path for path in (root / str(year) / "blood").glob("*.blood")
                    if path.is_file()
                ])
                self.assertFalse((root / str(year) / "blood/package.blood").exists())
                self.assertFalse((root / str(year) / "cleverlang/solution.clvr").exists())


class RunnerTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="aoc runner-")
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.part = self.directory / "2015" / "01" / "01"
        self.part.mkdir(parents=True)
        (self.part.parent.parent / "package.blood").write_text(
            'Package { name: "aoc2015", src: "." }\n'
        )
        self.tools = self.directory / "tools"
        self.tools.mkdir()
        self.log = self.directory / "calls"
        self.bash = shutil.which("bash")
        runner = Path(__file__).resolve().parent / "run_solutions.sh"
        self.wrapper = self.part / "run_all.sh"
        self.wrapper.write_text(
            f'ulimit -c 0\nsource {shlex.quote(str(runner))}\nrun_all_solutions Test "$@"\n'
        )
        self.environment = {
            **os.environ,
            "PATH": str(self.tools) + os.pathsep + os.environ["PATH"],
            "CALL_LOG": str(self.log),
        }

    def tool(self, name, status=0):
        path = self.tools / name
        path.write_text(
            f'#!{self.bash}\nprintf \'%s\\n\' "{name}:$PWD:$*" >> "$CALL_LOG"\nexit {status}\n'
        )
        path.chmod(0o755)

    def run_wrapper(self, *languages):
        return subprocess.run(
            [self.bash, str(self.wrapper), *languages],
            cwd=self.directory,
            env=self.environment,
            capture_output=True,
            text=True,
        )

    def blood_compiler(self, binary_status=0):
        self.tool("blood")
        (self.tools / "blood").write_text(
            f"#!{self.bash}\n"
            'printf "%s\\n" "blood:$PWD:$*" >> "$CALL_LOG"\n'
            'output=${!#}\n'
            f"printf '%s\\n' {shlex.quote('#!' + self.bash)} 'exit {binary_status}' > \"$output\"\n"
            'chmod +x "$output"\n'
        )

    def test_selected_languages_run_from_part_directory(self):
        self.tool("go")
        self.tool("python3")
        result = self.run_wrapper("go", "python")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.log.read_text().splitlines(),
            [f"go:{self.part}:run solution.go", f"python3:{self.part}:solution.py"],
        )

    def test_failure_is_not_hidden_and_stops_the_batch(self):
        self.tool("python3", status=7)
        self.tool("go")
        result = self.run_wrapper("python", "go")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_zig_without_year_module_uses_standalone_command(self):
        self.tool("zig")
        result = self.run_wrapper("zig")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.log.read_text().splitlines(),
            [f"zig:{self.part}:run solution.zig -O ReleaseSafe"],
        )

    def test_zig_can_import_the_shared_year_module(self):
        self.tool("zig")
        (self.part.parent.parent / "common.zig").write_text("pub const value = 42;\n")
        result = self.run_wrapper("zig")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.log.read_text().splitlines(),
            [
                f"zig:{self.part}:run -O ReleaseSafe --dep year -Mroot=solution.zig -O ReleaseSafe -Myear=../../common.zig"
            ],
        )

    def test_default_runs_all_ten_languages(self):
        for name in ("dotnet", "python3", "clojure", "cargo", "zig", "go", "gleam", "blood", "clever"):
            self.tool(name)
        self.blood_compiler()
        (self.part / "Cargo.toml").touch()
        (self.part / "solution.gleam").touch()
        (self.part / "gleam.toml").write_text('name = "solution"\nversion = "1.0.0"\n')
        (self.part / "solution.blood").touch()
        (self.part / "solution.clvr").touch()
        (self.part.parent / "input.txt").write_text("()())\n")
        (self.tools / "clever").write_text(
            f"#!{self.bash}\n"
            'printf "%s\\n" "clever:$PWD:$*" >> "$CALL_LOG"\n'
            'output=${!#}\n'
            f"printf '%s\\n' {shlex.quote('#!' + self.bash)} 'exit 0' > \"$output\"\n"
            'chmod +x "$output"\n'
        )
        result = self.run_wrapper()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            [line.split(":", 1)[0] for line in self.log.read_text().splitlines()],
            ["dotnet", "dotnet", "python3", "clojure", "cargo", "zig", "go", "gleam", "blood", "clever"],
        )

    def test_relative_runner_source_still_finds_helpers_after_changing_directory(self):
        runner = Path(__file__).resolve().parent / "run_solutions.sh"
        relative = os.path.relpath(runner, self.directory)
        self.wrapper.write_text(
            f'source {shlex.quote(relative)}\nrun_all_solutions Test "$@"\n'
        )
        self.tool("gleam")
        (self.part / "solution.gleam").touch()
        (self.part / "gleam.toml").write_text('name = "solution"\nversion = "1.0.0"\n')
        result = self.run_wrapper("gleam")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("run -m solution", self.log.read_text())

    def test_missing_gleam_source_fails_without_falling_back(self):
        self.tool("gleam")
        result = self.run_wrapper("gleam")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Missing flat Gleam solution", result.stderr)
        self.assertFalse(self.log.exists())

    def test_failed_gleam_run_stops_the_batch(self):
        self.tool("gleam", status=7)
        self.tool("python3")
        (self.part / "solution.gleam").touch()
        (self.part / "gleam.toml").write_text('name = "solution"\nversion = "1.0.0"\n')
        result = self.run_wrapper("gleam", "python")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_blood_runs_the_local_part_entry(self):
        self.blood_compiler()
        (self.part / "solution.blood").touch()
        result = self.run_wrapper("blood")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.log.read_text().splitlines()
        self.assertEqual(len(calls), 1)
        self.assertIn(
            ":build --release aoc2015.day01.part01.main -o ", calls[0]
        )
        self.assertNotIn(str(self.part), calls[0].split(":build", 1)[0])

    def test_missing_blood_source_fails_without_falling_back(self):
        self.tool("blood")
        result = self.run_wrapper("blood")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Missing Blood solution", result.stderr)
        self.assertFalse(self.log.exists())

    def test_failed_blood_solver_stops_the_batch(self):
        self.blood_compiler(binary_status=7)
        self.tool("python3")
        (self.part / "solution.blood").touch()
        result = self.run_wrapper("blood", "python")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_blood_stages_only_its_local_solution_and_runs_from_the_part(self):
        year = self.part.parent.parent
        (year / "blood").mkdir()
        (year / "blood/app.blood").touch()
        (year / "package.lock").write_text("locked dependencies\n")
        (year / "blood_cli.blood").write_text("namespace aoc2015\n")
        (year / "test_blood.blood").write_text("namespace aoc2015\n")
        (year / "shared.zig").write_text("leave this alone\n")
        (self.part / "puzzle.zig").symlink_to("../../shared.zig")
        (self.part / "solution.blood").touch()
        other = self.part.parent / "02"
        other.mkdir()
        (other / "solution.blood").touch()
        source = self.part.parent / "input.txt"
        source.write_text("original input\n")
        self.environment["TMPDIR"] = str(self.directory)
        self.tool("blood")
        (self.tools / "blood").write_text(
            f"#!{self.bash}\n"
            'printf "%s\\n" "blood:$PWD:$*" >> "$CALL_LOG"\n'
            'find . -type f -print >> "$CALL_LOG"\n'
            'output=${!#}\n'
            f"printf '%s\\n' {shlex.quote('#!' + self.bash)} "
            "'printf \"native:%s:%s\\n\" \"$PWD\" \"$*\" >> \"$CALL_LOG\"' "
            "'printf \"Blood: %s\\n\" \"$(cat ../input.txt)\"' > \"$output\"\n"
            'chmod +x "$output"\n'
        )
        result = self.run_wrapper("blood")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Blood: original input\n", result.stdout)
        calls = self.log.read_text().splitlines()
        self.assertIn("build --release aoc2015.day01.part01.main -o ", calls[0])
        self.assertEqual(set(calls[1:-1]), {
            "./package.blood", "./package.lock", "./01/01/solution.blood",
        })
        self.assertEqual(calls[-1], f"native:{self.part}:")
        self.assertEqual(source.read_text(), "original input\n")
        self.assertTrue((self.part / "puzzle.zig").is_symlink())
        self.assertEqual((year / "shared.zig").read_text(), "leave this alone\n")
        self.assertFalse(list(self.directory.glob("tmp.*")))
        self.assertFalse(list(self.directory.glob("aoc-blood.*")))

    def test_failed_blood_staged_build_stops_the_batch_and_cleans_up(self):
        year = self.part.parent.parent
        (year / "blood_cli.blood").touch()
        (self.part / "solution.blood").touch()
        (self.part / "unrelated.zig").symlink_to("../../blood_cli.blood")
        self.environment["TMPDIR"] = str(self.directory)
        self.tool("blood", status=7)
        self.tool("python3")
        result = self.run_wrapper("blood", "python")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(self.log.read_text().splitlines()), 1)
        self.assertFalse(list(self.directory.glob("tmp.*")))
        self.assertFalse(list(self.directory.glob("aoc-blood.*")))
        self.assertTrue((self.part / "unrelated.zig").is_symlink())

    def test_blood_package_staging_preserves_native_symlinks_for_validation(self):
        year = self.part.parent.parent
        (year / "original.blood").write_text("native source\n")
        (year / "blood_cli.blood").symlink_to("original.blood")
        (self.part / "solution.blood").touch()
        self.environment["TMPDIR"] = str(self.directory)
        self.tool("blood")
        (self.tools / "blood").write_text(
            f"#!{self.bash}\n"
            'test -L blood_cli.blood || exit 9\n'
            'printf "%s\\n" "$*" > "$CALL_LOG"\n'
        )
        helper = Path(__file__).resolve().parent / "stage_blood_package.sh"
        result = subprocess.run(
            [self.bash, str(helper), str(year), "check"],
            cwd=self.directory, env=self.environment, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text(), "check\n")
        self.assertFalse(list(self.directory.glob("aoc-blood.*")))

    def test_blood_year_staging_includes_cli_tests_and_local_solutions(self):
        year = self.part.parent.parent
        (year / "blood_cli.blood").touch()
        (year / "test_blood.blood").touch()
        (self.part / "solution.blood").touch()
        other = self.part.parent / "02"
        other.mkdir()
        (other / "solution.blood").touch()
        (self.part / "unrelated.zig").symlink_to("../../blood_cli.blood")
        self.tool("blood")
        (self.tools / "blood").write_text(
            f"#!{self.bash}\n"
            'find . -type f -print > "$CALL_LOG"\n'
        )
        alias = self.directory / "year alias"
        alias.symlink_to(year, target_is_directory=True)
        helper = Path(__file__).resolve().parent / "stage_blood_package.sh"
        result = subprocess.run(
            [self.bash, str(helper), str(alias), "check"],
            cwd=self.directory, env=self.environment, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(set(self.log.read_text().splitlines()), {
            "./package.blood", "./blood_cli.blood", "./test_blood.blood",
            "./01/01/solution.blood", "./01/02/solution.blood",
        })

    def test_cleverlang_compiles_and_runs_with_input_then_cleans_up(self):
        source = self.part / "solution.clvr"
        source.touch()
        (self.part.parent / "input.txt").write_text("()())\n")
        self.environment["TMPDIR"] = str(self.directory)
        self.tool("clever")
        (self.tools / "clever").write_text(
            f"#!{self.bash}\n"
            'printf "%s\\n" "clever:$PWD:$*" >> "$CALL_LOG"\n'
            'output=${!#}\n'
            f"printf '%s\\n' {shlex.quote('#!' + self.bash)} "
            "'printf \"native:%s:%s:%s\\n\" \"$PWD\" \"$*\" \"$(cat)\" "
            ">> \"$CALL_LOG\"' > \"$output\"\n"
            'chmod +x "$output"\n'
        )
        result = self.run_wrapper("cleverlang")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.log.read_text().splitlines()
        self.assertEqual(len(calls), 2)
        self.assertTrue(
            calls[0].startswith(
                f"clever:{self.part}:c solution.clvr --exe --release -o "
            )
        )
        self.assertEqual(calls[1], f"native:{self.part}::()())")
        self.assertFalse(list(self.directory.glob("tmp.*")))

    def test_missing_cleverlang_source_fails_without_falling_back(self):
        self.tool("clever")
        result = self.run_wrapper("cleverlang")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Missing CleverLang solution", result.stderr)
        self.assertFalse(self.log.exists())

    def test_failed_cleverlang_compile_stops_the_batch_and_cleans_up(self):
        source = self.part / "solution.clvr"
        source.touch()
        self.environment["TMPDIR"] = str(self.directory)
        self.tool("clever", status=7)
        self.tool("python3")
        result = self.run_wrapper("cleverlang", "python")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(self.log.read_text().splitlines()), 1)
        self.assertFalse(list(self.directory.glob("tmp.*")))

    def test_failed_rust_build_cleans_up_its_temporary_binary(self):
        self.tool("rustc", status=9)
        self.environment["TMPDIR"] = str(self.directory)
        result = self.run_wrapper("rust")
        self.assertEqual(result.returncode, 9)
        self.assertIn("-C overflow-checks=yes", self.log.read_text())
        self.assertFalse(list(self.directory.glob("tmp.*")))

    def test_cargo_keeps_user_flags_and_enables_arithmetic_checks(self):
        self.tool("cargo")
        (self.tools / "cargo").write_text(
            f'#!{self.bash}\nprintf \'%s\\n\' "$RUSTFLAGS" > "$CALL_LOG"\n'
        )
        (self.part / "Cargo.toml").touch()
        self.environment["RUSTFLAGS"] = "-C debuginfo=1"
        result = self.run_wrapper("rust")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.log.read_text().strip(),
            "-C debuginfo=1 -C debug-assertions=yes -C overflow-checks=yes",
        )

    def test_parallel_rust_builds_get_separate_directories(self):
        self.tool("rustc")
        (self.tools / "rustc").write_text(
            f"#!{self.bash}\noutput=${{!#}}\n"
            'printf "%s\\n" "output:$output" >> "$CALL_LOG"\n'
            f"printf '%s\\n' {shlex.quote('#!' + self.bash)} 'exit 0' > \"$output\"\n"
            'chmod +x "$output"\n'
        )
        self.environment["TMPDIR"] = str(self.directory)
        processes = [
            subprocess.Popen(
                [self.bash, str(self.wrapper), "rust"],
                cwd=self.directory,
                env=self.environment,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for _ in range(2)
        ]
        for process in processes:
            _, stderr = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 0, stderr)
        directories = [
            Path(line.removeprefix("output:")).parent
            for line in self.log.read_text().splitlines()
        ]
        self.assertEqual(len(set(directories)), 2)
        self.assertTrue(
            all(
                path.parent == self.directory and not path.exists()
                for path in directories
            )
        )

    def test_unknown_language_fails(self):
        result = self.run_wrapper("unknown")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown language: unknown", result.stderr)

    @unittest.skipUnless(shutil.which("dotnet"), "requires the .NET SDK")
    def test_fsharp_assertions_fail_the_process(self):
        (self.part / "solution.fsx").write_text(
            'assert false\nprintfn "ASSERTION_WAS_SKIPPED"\n'
        )
        result = self.run_wrapper("fsharp")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("ASSERTION_WAS_SKIPPED", result.stdout)

    @unittest.skipUnless(shutil.which("dotnet"), "requires the .NET SDK")
    def test_csharp_assertions_fail_the_process(self):
        (self.part / "solution.cs").write_text(
            "using System.Diagnostics;\nDebug.Assert(false);\n"
            'System.Console.WriteLine("ASSERTION_WAS_SKIPPED");\n'
        )
        result = self.run_wrapper("csharp")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("ASSERTION_WAS_SKIPPED", result.stdout)

    def test_timeout_stops_the_whole_compiler_process_group(self):
        with (
            patch("test_solutions.subprocess.Popen") as popen,
            patch("test_solutions.os.killpg") as kill,
        ):
            process = popen.return_value.__enter__.return_value
            process.pid = 123
            process.communicate.side_effect = [
                subprocess.TimeoutExpired(["compiler"], 300),
                ("out", "err"),
            ]
            result = run_command(["compiler"], self.part, self.environment)
            self.assertTrue(popen.call_args.kwargs["start_new_session"])
            kill.assert_called_once_with(123, signal.SIGKILL)
            self.assertEqual(result.returncode, 124)
            self.assertEqual(result.stdout, "out")
            self.assertIn("Timed out after 300 seconds", result.stderr)

    def test_command_preserves_stdin_bytes_and_display_whitespace(self):
        source = "## \n .#\n"
        result = run_command(
            [self.bash, "-c", "cat"], self.directory, self.environment, source
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, source)

    def test_cleverlang_builder_checks_native_self_tests(self):
        source = self.directory / "2025/common.clvr"
        source.parent.mkdir(parents=True)
        source.touch()
        success = subprocess.CompletedProcess([], 0, "", "")
        with patch("test_solutions.run_command", return_value=success) as run:
            build_cleverlang(self.directory, 2025, self.environment)
        binary = source.parent / "build/cleverlang-solution"
        self.assertEqual(run.call_count, 2)
        self.assertEqual(
            run.call_args_list[0].args[0],
            ["clever", "c", str(source), "--exe", "--release", "-o", str(binary)],
        )
        self.assertEqual(run.call_args_list[1].args[0], [str(binary), "--self-test"])

    def test_blood_builder_compiles_only_the_selected_source(self):
        source = self.directory / "2025/01/02/solution.blood"
        source.parent.mkdir(parents=True)
        source.touch()
        binary = self.directory / "build/blood-01-02"
        success = subprocess.CompletedProcess([], 0, "", "")
        with patch("test_solutions.run_command", return_value=success) as run:
            self.assertEqual(build_blood(source, binary, self.environment), binary)
        command = run.call_args.args[0]
        self.assertEqual(Path(command[1]).name, "stage_blood_package.sh")
        self.assertEqual(command[2:], [
            str(source), "build", "--release", "aoc2025.day01.part02.main",
            "-o", str(binary),
        ])
        self.assertEqual(run.call_args.args[1], source.parent)
        run.assert_called_once()

    def test_blood_builder_rejects_missing_source_and_failed_builds(self):
        source = self.directory / "2025/01/01/solution.blood"
        binary = self.directory / "build/blood-01-01"
        with self.assertRaisesRegex(SystemExit, "missing native source"):
            build_blood(source, binary, self.environment)
        source.parent.mkdir(parents=True)
        source.touch()
        failure = subprocess.CompletedProcess([], 7, "", "bad native build")
        with patch("test_solutions.run_command", return_value=failure):
            with self.assertRaisesRegex(SystemExit, "blood compile"):
                build_blood(source, binary, self.environment)

    def test_checker_builds_each_blood_part_once_without_year_sources(self):
        source = self.directory / "checker"
        examples = [
            {"year": 2025, "day": 1, "input": "L50\n", "answers": [0, 0]},
            {"year": 2025, "day": 1, "input": "R100\n", "answers": [0, 0]},
        ]
        for part in ("01", "02"):
            (source / "2025/01" / part).mkdir(parents=True)
        (source / "examples.json").write_text(json.dumps(examples))
        binary = self.directory / "native"
        success = subprocess.CompletedProcess([], 0, "Blood: 0\n", "")
        with (
            patch("test_solutions.ROOT", source),
            patch("sys.argv", [
                "test_solutions.py", "--year", "2025", "--language", "blood",
                "--day", "1",
            ]),
            patch("test_solutions.build_blood", return_value=binary) as build,
            patch("test_solutions.run_command", return_value=success) as run,
            patch("builtins.print"),
        ):
            check_solutions()
        self.assertEqual(build.call_count, 2)
        self.assertEqual(
            {call.args[1].name for call in build.call_args_list},
            {"blood-01-01", "blood-01-02"},
        )
        self.assertTrue(all(call.args[0].name == "solution.blood" for call in build.call_args_list))
        self.assertEqual(run.call_count, 4)
        self.assertTrue(all(call.args[0] == [str(binary)] for call in run.call_args_list))

    def test_cleverlang_builder_rejects_missing_source_and_failures(self):
        with self.assertRaisesRegex(SystemExit, "missing native source"):
            build_cleverlang(self.directory, 2025, self.environment)
        source = self.directory / "2025/common.clvr"
        source.parent.mkdir(parents=True)
        source.touch()
        success = subprocess.CompletedProcess([], 0, "", "")
        failure = subprocess.CompletedProcess([], 7, "", "bad native build")
        for results, phase in [([failure], "compile"), ([success, failure], "self-tests")]:
            with self.subTest(phase=phase), patch(
                "test_solutions.run_command", side_effect=results
            ):
                with self.assertRaisesRegex(SystemExit, f"cleverlang {phase} "):
                    build_cleverlang(self.directory, 2025, self.environment)

    def test_checker_builds_each_cleverlang_part_once(self):
        source = self.directory / "checker"
        examples = [
            {"year": 2025, "day": 1, "input": "R50\n", "answers": [0, 0]},
            {"year": 2025, "day": 2, "input": "L50\n", "answers": [0, 0]},
            {"year": 2025, "day": 1, "input": "R100\n", "answers": [0, 0]},
        ]
        for day in ("01", "02"):
            for part in ("01", "02"):
                (source / "2025" / day / part).mkdir(parents=True)
        (source / "examples.json").write_text(json.dumps(examples))
        binary = self.directory / "native"
        success = subprocess.CompletedProcess([], 0, "CleverLang: 0\n", "")
        with (
            patch("test_solutions.ROOT", source),
            patch(
                "sys.argv",
                [
                    "test_solutions.py", "--year", "2025", "--language", "cleverlang",
                    "--day", "1", "2",
                ],
            ),
            patch("test_solutions.build_cleverlang", return_value=binary) as build,
            patch("test_solutions.compile_cleverlang", return_value=binary) as compile,
            patch("test_solutions.run_command", return_value=success) as run,
            patch("builtins.print"),
        ):
            check_solutions()
        build.assert_called_once()
        self.assertEqual(compile.call_count, 4)
        self.assertEqual(
            {call.args[1].name for call in compile.call_args_list},
            {"cleverlang-01-01", "cleverlang-01-02", "cleverlang-02-01", "cleverlang-02-02"},
        )
        self.assertTrue(all(
            call.args[1].parent.parent.name == "2025"
            for call in compile.call_args_list
        ))
        self.assertEqual(run.call_count, 6)
        self.assertTrue(all(call.args[0] == [str(binary)] for call in run.call_args_list))
        self.assertEqual(
            [call.args[3] for call in run.call_args_list],
            ["R50\n", "R50\n", "L50\n", "L50\n", "R100\n", "R100\n"],
        )

    def test_examples_are_discovered_per_year(self):
        old = {"year": 2015, "day": 1, "input": "()", "answers": [0, 0]}
        new = {"year": 2025, "day": 1, "input": "R50", "answers": [1, 1]}
        (self.directory / "examples.json").write_text(json.dumps([old]))
        year = self.directory / "2025"
        year.mkdir()
        (year / "examples.json").write_text(json.dumps([new]))
        self.assertEqual(load_examples(self.directory), [old, new])
        self.assertEqual(load_examples(self.directory, 2025), [new])
        other = self.directory / "2024"
        other.mkdir()
        (other / "examples.json").write_text("unfinished")
        self.assertEqual(load_examples(self.directory, 2025), [new])

    def test_multiline_answers_preserve_pixels_and_spaces(self):
        self.assertTrue(
            answer_matches("Building\nGleam: ## \n .#\nDone\n", "Gleam:", "## \n .#")
        )
        self.assertFalse(answer_matches("Gleam: ##\n .#\n", "Gleam:", "## \n .#"))
        self.assertFalse(answer_matches("Gleam: ##\nwrong\n", "Gleam:", "##\n .#"))

    def test_single_answer_is_required(self):
        self.assertTrue(answer_matches("Header\nGo: 42\n", "Go:", 42))
        self.assertFalse(answer_matches("Go: 41\n", "Go:", 42))
        self.assertFalse(answer_matches("Go: 42\nGo: 42\n", "Go:", 42))
        self.assertFalse(answer_matches("no result\n", "Go:", 42))

    def test_missing_years_and_parts_cannot_pass_silently(self):
        self.assertEqual(len(missing_examples([])), 513)
        self.assertEqual(len(missing_examples([], 2015)), 49)
        self.assertEqual(len(missing_examples([], 2025)), 23)
        first = {"year": 2025, "day": 1, "answers": [0]}
        self.assertEqual(missing_examples([first], 2025, [1]), {(2025, 1, 2)})
        first["answers"].append(0)
        self.assertEqual(missing_examples([first], 2025, [1]), set())
        last = {"year": 2025, "day": 12, "answers": [0]}
        self.assertEqual(missing_examples([last], 2025, [12]), set())

    def test_sandbox_excludes_inputs_and_build_caches(self):
        source = self.directory / "source"
        project = source / "2025" / "01" / "01"
        packages = project / "build" / "packages"
        packages.mkdir(parents=True)
        (project / "gleam.toml").write_text('name="solution"\n')
        (project / "solution.py").write_text("print(42)\n")
        (source / "2025/shared.zig").write_text("pub const value = 42;\n")
        (project / "helper.zig").symlink_to("../../shared.zig")
        (packages / ".config_fingerprint").write_text("generated package metadata")
        compiled = project / "build" / "dev"
        compiled.mkdir()
        (compiled / "old.beam").write_text("do not reuse")
        blood_database = project / ".blood"
        blood_database.mkdir()
        (blood_database / "local.db").write_text("do not copy")
        private_input = project.parent / "input.txt"
        private_input.write_text("personal input")
        other = source / "2024"
        other.mkdir()
        (other / "unfinished.py").write_text("unfinished")
        sandbox = self.directory / "sandbox"
        copy_solutions(source, sandbox, {"2025"})
        copied = sandbox / "2025" / "01" / "01"
        self.assertTrue((copied / "solution.py").is_file())
        self.assertTrue((copied / "helper.zig").is_symlink())
        self.assertEqual((copied / "helper.zig").read_text(), "pub const value = 42;\n")
        self.assertFalse((copied / "build").exists())
        self.assertFalse((copied / "build/dev").exists())
        self.assertFalse((copied / ".blood").exists())
        self.assertFalse((copied.parent / "input.txt").exists())
        self.assertFalse((sandbox / "2024").exists())
        self.assertEqual(private_input.read_text(), "personal input")


@unittest.skipUnless(shutil.which("blood"), "requires Blood")
class BloodStandaloneTest(unittest.TestCase):
    def test_real_parts_compile_and_run_without_other_solver_sources(self):
        root = Path(__file__).resolve().parent
        cases = [
            (2019, 1, 1, "12\n14\n", 4),
            (2025, 2, 2, "1-999999999999999999\n", "495990051040401571498681800"),
        ]
        with tempfile.TemporaryDirectory(prefix="aoc-blood-local-") as temporary:
            directory = Path(temporary)
            part_directory = directory / "part"
            part_directory.mkdir()
            input_path = directory / "input.txt"
            for year, day, part, source, answer in cases:
                with self.subTest(year=year, day=day, part=part):
                    solution = root / str(year) / f"{day:02d}/{part:02d}/solution.blood"
                    binary = directory / "solution"
                    build_blood(solution, binary, os.environ.copy())
                    input_path.write_text(source)
                    result = run_command([str(binary)], part_directory, os.environ.copy())
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertTrue(answer_matches(result.stdout, "Blood:", answer))
                    input_path.unlink()
                    result = run_command([str(binary)], part_directory, os.environ.copy())
                    self.assertNotEqual(result.returncode, 0)


@unittest.skipUnless(shutil.which("clever"), "requires CleverLang 0.4.2")
class CleverLangTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="aoc-cleverlang-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.binary = Path(cls.temporary.name) / "solution"
        source = Path(__file__).resolve().parent / "2015/common.clvr"
        subprocess.run(
            ["clever", "c", str(source), "--exe", "--release", "-o", str(cls.binary)],
            check=True,
            capture_output=True,
            text=True,
            timeout=300,
        )

    def run_solver(self, day, part, source):
        return subprocess.run(
            [str(self.binary), str(day), str(part)],
            input=source,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_native_self_checks(self):
        result = subprocess.run(
            [str(self.binary), "--self-test"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "PASS CleverLang self-tests\n")

    def test_usage_and_unsupported_days_and_parts(self):
        result = subprocess.run(
            [str(self.binary)], capture_output=True, text=True, timeout=30
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr)
        for day, part in [(0, 1), (26, 1), (1, 0), (1, 3), (25, 2)]:
            with self.subTest(day=day, part=part):
                self.assertNotEqual(self.run_solver(day, part, "").returncode, 0)

    def test_malformed_inputs_fail(self):
        cases = {
            2: ["1x2", "1x0x2", "1x2x-3", "1x2x3x4"],
            3: ["^x"],
            6: [
                "turn on 1000,0 through 1000,0", "toggle 2,2 through 1,1",
                "on 0,0 through 0,0",
            ],
            7: [
                "b -> a\na -> b", "missing -> a", "1 -> a\n2 -> a", "65536 -> a",
                "1 XOR 2 -> a", "1 -> a\nx -> x",
            ],
            8: ["abc", '"\\q"', '"\\xgg"', '"a"b"', '"\t"'],
            9: ["", "A to B = 1\nC to D = 2", "A to B = -1", "A B 1"],
            10: ["", "12x", "١"],
            11: ["short", "zzzzzzzz", "ABCDEFGH"],
            12: ["[1.5]", "NaN", "[true", '{"x":"red","n":1.5}'],
            13: ["", "A would gain 1 happiness units by sitting next to B."],
            14: ["A can fly 1 km/s for 0 seconds, but then must rest for 1 seconds."],
            15: [""],
            16: [
                "", "Sue 1: unknown: 0", "Sue 1: cats: 0",
                "Sue 1: cars: 2\nSue 2: cars: 2", "Sue 1: cars: 2, cars: 2",
            ],
            17: ["-1"],
            18: ["", "..\n.", ".x", " ."],
            20: ["", "0", "-1", "+1", "1 2", "1.5"],
            21: ["Damage: 8\nArmor: 1"],
            22: ["Hit Points: 0\nDamage: 8"],
            23: ["inc c"],
            24: ["", "0\n1\n2", "1\n2\n4", "1\n2\n3\n6"],
            25: [
                "", "0 1", "-1 2", "1 2 3", "row 1", "row -1, column 2",
                "row 1, column 0", "row 1, row 2, column 3", "row 1x, column 2",
            ],
        }
        for day, sources in cases.items():
            for source in sources:
                with self.subTest(day=day, source=source):
                    result = self.run_solver(day, 2 if day == 12 else 1, source)
                    self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotEqual(self.run_solver(19, 2, "e => A\n\nB").returncode, 0)


if __name__ == "__main__":
    unittest.main()
