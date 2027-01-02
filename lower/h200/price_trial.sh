#!/usr/bin/env bash
# Run from a fresh extracted pilot kit. Input is the hourly compute rate.
set -euo pipefail
cd "$(dirname "$0")/../.."
rate=${1:?supply the hourly GPU price in USD}
u=lower/h200
test -f reference.json && test -f catalogue
test ! -e data/trial || { echo "Use a fresh directory for timing" >&2; exit 1; }
python3 -B -c 'import math,sys; x=float(sys.argv[1]); assert math.isfinite(x) and x>0' "$rate"
nvidia-smi --query-gpu=name,compute_cap,memory.free --format=csv
arch=$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader | head -1 | tr -d '. ')
free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
[[ "$arch" =~ ^[0-9]+$ && "$free" -ge 17500 ]] || {
    echo "Requires a single CUDA GPU with at least 17,500 MiB free" >&2; exit 1;
}
export GPU_ARCH=sm_$arch
bash "$u/build.sh" gpu-small
engine=data/lower-gpu/engine-gpu
timeout -k 5 90 python3 -B "$u/test.py" "$engine" --fast
timeout -k 5 245 python3 -Bu "$u/fleet.py" data/trial 1120 1204 1103 1114 \
    --extra catalogue --merge --tight --sample 24 --radius 10 --batch 32768 \
    --engine "$engine" --seconds 235 >trial.log 2>&1
python3 -B "$u/pilot_cost.py" data/trial trial.log "$rate" reference.json
