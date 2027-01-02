#!/usr/bin/env bash
# Usage: bash lower/h200/midrange_trial.sh A100|A40|L40S compile|USD_PER_HOUR
set -euo pipefail
cd "$(dirname "$0")/../.."
profile=${1:?choose A100, A40 or L40S}
action=${2:?supply compile or hourly USD}
case "$profile" in
    A100) arch=sm_80; layout=A100 ;;
    A40) arch=sm_86; layout=L40S ;;
    L40S) arch=sm_89; layout=L40S ;;
    *) echo 'Expected A100, A40 or L40S' >&2; exit 2 ;;
esac
if [[ "$action" != compile ]]; then
    python3 -B -c 'import math,sys; x=float(sys.argv[1]); sys.exit(not (math.isfinite(x) and x>0))' "$action"
fi
command -v patch >/dev/null || { echo "GNU patch required" >&2; exit 1; }
u=lower/h200
mkdir -p data
out=$(mktemp -d "data/midrange-$profile.XXXXXXXX")
echo "Trial tree $PWD/$out"
mkdir -p "$out/$u" "$out/lean/Fto" "$out/data" "$out/upper"
cp upper/{convert,stickers32}.py "$out/upper/"
cp "$u"/*.py "$u"/{engine.cu,midrange_test.cu} "$out/$u/"
cp lean/Fto/{Data,Generators,Frames}.lean "$out/lean/Fto/"
if [[ -f "$u/results/pilot24/catalogue.gz" ]]; then
    gzip -dc "$u/results/pilot24/catalogue.gz" >"$out/catalogue"
    cp "$u/results/pilot24/reference.json" "$out/"
else
    cp catalogue reference.json "$out/"
fi
if ! grep -q 'A singleton stabilizer contains only the identity' "$out/$u/engine.cu"; then
    patch -d "$out" -p1 --batch -F0 <"$u/singleton-hash.patch"
fi
patch -d "$out" -p1 --batch -F0 <"$u/midrange.patch"
cd "$out"
PYTHONPATH="$u" python3 -B -c 'import fleet, check_openings, pilot_cost, test'
for src in engine midrange_test; do
    nvcc -std=c++17 -O3 -lineinfo "-DFTO_$layout" "-arch=$arch" "$u/$src.cu" -o "data/$src"
done
[[ "$action" != compile ]] || exit 0
timeout -k 5 30 data/midrange_test
timeout -k 5 90 python3 -B "$u/test.py" data/engine --fast
timeout -k 5 600 python3 -Bu "$u/fleet.py" data/trial 1120 1204 1103 1114 \
    --extra catalogue --merge --tight --sample 24 --radius 11 --batch 32768 \
    --engine data/engine --seconds 590 >trial.log 2>&1 || {
        rc=$?
        tail -n 10 trial.log >&2
        exit "$rc"
    }
python3 -B "$u/pilot_cost.py" data/trial trial.log "$action" reference.json
