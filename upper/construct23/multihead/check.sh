#!/bin/sh
set -eu
ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
OUT=${FTO_LEAN_OUT:-/private/tmp/fto-multihead-lean}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
export LEAN_PATH="$OUT${LEAN_PATH:+:$LEAN_PATH}"
cd "$ROOT/lean"
# Fto.HA, Fto.Orbit and Fto.Symmetry must already be built by lake.
for name in ArrivalUnion CheckerSideSwap ElevenBlocks MultiheadBlocks Multihead0 Multihead1 Multihead2 Multihead3; do
  lake env lean -j1 -R "$ROOT/upper/construct23" -o "$OUT/$name.olean" "$ROOT/upper/construct23/$name.lean"
done
tail -n +2 "$ROOT/upper/construct23/multihead/extra-manifest.tsv" |
while IFS="$(printf '\t')" read -r cut key file frame length; do
  name=${file%.lean}
  lake env lean -j1 -R "$ROOT/upper/construct23" -o "$OUT/$name.olean" "$ROOT/upper/construct23/$file"
done
for name in RadiusNineCertificate RadiusNineHeads; do
  lake env lean -j1 -R "$ROOT/upper/construct23" -o "$OUT/$name.olean" "$ROOT/upper/construct23/$name.lean"
done
i=0
while [ "$i" -lt 12 ]; do
  name=RadiusNinePart$i
  lake env lean -j1 -R "$ROOT/upper/construct23" -o "$OUT/$name.olean" "$ROOT/upper/construct23/$name.lean"
  i=$((i+1))
done
lake env lean -j1 -R "$ROOT/upper/construct23" -o "$OUT/RadiusNineResult.olean" "$ROOT/upper/construct23/RadiusNineResult.lean"
