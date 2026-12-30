#!/usr/bin/env bash
# Run in a clean, private staging directory from the repository root.
set -euo pipefail
umask 077
export PATH="$PWD/cargo/bin:/usr/local/cuda/bin:$PATH"
export CARGO_NET_OFFLINE=true RAYON_NUM_THREADS=1
mkdir -p logs build32 data/upper/uniform-runs
if [[ ! -d dependencies ]]; then cp -R data/upper/remote-src/{dependencies,.cargo} .; fi
rustc --version
nvcc --version
nvidia-smi --query-gpu=name,compute_cap,memory.free,driver_version --format=csv
(cd data/upper && sha256sum -c ../../upper/results/run32-inputs.sha256)
cmp data/upper/targets.txt upper/results/targets.txt
pids=()
run() {
    local label=$1
    shift
    (time "$@") >"logs/build-$label.log" 2>&1 &
    pids+=("$!")
}
rust() {
    cargo build --release --locked --offline --manifest-path upper/Cargo.toml \
        --bin anchors --bin uniform --bin uniform-mass --bin replay-orbit
    local dest=upper/target/release
    local deps=$dest/deps
    local lib=("$deps"/libomelettehedron-*.rlib)
    [[ ${#lib[@]} = 1 && -f ${lib[0]} ]]
    rustc --edition=2021 -O upper/route_audit.rs -o "$dest/route-audit"
    for pair in find_routes:find-routes audit_lift:audit-lift check_starts:check-starts; do
        rustc --edition=2021 -O -C lto=fat -C panic=abort -C codegen-units=1 \
          -L "dependency=$deps" --extern "omelettehedron=${lib[0]}" \
          "upper/${pair%:*}.rs" -o "$dest/${pair#*:}"
    done
}
run rust rust
for f in native_descent check_actions; do
    run "$f" g++ -std=c++17 -O3 -pthread "upper/$f.cpp" -o "build32/$f"
done
# The H200 benchmark parallelized the 30 disjoint columns and used a full
# block per launch. Keep one implementation of the intersection kernels.
python3 -B - <<'PY'
from pathlib import Path
src=Path('upper/uniform_gpu.cu').read_text()
loop='        for (U b = 0; b < K / 32; ++b) {\n            std::vector<Gather> cols;'
size='constexpr U batch = 4096;'
assert src.count(loop)==src.count(size)==1
Path('build32/uniform_gpu.cu').write_text(src.replace(loop,'#pragma omp parallel for schedule(static)\n'+loop)
    .replace(size,'constexpr U batch = 32768;'))
PY
nv=(nvcc -std=c++17 -arch=sm_90 -O3)
run sieve "${nv[@]}" -DSLOT_TILE=16 -Xcompiler=-fopenmp build32/uniform_gpu.cu -o data/upper/sieve
run audit "${nv[@]}" upper/audit_q8.cu -o build32/audit
run descent "${nv[@]}" upper/descent.cu -o build32/descent
run check_orbit "${nv[@]}" upper/check_orbit.cu -o build32/check_orbit
run lift python3 -B upper/audit_lift.py
# Widen only the launch batches used for tracing and recovering scores.
cp upper/*.cuh upper/long.cu upper/rescore.cu build32/
python3 -B - <<'PYTHON'
from pathlib import Path
for name, edits in [
    ('long.cu', [('top == 14 ? 65536 : 32768;', 'top == 14 ? 65536 : 2097152;')]),
    ('return_kernels.cuh', [('batch = 65536;', 'batch = 1048576;'),
                           ('batch = 2048;', 'batch = 32768;')])]:
    p = Path('build32')/name
    text = p.read_text()
    for old,new in edits:
        assert text.count(old) == 1
        text = text.replace(old,new)
    p.write_text(text)
PYTHON
for variant in TRACE_SCORES RECOVER_WORDS; do
    run "$variant" "${nv[@]}" -DMULTI=96 -DRETURNS=2 -DREPEAT -DORBIT_LEN=9 \
        -DOPEN_JUMP -DKEEP_PARTIAL "-D$variant" build32/long.cu -o "build32/$variant"
done
failed=0
for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
if [[ $failed != 0 ]]; then tail -n 15 logs/build-*.log; exit 1; fi
ln -sfn sieve data/upper/full32
sha256sum build32/* data/upper/sieve upper/target/release/{anchors,uniform,uniform-mass,audit-lift,check-starts,find-routes,route-audit,replay-orbit} > logs/build.sha256
echo "Built and verified inputs in $SECONDS s"
