#!/usr/bin/env bash
# Rebuild in new temporary storage, leaving all source evidence unchanged.
set -eu
cd "$(dirname "$0")"/../..
(cd lean && lake build Fto.Lower.GlobalFamily)
cd lower/h200
work=$(mktemp -d)
echo "Verification files are in $work"
python3 -B orbit_feed.py "$work/ledgers"
python3 -B global_inverse.py "$work/ledgers" "$work/baseline"
c++ -std=c++17 -O3 global_inverse.cpp -o "$work/baseline/audit"
(cd "$work/baseline" && ./audit > counts.txt)
cmp "$work/baseline/counts.txt" results/global-inverse-counts.txt
cmp "$work/baseline/completed.tsv" results/global-inverse-completed.tsv
python3 -B global_gaps.py "$work/targets.tsv" --ledgers "$work/ledgers" --gaps "$work/baseline/gaps.tsv"
cmp "$work/targets.tsv" results/global-gaps-targets.tsv
python3 -B global_gap_audit.py "$work/baseline" "$work/rebuilt" > "$work/report.json"
cmp "$work/report.json" results/global-gaps-report.json
cmp "$work/rebuilt/pending.tsv" results/global-gaps-pending.tsv
cmp "$work/rebuilt/derived.tsv" results/global-gaps-derived.tsv
python3 -B global_gaps.py "$work/rebuilt/pending.tsv" --readable "$work/scrambles.tsv"
cmp "$work/scrambles.tsv" results/global-gaps-scrambles.tsv
cmp "$work/rebuilt/union/counts.txt" results/global-gaps-counts.txt
cmp "$work/rebuilt/union/completed.tsv" results/global-gaps-completed.tsv
cmp "$work/rebuilt/union/strata.tsv" results/global-strata.tsv
python3 -B global_family_verify.py "$work/rebuilt" --jobs "${JOBS:-2}" > "$work/proofs.jsonl"
cmp "$work/proofs.jsonl" results/global-gaps-proofs.jsonl
mkdir "$work/ring"
for name in model complete.txt individual.tsv; do
    ln -s "$work/rebuilt/union/$name" "$work/ring/$name"
done
c++ -std=c++17 -O3 global_ring.cpp -o "$work/ring/ring"
(cd "$work/ring" && ./ring > counts.txt)
for name in counts.txt completed.tsv strata.tsv gaps.tsv; do
    cmp "$work/ring/$name" "results/global-ring-$name"
done
awk 'NR==FNR{seen[$1]=1;next} !($1 in seen){print $1}' \
    results/global-gaps-completed.tsv "$work/ring/completed.tsv" > "$work/ring/wanted.txt"
c++ -std=c++17 -O3 -DFTO_EXTRA_RING global_trace.cpp -o "$work/ring/trace"
(cd "$work/ring" && touch extra.tsv && ./trace > trace.tsv)
python3 -B global_family_verify.py "$work/ring" --jobs "${JOBS:-2}" > "$work/ring/proofs.jsonl"
cmp "$work/ring/proofs.jsonl" results/global-ring-proofs.jsonl
python3 -B global_workload.py > "$work/workload.json"
cmp "$work/workload.json" results/global-workload.json
python3 -B global_budget.py > "$work/month.json"
cmp "$work/month.json" results/global-budget.json
