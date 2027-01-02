#!/usr/bin/env bash
# Build a private copy of the existing geometric solver with a 23-turn cap.
set -euo pipefail
src=${1:-upper}
dest=${2:-data/lower-screen}
mkdir -p "$dest/results"
cp "$src/results/targets.txt" "$dest/results/"
cp "$src"/*.rs "$src"/Cargo.{lock,toml} "$dest/"
python3 - "$dest/probe31.rs" <<'PY'
from pathlib import Path
import sys
f=Path(sys.argv[1])
s=f.read_text()
old='(24..=32).contains(&bound)'
assert s.count(old)==1
f.write_text(s.replace(old,'(23..=32).contains(&bound)'))
PY
cargo build --locked --release --manifest-path "$dest/Cargo.toml" --bin anchors
