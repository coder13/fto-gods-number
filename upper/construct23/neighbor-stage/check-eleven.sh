#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/../../.." && pwd)
build=$(mktemp -d /private/tmp/fto-eleven-lean.XXXXXX)
export LEAN_PATH="$build${LEAN_PATH:+:$LEAN_PATH}"
cd "$root/lean"
for m in ArrivalUnion CheckerSideSwap ElevenBlocks; do
  lake env lean -j1 -R ../upper/construct23 -o "$build/$m.olean" "../upper/construct23/$m.lean"
done
printf 'Lean outputs: %s\n' "$build"
lake env lean -j1 -R ../upper/construct23/neighbor-stage -o "$build/BankAction.olean" ../upper/construct23/neighbor-stage/BankAction.lean
