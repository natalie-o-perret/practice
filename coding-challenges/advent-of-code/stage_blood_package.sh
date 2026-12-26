#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
    echo "Usage: stage_blood_package.sh YEAR_DIR BLOOD_ARGS..." >&2
    exit 2
fi
year_dir=$(cd -- "$1" && pwd -P)
shift
temporary=$(mktemp -d "${TMPDIR:-/tmp}/aoc-blood.XXXXXX")
trap 'rm -rf -- "$temporary"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Blood 0.0.19 rejects unrelated source symlinks before checking file extensions.
cp -P -- "$year_dir/package.blood" "$year_dir"/blood_*.blood "$temporary/"
if [[ -e "$year_dir/package.lock" || -L "$year_dir/package.lock" ]]; then
    cp -P -- "$year_dir/package.lock" "$temporary/"
fi
for source in "$year_dir"/[0-9][0-9]/[0-9][0-9]/solution.blood; do
    relative=${source#"$year_dir"/}
    mkdir -p -- "$temporary/$(dirname -- "$relative")"
    cp -P -- "$source" "$temporary/$relative"
done

cd -- "$temporary"
blood "$@"
