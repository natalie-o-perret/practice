#!/usr/bin/env bash
set -euo pipefail
shopt -s nullglob dotglob

part=$(pwd -P)
if [[ ! -f "$part/solution.gleam" || ! -f "$part/gleam.toml" ]]; then
    echo "Missing flat Gleam solution or gleam.toml in $part" >&2
    exit 2
fi

temporary=$(mktemp -d "${TMPDIR:-/tmp}/aoc-gleam.XXXXXX")
trap 'rm -rf -- "$temporary"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
project="$temporary/aoc/$(basename "$(dirname "$(dirname "$part")")")/$(basename "$(dirname "$part")")/$(basename "$part")"
mkdir -p "$project/src"

# shortcut: mirror three parent levels, extend if direct path dependencies leave the AoC tree.
original=$part
staged=$project
for _ in 1 2 3; do
    child=$(basename "$original")
    original=$(dirname "$original")
    staged=$(dirname "$staged")
    for entry in "$original"/*; do
        [[ $(basename "$entry") == "$child" ]] && continue
        ln -s -- "$entry" "$staged/$(basename "$entry")"
    done
done

for source in "$part"/*.gleam "$part"/*.erl "$part"/*.hrl "$part"/*.mjs "$part"/*.js; do
    ln -s -- "$source" "$project/src/$(basename "$source")"
done
cp -- "$part/gleam.toml" "$project/gleam.toml"
if [[ -f "$part/manifest.toml" ]]; then
    cp -- "$part/manifest.toml" "$project/manifest.toml"
fi
# Cached build metadata can retain absolute paths to an earlier temporary project.
cd "$project"
gleam run -m solution
