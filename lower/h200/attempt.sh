#!/usr/bin/env bash
# Usage from repo root: bash lower/h200/attempt.sh data/lower-gpu/attempt01 21
set -euo pipefail
job=${1:?pass a fresh job path}
axis=${2:?choose an unresolved axis body from results/bench/backup.in}
case "$axis" in
  21|6) ;;
  *) echo "choose 21 or 6" >&2; exit 2 ;;
esac
test ! -e "$job"
mkdir -p "$(dirname "$job")"
# GNU timeout also signals the worker process group. No billing API calls.
timeout --kill-after=30s 13200s bash -euo pipefail -c '
  job=$1
  u=lower/h200
  engine=data/lower-gpu/engine-gpu
  python3 -B "$u/reverse23.py"
  c++ -O3 -std=c++17 "$u/reverse_test.cpp" -o "$job.reverse-test"
  PYTHONPATH="$u" python3 -B -c "import sys,model; sys.stdout.buffer.write(model.tables())" | "$job.reverse-test"
  free=$(nvidia-smi -i 0 --query-gpu=memory.free --format=csv,noheader,nounits)
  profile=gpu
  if (( free < 141000 )); then profile=gpu-small; fi
  echo "GPU 0 free MiB $free, build profile $profile"
  bash "$u/build.sh" "$profile"
  python3 -B "$u/test.py" "$engine"
  python3 -B "$u/test.py" "$engine" --fast
  python3 -B "$u/axis_plan.py" "$u/results/bench/backup.in" "$2" "$job" --engine "$engine"
  python3 -B "$u/campaign.py" "$job" --canonical --engine "$engine"
' attempt "$job" "$axis" 2>&1 | tee "$job.log"
