import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest


ROOT = Path(__file__).resolve().parent
HELPER = ROOT / "run_gleam.sh"


class GleamLayoutTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="aoc gleam layout-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.part = self.directory / "aoc project" / "2025" / "01" / "01"
        self.part.mkdir(parents=True)
        self.scratch = self.directory / "temporary projects"
        self.scratch.mkdir()
        self.tools = self.directory / "tools"
        self.tools.mkdir()
        self.log = self.directory / "staged.json"
        self.environment = {
            **os.environ,
            "TMPDIR": str(self.scratch),
            "PATH": str(self.tools) + os.pathsep + os.environ["PATH"],
            "STAGE_LOG": str(self.log),
        }
        (self.part / "solution.gleam").write_text("pub fn main() { Nil }\n")
        (self.part / "gleam.toml").write_text('name = "solution"\nversion = "1.0.0"\n')
        (self.part / "manifest.toml").write_text("packages = []\n[requirements]\n")
        self.input = self.part.parent / "input.txt"
        self.input.write_text("original input\n")

    def fake_gleam(self, status=0, terminate=False):
        tool = self.tools / "gleam"
        tool.write_text(
            f"#!{sys.executable}\n"
            "import json, os, pathlib, signal, sys, tomllib\n"
            "p = pathlib.Path.cwd()\n"
            "config = tomllib.loads((p / 'gleam.toml').read_text())\n"
            "dependencies = {}\n"
            "for dep in config.get('dependencies', {}).values():\n"
            "    if isinstance(dep, dict) and 'path' in dep:\n"
            "        path = dep['path']\n"
            "        dependencies[path] = str((p / path / 'gleam.toml').resolve())\n"
            "data = {'cwd': str(p), 'args': sys.argv[1:],\n"
            "        'sources': {s.name: s.read_text() for s in (p / 'src').iterdir()},\n"
            "        'input': (p.parent / 'input.txt').read_text(),\n"
            "        'input_link': (p.parent / 'input.txt').is_symlink(),\n"
            "        'build': str((p / 'build').resolve()), 'dependencies': dependencies}\n"
            "pathlib.Path(os.environ['STAGE_LOG']).write_text(json.dumps(data))\n"
            "(p / 'gleam.toml').write_text('changed by compiler')\n"
            "(p / 'manifest.toml').write_text('changed by compiler')\n"
            + ("os.kill(os.getppid(), signal.SIGTERM)\n" if terminate else "")
            + f"sys.exit({status})\n"
        )
        tool.chmod(0o755)

    def run_helper(self, part=None):
        return subprocess.run(
            ["bash", str(HELPER)],
            cwd=part or self.part,
            env=self.environment,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def assert_clean(self):
        self.assertEqual(list(self.scratch.iterdir()), [])
        self.assertEqual(self.input.read_text(), "original input\n")
        self.assertEqual(
            (self.part / "gleam.toml").read_text(),
            'name = "solution"\nversion = "1.0.0"\n',
        )
        self.assertEqual(
            (self.part / "manifest.toml").read_text(), "packages = []\n[requirements]\n"
        )

    def test_stages_flat_sources_and_ffi_without_touching_src_or_cache(self):
        self.fake_gleam()
        (self.part / "src").mkdir()
        (self.part / "src" / "user.gleam").write_text("leave this alone\n")
        (self.part / "native.erl").write_text("-module(native).\n")
        (self.part / "solver.gleam").write_text("pub fn value() { 1 }\n")
        (self.part / "input.txt").write_text("part-local input\n")
        (self.part / "build").mkdir()
        (self.part / "build" / "existing-cache").write_text("leave this alone\n")
        result = self.run_helper()
        self.assertEqual(result.returncode, 0, result.stderr)
        staged = json.loads(self.log.read_text())
        self.assertEqual(staged["args"], ["run", "-m", "solution"])
        self.assertEqual(
            set(staged["sources"]), {"solution.gleam", "solver.gleam", "native.erl"}
        )
        self.assertEqual(staged["sources"]["native.erl"], "-module(native).\n")
        self.assertEqual(staged["input"], "original input\n")
        self.assertTrue(staged["input_link"])
        self.assertEqual(staged["build"], str(Path(staged["cwd"]) / "build"))
        self.assertEqual(
            (self.part / "build" / "existing-cache").read_text(), "leave this alone\n"
        )
        self.assertFalse(Path(staged["cwd"]).exists())
        self.assertEqual((self.part / "src" / "user.gleam").read_text(), "leave this alone\n")
        self.assertEqual((self.part / "input.txt").read_text(), "part-local input\n")
        self.assert_clean()

    def test_failure_and_termination_preserve_inputs_and_clean_only_own_directory(self):
        sentinel = self.scratch / "user directory"
        sentinel.mkdir()
        (sentinel / "input.txt").write_text("keep\n")
        for terminate, expected in ((False, 7), (True, 143)):
            with self.subTest(terminate=terminate):
                self.fake_gleam(status=7, terminate=terminate)
                result = self.run_helper()
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual(list(self.scratch.iterdir()), [sentinel])
                self.assertEqual((sentinel / "input.txt").read_text(), "keep\n")
                self.assertFalse((self.part / "src").exists())
                self.assertEqual(self.input.read_text(), "original input\n")

    def test_missing_flat_source_fails_without_creating_src(self):
        (self.part / "solution.gleam").unlink()
        result = self.run_helper()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Missing flat Gleam solution", result.stderr)
        self.assertFalse((self.part / "src").exists())
        self.assert_clean()

    def test_missing_input_is_not_replaced(self):
        self.fake_gleam()
        self.input.unlink()
        result = self.run_helper()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.input.exists())
        self.assertFalse((self.part / "src").exists())
        self.assertEqual(list(self.scratch.iterdir()), [])

    def test_all_layouts_and_dependency_shapes(self):
        self.fake_gleam()
        shapes = set()
        pattern = "[0-9][0-9][0-9][0-9]/[0-9][0-9]/[0-9][0-9]/gleam.toml"
        for manifest in sorted(ROOT.glob(pattern)):
            part = manifest.parent
            if part.relative_to(ROOT).parts[:2] == ("2020", "25"):
                continue
            with self.subTest(part=str(part.relative_to(ROOT))):
                self.assertTrue((part / "solution.gleam").is_file())
                self.assertFalse(list((part / "src").glob("*.gleam")))
                self.assertFalse(list((part / "src").glob("*.erl")))
                solver = part / "solver.gleam"
                if solver.exists() or solver.is_symlink():
                    self.assertTrue(solver.is_symlink())
                    self.assertEqual(solver.resolve(), part.parent / "solver.gleam")
                config = tomllib.loads(manifest.read_text())
                dependencies = config.get("dependencies", {})
                shape = json.dumps(dependencies, sort_keys=True)
                if shape in shapes:
                    continue
                shapes.add(shape)
                # Exercise real dependency paths without reading repository inputs.
                original = self.part / "gleam.toml"
                original.write_text(manifest.read_text())
                for value in dependencies.values():
                    if not isinstance(value, dict) or "path" not in value:
                        continue
                    target = (self.part / value["path"]).resolve()
                    target.mkdir(parents=True, exist_ok=True)
                    (target / "gleam.toml").write_text(
                        'name = "dependency"\nversion = "1.0.0"\n'
                    )
                result = self.run_helper()
                self.assertEqual(result.returncode, 0, result.stderr)
                staged = json.loads(self.log.read_text())
                for path, target in staged["dependencies"].items():
                    self.assertEqual(
                        Path(target), (self.part / path / "gleam.toml").resolve()
                    )
                self.assertEqual(list(self.scratch.iterdir()), [])
        self.assertTrue(shapes)

    @unittest.skipUnless(
        shutil.which("gleam") and shutil.which("erl"), "requires Gleam and Erlang"
    )
    def test_representative_parts_against_examples_without_personal_inputs(self):
        selected = [
            (2015, 1), (2016, 12), (2017, 14), (2018, 7), (2018, 9), (2018, 17),
            (2019, 2), (2019, 11), (2020, 1), (2021, 1), (2022, 1),
            (2023, 1), (2024, 1), (2024, 9), (2025, 1), (2025, 9),
        ]
        for year, day in selected:
            with self.subTest(year=year, day=day):
                examples = []
                for path in (ROOT / "examples.json", ROOT / str(year) / "examples.json"):
                    if path.is_file():
                        examples.extend(json.loads(path.read_text()))
                example = next(
                    e for e in examples
                    if (e["year"], e["day"]) == (year, day) and not e.get("slow")
                )
                original = ROOT / str(year) / f"{day:02d}" / "01"
                fixture = (
                    self.directory / f"example {year}-{day:02d}"
                    / str(year) / f"{day:02d}" / "01"
                )
                fixture.mkdir(parents=True)
                for entry in original.iterdir():
                    if entry.name in {"gleam.toml", "manifest.toml"}:
                        shutil.copyfile(entry, fixture / entry.name)
                    elif entry.suffix in {".gleam", ".erl"}:
                        (fixture / entry.name).symlink_to(entry.resolve())
                source, staged = original, fixture
                for _ in range(3):
                    child = source.name
                    source, staged = source.parent, staged.parent
                    for entry in source.iterdir():
                        destination = staged / entry.name
                        if (
                            entry.name not in {child, "input.txt"}
                            and not destination.exists()
                        ):
                            destination.symlink_to(entry)
                (fixture.parent / "input.txt").write_text(example["input"])
                result = self.run_helper(fixture)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(result.stdout.strip(), f"Gleam: {example['answers'][0]}")
                self.assertFalse((fixture / "src").exists())
                self.assertEqual(list(self.scratch.iterdir()), [])

    @unittest.skipUnless(
        shutil.which("gleam") and shutil.which("erl"), "requires Gleam and Erlang"
    )
    def test_native_ffi_and_transitive_relative_dependencies(self):
        root = self.part.parents[2]
        packages = {
            self.part: (
                "solution",
                'import day\n@external(erlang, "native_ffi", "print_input")\n'
                'fn print_input(prefix: String) -> Nil\n'
                'pub fn main() { print_input(day.prefix()) }\n',
                {"day": ".."},
            ),
            self.part.parent: (
                "day", "import yearlib\npub fn prefix() { yearlib.prefix() }\n",
                {"yearlib": "../yearlib"},
            ),
            root / "2025" / "yearlib": (
                "yearlib", "import shared\npub fn prefix() { shared.prefix() }\n",
                {"shared": "../../shared"},
            ),
            root / "shared": ("shared", 'pub fn prefix() { "native:" }\n', {}),
        }
        for package, (name, source, dependencies) in packages.items():
            package.mkdir(parents=True, exist_ok=True)
            config = f'name = "{name}"\nversion = "1.0.0"\n[dependencies]\n'
            config += "".join(
                f'{dep} = {{ path = "{path}" }}\n'
                for dep, path in dependencies.items()
            )
            (package / "gleam.toml").write_text(config)
            directory = package if package == self.part else package / "src"
            directory.mkdir(exist_ok=True)
            (directory / f"{name}.gleam").write_text(source)
        (self.part / "manifest.toml").unlink()
        (self.part / "native_ffi.erl").write_text(
            '-module(native_ffi).\n-export([print_input/1]).\n'
            'print_input(Prefix) -> {ok, Input} = file:read_file("../input.txt"),\n'
            'io:format("~ts~ts", [Prefix, Input]), nil.\n'
        )
        (self.part / "build").mkdir()
        for _ in range(2):
            result = self.run_helper()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(result.stdout.strip(), "native:original input")
            self.assertFalse((self.part / "src").exists())
            self.assertEqual(self.input.read_text(), "original input\n")
            self.assertEqual(list(self.scratch.iterdir()), [])
            self.assertFalse((self.part / "manifest.toml").exists())


if __name__ == "__main__":
    unittest.main()
