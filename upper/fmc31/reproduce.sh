#!/usr/bin/env bash
# Run from a repository checkout. The quick replay uses no solver database.
set -euo pipefail
cd "$(dirname "$0")/../.."
here="$PWD/upper/fmc31"
export PYTHONDONTWRITEBYTECODE=1 RAYON_NUM_THREADS=1 LEAN_NUM_THREADS=1
mkdir -p data
work=$(mktemp -d "$PWD/data/fmc31.XXXXXXXX")
printf 'Replay directory %s\n' "$work"

if [[ $# -eq 0 ]]; then
    python3 "$here/verify.py"
    python3 "$here/certificate.py" >"$work/Certificate.lean"
    python3 "$here/verify.py" lean "$work"
elif [[ $# -eq 3 && $1 == full ]]; then
    words="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
    ranks="$(cd "$(dirname "$3")" && pwd)/$(basename "$3")"
    python3 "$here/verify.py" databases "$words" "$ranks"
    gzip -dc upper/results/long31/long31-cell.end.gz >"$work/open.brf"
    cargo build --locked --release --jobs 1 --manifest-path upper/Cargo.toml \
        --bin anchors --target-dir "$work/build"
    bin="$work/build/release/anchors"
    "$bin" --fmc31 "$work/open.brf" "$ranks" "$work/templates.tsv" templates 0
    "$bin" --fmc31 "$work/open.brf" "$words" "$work/search5.tsv" search 5
    python3 "$here/lifts.py" "$work" 5
    (
        cd "$(dirname "$ranks")"
        "$bin" --probe31 "$words" --file "$work/starts.tsv" 31 9 100000000 \
            >"$work/probe9.tsv" 2>"$work/probe9.log"
        awk '$1=="uncovered" {print $4}' "$work/probe9.log" >"$work/miss9.tsv"
        "$bin" --probe31 "$words" --file "$work/miss9.tsv" 31 10 100000000 \
            >"$work/probe10.tsv" 2>"$work/probe10.log"
    )
    c++ -std=c++17 -O3 -Wall -Wextra "$here/windows.cpp" -o "$work/windows"
    python3 "$here/prepare.py" "$work" "$work/search5.tsv" >"$work/search5.native"
    "$work/windows" "$work/model.bin" <"$work/search5.native" \
        >"$work/search5.wins" 2>"$work/search5.stats"
    python3 -u "$here/check.py" "$work" | tee "$work/audit.log"
    python3 "$here/certificate.py" "$work" "$work/search5.tsv" >"$work/Certificate.lean"
    python3 "$here/verify.py" full "$work"
else
    echo 'Usage: bash upper/fmc31/reproduce.sh [full PATH/words.bin PATH/ranks.bin]' >&2
    exit 2
fi

(
    cd lean
    lake build Fto.Sliced Fto.Orbit
    export LEAN_PATH="$PWD/.lake/build/lib/lean:$work"
    lean -R "$here" -o "$work/Boundary.olean" "$here/Boundary.lean"
    lean "$work/Certificate.lean"
)
