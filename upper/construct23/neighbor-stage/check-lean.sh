#!/bin/sh
# Build the criterion and eight sparse physical certificates serially.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/../../.." && pwd)
src="$root/upper/construct23/neighbor-stage"
build=$(mktemp -d /private/tmp/fto-neighbor-lean.XXXXXX)
export LEAN_PATH="$build${LEAN_PATH:+:$LEAN_PATH}"
cd "$root/lean"
lake env lean -j1 -R ../upper/construct23 -o "$build/FixedBodyCriterion.olean" ../upper/construct23/FixedBodyCriterion.lean
lake env lean -j1 -R "$src" -o "$build/NeighborRank.olean" "$src/NeighborRank.lean"
for j in 1 2 3 4 5 6 7 8; do
  lake env lean -j1 -R "$src" -o "$build/Neighbor$j.olean" "$src/Neighbor$j.lean"
done
printf 'Lean outputs: %s\n' "$build"
