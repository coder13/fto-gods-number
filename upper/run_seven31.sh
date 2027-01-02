#!/usr/bin/env bash
# On a prepared Linux host, from data/upper. INPUT = verified words.bin.
# CPU emit -> single CUDA consumer -> CPU sticker replay, in parallel.
# Each stage receives the next shape only after its files have closed.
set -euo pipefail
umask 077
src=$(cd "$(dirname "$0")" && pwd)
if (( $# != 2 )); then
    echo "usage: bash run_seven31.sh INPUT NEW_SCRATCH_DIRECTORY" >&2
    exit 2
fi
words=$(realpath "$1")
db=open-orbit9-repeat-away-counts16-96.bin
mkdir "$2"
out=$(cd "$2" && pwd)
mkdir "$out/bin"
an=${ANCHORS:-$src/target/release/anchors}
[[ -x "$an" ]]
for file in "$words" "$db" anchors.bin relative.bin near5.bin far5.bin orbit-jumps9.bin; do
    [[ -s "$file" ]]
done
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-10}
export RAYON_NUM_THREADS=${RAYON_NUM_THREADS:-12}
export OPENBLAS_NUM_THREADS=1
arch=${ARCH:-sm_90}
# The label needs 8.37 GB for frontiers and the same for the ordered traces.
# Keep both until the independent replays and archival hashes have succeeded.
[[ $(df -B1 --output=avail "$out" | tail -1) -gt 19000000000 ]]
python3 -B - "$words" "$db" "$src/results/mixed31/finish31-inputs.sha256" <<'PY'
import hashlib, sys
from pathlib import Path
file, db, manifest=sys.argv[1:]
hashes={n:h for h,n in (s.split() for s in Path(manifest).read_text().splitlines())}
hashes.update({
    'near5.bin':'ef4673164e1a22b0b30ea01b669409bed7286be91bc94161c4b57ffc4c0ec510',
    'far5.bin':'ad15552825af956265dfdfe7c1f55d5461b3404ae7a32c9736b9afb0100cfda1',
    'orbit-jumps9.bin':'0e8d0639a76df049cf876fbddaedb17dea3d725e96e6689a7101544d5a8a804f',
})
for name in (db, 'anchors.bin', 'relative.bin', 'words.bin', 'near5.bin', 'far5.bin', 'orbit-jumps9.bin'):
    result=hashlib.sha256()
    with open(file if name=='words.bin' else name,'rb') as f:
        for block in iter(lambda:f.read(8<<20),b''):
            result.update(block)
    if result.hexdigest()!=hashes[name]:
        raise SystemExit('input mismatch '+name)
PY
"${CXX:-c++}" -std=c++17 -march=native -fopenmp -O3 "$src/label_front.cpp" -o "$out/bin/front"
nvcc -std=c++17 -arch="$arch" -O3 "$src/repair.cu" -o "$out/bin/repair"
echo "Started $(date -u +%FT%TZ)" >&2
gpu_batches() {
    while read -r tag s rest; do
        [[ $tag == shape ]] || continue
        [[ $s =~ ^(1|2|3|4|5|6|7|8|10|11|19)$ ]] || return 1
        x="$out/s$s"
        echo "GPU shape $s at $(date -u +%FT%TZ)" >&2
        FTO_REPAIR_ORDERED="$x.gbin" "$out/bin/repair" "$words" "$x.brf" 0 5 "$x.gend" 1 \
            >"$x.gpu2" </dev/null || return 1
        echo "5 $s"
        # While replay reconstructs the large first pass, refine the
        # much smaller set of unresolved shifts with a sixth detour step.
        # Shape 1 already has an independent complete finish.
        if [[ $s != 1 ]]; then
            FTO_REPAIR_ORDERED="$x.b6" "$out/bin/repair" "$words" "$x.gend" 6 6 "$x.c6" 1 --both \
                >"$x.t6" </dev/null || return 1
            echo "6 $s"
        fi
    done
}
replay_batches() {
    while read -r depth s; do
        x="$out/s$s"
        echo "Physical replay shape $s through $depth at $(date -u +%FT%TZ)" >&2
        if [[ $depth == 6 ]]; then
            "$an" --repair-replay "$words" "$x.cut" "$x.c6" "$x.b6" --ordered \
                </dev/null >"$x.stdout6" 2>"$x.r6.part"
            mv "$x.r6.part" "$x.r6"
            tail -1 "$x.r6" >&2
            continue
        fi
        "$an" --repair-replay "$words" "$x.brf" "$x.gend" "$x.gbin" --ordered \
            </dev/null >"$x.stdout" 2>"$x.replay"
        (cd "$out" && sha256sum s"$s".{brf,gbin,gend}) >"$x.sha256"
        python3 -B "$src/label_tail.py" "$x" "$x.brf" "$x.gbin" "$x.gend" \
            </dev/null >"$x.primary.part"
        cmp "$x.cut" "$x.gend"
        mv "$x.primary.part" "$x.primary"
        tail -1 "$x.replay" >&2
    done
}
"$out/bin/front" "$words" "$db" 7 "$out" --check-zero | tee "$out/front.log" | \
    gpu_batches | replay_batches
for s in 1 2 3 4 5 6 7 8 10 11 19; do
    [[ -s "$out/s$s.primary" ]]
    if [[ $s != 1 ]]; then [[ -s "$out/s$s.r6" ]]; fi
done
python3 -B "$src/seven31.py" --collect "$out" --trial "$out/evidence" \
    --lean "$out/ClippedSeven.lean" | tee "$out/seven-check.log"
echo "Finished direct checks and detours $(date -u +%FT%TZ)" >&2
