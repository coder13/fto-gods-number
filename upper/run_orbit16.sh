#!/usr/bin/env bash
# On Linux with CUDA, pinned Rust dependencies and the seven input files.
# Usage: upper/run_orbit16.sh INPUTS NEW_DIRECTORY [sm_90]
set -euo pipefail
if [[ $# -lt 2 || $# -gt 3 ]]; then
    echo "usage: $0 INPUTS NEW_DIRECTORY [sm_90]" >&2
    exit 2
fi
src=$(cd "$1" && pwd)
u=$(cd "$(dirname "$0")" && pwd)
arch=${3:-sm_90}
mkdir "$2"
cd "$2"
exec > >(tee run.log) 2>&1
started=$SECONDS
date -u
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
nvcc --version
(cd "$src" && sha256sum -c "$u/results/orbit16.sha256")
cargo build --locked --release --manifest-path "$u/Cargo.toml" --bin replay-orbit --target-dir "$PWD/build"
ln -s build/release/replay-orbit replay-orbit
for pass in TRACE_SCORES RECOVER_WORDS; do
    nvcc -std=c++17 -arch="$arch" -O3 -DMULTI=96 -DRETURNS=2 -DREPEAT \
        -DORBIT_LEN=9 -DOPEN_JUMP -DKEEP_PARTIAL -D"$pass" "$u/long.cu" -o "$pass"
done
nvcc -std=c++17 -arch="$arch" -O3 "$u/check_orbit.cu" -o check_orbit
echo "setup_seconds $((SECONDS-started))"
python3 -B "$u/orbit_replay.py" --source "$src" --output trace16 --top 16
echo "wall_seconds $((SECONDS-started))"
date -u
