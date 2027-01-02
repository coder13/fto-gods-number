#!/usr/bin/env bash
# Run inside a separate source tree. The predecessor writes LOG.rc on exit.
set -eu
prev=$1
deadline=$2
extra=$3
while [[ ! -f $prev.rc ]]; do
    (( $(date +%s) < deadline )) || exit 2
    sleep 5
done
[[ $(cat "$prev.rc") == 0 ]] || exit 3
if grep -Eq '^completed [0-9]+ 23 unresolved [1-9]' "$prev.log"; then
    echo 'Prior search has a potential lower-bound witness, review first'
    exit 4
fi
opts=()
if [[ -n ${4:-} ]]; then
  read -ra jobs < "$4"
  (( ${#jobs[@]} > 0 ))
  opts+=(--merge)
else
  mapfile -t jobs < <(awk '$2==24{print NR+30}' "$extra")
  (( ${#jobs[@]} == 10 ))
fi
remaining=$((deadline-$(date +%s)))
((remaining>180)) || exit 2
[[ ! -e fleet.log && ! -e fleet.rc ]]
touch fleet.log
timeout "$((remaining+30))" python3 -B lower/h200/fleet_audit.py data/r2 fleet.log > audit.log 2>&1 &
watcher=$!
set +e
timeout -k 10 "$remaining" python3 -Bu lower/h200/fleet.py data/r2 "${jobs[@]}" --extra "$extra" "${opts[@]}" --seconds "$((remaining-20))" --engine data/lower-gpu/engine-gpu >>fleet.log 2>&1
rc=$?
echo "$rc" >fleet.rc
wait "$watcher" || exit 5
exit "$rc"
