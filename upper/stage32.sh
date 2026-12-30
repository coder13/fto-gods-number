#!/usr/bin/env bash
# Launch each stage from the repository root. Use a fresh workspace per run.
set -euo pipefail
umask 077
export PATH="$PWD/cargo/bin:/usr/local/cuda/bin:$PATH"
export RAYON_NUM_THREADS=1 OMP_NUM_THREADS=12
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
u="$PWD/upper"
b="$u/target/release"
root=$PWD
log="$root/logs"
d="$root/data/upper"
db=open-orbit9-repeat-away-counts16-96.bin
stage=${1:?missing stage}
[[ "$stage" =~ ^[a-z]+$ ]]
mkdir -p "$log"
exec 9>"$log/$stage.lock"
flock -n 9
[[ ! -e "$log/$stage.ok" ]]
trap 'rc=$?; echo "$rc" > "$log/$stage.exit"; date -u; exit "$rc"' EXIT
wait_for() {
    local end=$((SECONDS+$2))
    until [[ -e "$1" ]]; do
        if ((SECONDS > end)); then echo "Timeout waiting for $1" >&2; exit 1; fi
        sleep 2
    done
}
date -u
wait_for "$root/built" 600
cd "$d"
case $stage in
  trace)
    mkdir "$root/orbit"
    cd "$root/orbit"
    for tool in TRACE_SCORES RECOVER_WORDS check_orbit; do ln -s "$root/build32/$tool" .; done
    ln -s "$b/replay-orbit" .
    python3 -Bu "$u/orbit_replay.py" --source "$d" --output trace16 --top 16 > "$log/orbit.log"
    touch verified
    ;;
  starts)
    "$b/check-starts" > "$log/start-check.log"
    ;;
  map)
    mkdir -p "$root/formal/upper/results" "$root/formal/data/upper"
    cp "$u"/*.py "$root/formal/upper/"
    cp "$u/results/destinations.log" "$root/formal/upper/results/"
    cd "$root/formal"
    python3 -B upper/route_inputs.py > "$log/regenerate.log"
    cmp data/upper/route-map.bin "$d/route-map.bin"
    ;;
  plans)
    python3 -Bu "$u/prepare32.py" > "$log/plans.log"
    ;;
  lean)
    cd "$root/formal/lean"
    export PATH="$root/lean-4.37.1-linux/bin:$PATH" LEAN_NUM_THREADS=6
    nice -n 12 lake build Fto.Trapezoid
    printf '%s\n' 'import Fto.Trapezoid' '#print axioms Fto.Physical.Trapezoid.census32' > Scope32.lean
    lake env lean Scope32.lean
    ;;
  pointlean)
    wait_for "$log/points.ok" 6600
    wait_for "$log/lean.ok" 6600
    export PATH="$root/lean-4.37.1-linux/bin:$PATH" LEAN_NUM_THREADS=8
    python3 -Bu "$u/point_cert.py" pointwise766.starts --tsv points.tsv \
        --census --lean "$root/formal/lean/Fto" > "$log/point-lean-input.log"
    cmp "$log/point-cert.log" "$log/point-lean-input.log"
    cd "$root/formal/lean"
    lake build Fto.CensusPoints
    printf '%s\n' 'import Fto.CensusPoints' 'import Fto.Trapezoid' \
        '#print axioms Fto.Sliced.CensusPoints.certificates' \
        '#print axioms Fto.Physical.Trapezoid.census32' > CensusAxioms.lean
    lake env lean CensusAxioms.lean > "$log/axioms.log"
    ;;
  descent)
    "$root/build32/descent" > "$log/descent.log"
    grep '  ranks.bin$' "$u/results/descent.log" | sha256sum -c -
    cd "$root"
    # libstdc++ regex_search is recursive on long packed Lean literals.
    ulimit -s 262144
    build32/check_actions data/upper/cover.bin > "$log/actions.log"
    diff -u upper/results/check-actions.log "$log/actions.log"
    build32/native_descent data/upper/ranks.bin 5 > "$log/native.log"
    diff -u upper/results/native-rank.log "$log/native.log"
    ;;
  primitives)
    "$b/uniform" --check-products > "$log/products.log"
    diff -u "$u/results/audit-products.log" "$log/products.log"
    "$b/audit-lift" > "$log/lift.log"
    diff -u "$u/results/audit-lift.log" "$log/lift.log"
    wait_for uniform-runs/r0.plans 300
    "$root/build32/audit" uniform-runs/r0.plans > "$log/selectors.log"
    ;;
  census)
    python3 -Bu "$u/census32.py"
    ;;
  routes)
    python3 -Bu "$u/route_queue.py" --plans uniform-runs --bin "$b" --out certs \
        --threads 9 --batch 9 --until 766 --idle 1200
    python3 -Bu "$u/audit_receipts.py" routes certs/manifest.txt > "$log/route-replay.log"
    head -n "$(wc -l < "$u/results/routes417.txt")" certs/manifest.txt | cmp - "$u/results/routes417.txt"
    ;;
  secondary)
    python3 -Bu "$u/secondary32.py" > "$log/secondary.log"
    ;;
  scalar)
    python3 -Bu "$u/sample_uniform.py" --first 0 --until 766 --batch 16 --wait 1200 > "$log/samples.log"
    python3 -Bu "$u/audit_receipts.py" samples "$log/samples.log" > "$log/sample-replay.log"
    ;;
  rows)
    python3 -Bu "$u/rank_checkpoint.py" --until 766 --recheck --wait 1200 > "$log/checkpoint765.log"
    wait_for "$log/descent.ok" 180
    python3 -Bu "$u/deep_rows.py" --until 766 > "$log/deep765.log"
    grep -F 'remaining 0 difficult 1155720372584474880' "$log/checkpoint765.log"
    ;;
  orbit)
    wait_for "$root/orbit/verified" 1200
    (cd "$root/orbit/trace16" && awk '/ (words|targets)\.bin$/ && length($1)==64 {print $1"  "$2}' \
        "$u/results/stage16.log" > "$log/orbit.sha256" && test "$(wc -l < "$log/orbit.sha256")" = 2 &&
        sha256sum -c "$log/orbit.sha256")
    "$b/replay-orbit" --relative relative.bin
    "$b/replay-orbit" --depth 16 "$root/orbit/trace16/words.bin"
    "$root/build32/check_orbit" relative.bin anchors.bin "$db" "$root/orbit/trace16/words.bin"
    ;;
  headers)
    wait_for "$log/census.ok" 6500
    python3 -Bu "$u/audit_headers.py" --until 766 > "$log/headers.log"
    ;;
  points)
    wait_for "$log/census.ok" 6500
    wait_for "$log/orbit.ok" 300
    python3 -Bu "$u/pointwise.py" --until 766 > "$log/pointwise.log"
    "$b/anchors" --point-replay "$db" "$root/orbit/trace16/words.bin" pointwise766.starts > points.tsv
    python3 -Bu "$u/point_cert.py" pointwise766.starts --tsv points.tsv > "$log/point-cert.log"
    ;;
  *) exit 2 ;;
esac
echo "stage $stage complete in $SECONDS seconds"
touch "$log/$stage.ok"
