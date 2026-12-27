#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob

if [[ $# -lt 2 ]]; then
    echo "Usage: stage_blood_package.sh YEAR_DIR_OR_PART_SOLUTION BLOOD_ARGS..." >&2
    exit 2
fi
if [[ -f "$1" || ( -L "$1" && ! -d "$1" ) ]]; then
    source_dir=$(cd -- "$(dirname -- "$1")" && pwd -P)
    year_dir=$(cd -- "$source_dir/../.." && pwd -P)
    sources=("$source_dir/$(basename -- "$1")")
else
    year_dir=$(cd -- "$1" && pwd -P)
    sources=("$year_dir"/*.blood "$year_dir"/[0-9][0-9]/[0-9][0-9]/solution.blood)
fi
shift
temporary=$(mktemp -d "${TMPDIR:-/tmp}/aoc-blood.XXXXXX")
trap 'rm -rf -- "$temporary"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# File runs compile only that part. Year checks also include CLI and native tests.
cp -P -- "$year_dir/package.blood" "$temporary/"
if [[ -e "$year_dir/package.lock" || -L "$year_dir/package.lock" ]]; then
    cp -P -- "$year_dir/package.lock" "$temporary/"
fi
for source in "${sources[@]}"; do
    [[ "$source" == "$year_dir/package.blood" ]] && continue
    relative=${source#"$year_dir"/}
    mkdir -p -- "$temporary/$(dirname -- "$relative")"
    cp -P -- "$source" "$temporary/$relative"
done

cd -- "$temporary"
blood "$@"
