#!/bin/bash

# Source this script, then call run_all_solutions "Title" [languages...].

aoc_runner_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)

run_solution() (
    set -euo pipefail
    case "$1" in
        fsharp) dotnet fsi --define:DEBUG solution.fsx ;;
        csharp) dotnet run --file solution.cs --no-launch-profile --property:PublishAot=false ;;
        python) python3 solution.py ;;
        clojure) clojure -M solution.clj ;;
        rust)
            if [[ -f Cargo.toml ]]; then
                RUSTFLAGS="${RUSTFLAGS:-} -C debug-assertions=yes -C overflow-checks=yes" cargo run --release --quiet
            else
                # rustc also writes intermediate objects beside the output.
                build_dir=$(mktemp -d)
                trap 'rm -rf -- "$build_dir"' EXIT
                binary="$build_dir/solution"
                rustc -C opt-level=3 -C debug-assertions=yes -C overflow-checks=yes solution.rs -o "$binary"
                "$binary"
            fi
            ;;
        zig)
            if [[ -f ../../common.zig ]]; then
                zig run -O ReleaseSafe --dep year -Mroot=solution.zig -O ReleaseSafe -Myear=../../common.zig
            else
                zig run solution.zig -O ReleaseSafe
            fi
            ;;
        go) GOTOOLCHAIN=local go run solution.go ;;
        gleam) bash "$aoc_runner_dir/run_gleam.sh" ;;
        blood)
            if [[ ! -f solution.blood ]]; then
                echo "Missing Blood solution: solution.blood" >&2
                exit 2
            fi
            day=$(basename -- "$(dirname -- "$PWD")")
            part=${PWD##*/}
            year_dir=$(dirname -- "$(dirname -- "$PWD")")
            year=${year_dir##*/}
            entry="aoc${year}.day${day}.part${part}.main"
            links=$(find "$year_dir" -type d \( -name .blood -o -name build \) -prune -o -type l -print -quit)
            if [[ -n "$links" ]]; then
                build_dir=$(mktemp -d)
                trap 'rm -rf -- "$build_dir"' EXIT
                bash "$aoc_runner_dir/stage_blood_package.sh" "$year_dir" \
                    build --release "$entry" -o "$build_dir/solution" >&2
                "$build_dir/solution"
            else
                blood run --release "$entry"
            fi
            ;;
        cleverlang)
            if [[ ! -f solution.clvr ]]; then
                echo "Missing CleverLang solution: solution.clvr" >&2
                exit 2
            fi
            build_dir=$(mktemp -d)
            trap 'rm -rf -- "$build_dir"' EXIT
            clever c solution.clvr --exe --release -o "$build_dir/solution"
            "$build_dir/solution" < ../input.txt
            ;;
        *) echo "Unknown language: $1" >&2; exit 2 ;;
    esac
)

run_all_solutions() (
    set -euo pipefail
    title="$1"
    shift
    cd -- "$(dirname -- "${BASH_SOURCE[1]}")"
    echo "=== $title ==="
    if [[ $# -eq 0 ]]; then
        set -- fsharp csharp python clojure rust zig go gleam blood cleverlang
    fi
    for language in "$@"; do
        run_solution "$language"
    done
)
