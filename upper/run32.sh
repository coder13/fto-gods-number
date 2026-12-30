#!/usr/bin/env bash
# Clean Linux H200 workspace only. Example: timeout -k 30s 110m bash upper/run32.sh
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
export PATH="$PWD/cargo/bin:$PWD/lean-4.37.1-linux/bin:/usr/local/cuda/bin:$PATH"
export CARGO_HOME="$PWD/cargo" RUSTUP_HOME="$PWD/rustup" CARGO_NET_OFFLINE=true
export CUDA_CACHE_PATH="$PWD/cuda-cache"
unset PYTHONOPTIMIZE
test "$(uname -m)" = x86_64
test "$(nproc)" -ge 20
for tool in g++ curl nvcc nvidia-smi python3 zstd tar timeout flock sha256sum; do
    command -v "$tool" >/dev/null
done
python3 -B - <<'PY'
from pathlib import Path
from shutil import disk_usage
from subprocess import check_output
assert __debug__ and disk_usage('.').free > 55*2**30
assert int(Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0])>165*2**20
name,cap,free=check_output(['nvidia-smi','--query-gpu=name,compute_cap,memory.free',
    '--format=csv,noheader,nounits'],text=True).strip().split(', ')
assert 'H200' in name and cap=='9.0' and int(free)>100000
PY
test ! -e data/upper/uniform-runs
mkdir logs formal
cp -R lean formal/
date -u
curl --retry 3 --max-time 120 -fsSL https://static.rust-lang.org/rustup/archive/1.28.2/x86_64-unknown-linux-gnu/rustup-init -o rustup-init
echo '20a06e644b0d9bd2fbdbfd52d42540bdde820ea7df86e92e533c073da0cdd43c  rustup-init' | sha256sum -c -
chmod u+x rustup-init
./rustup-init -y --no-modify-path --profile minimal --default-toolchain 1.99.0
(
  curl --retry 2 --max-time 360 -fsSL https://github.com/leanprover/lean4/releases/download/v4.37.1/lean-4.37.1-linux.tar.zst -o lean-linux.tar.zst
  echo 'dd354d8f12414de3ca9c53290c70c38f4272bd6d6c9b659da24fd3438873bea1  lean-linux.tar.zst' | sha256sum -c -
  tar --zstd --no-same-owner -xf lean-linux.tar.zst
  lean --version
) >logs/toolchain.log 2>&1 &
toolchain=$!
bash upper/build32.sh > logs/build.log 2>&1
touch built
workers=()
launch() {
    bash upper/stage32.sh "$1" >"logs/$1.run" 2>&1 &
    workers+=("$!")
}
for stage in plans trace descent primitives map starts census routes secondary scalar rows orbit headers points; do
    launch "$stage"
done
wait "$toolchain"
launch lean
launch pointlean
# Report any failed stage. Do not publish a partial result.
failed=0
for pid in "${workers[@]}"; do wait "$pid" || failed=1; done
if ((failed)); then
    echo 'A proof stage failed. Check logs/*.exit and the matching .run file.' >&2
    exit 1
fi
(cd data/upper && python3 -Bu ../../upper/evidence32.py)
echo "Wall time $SECONDS seconds"
