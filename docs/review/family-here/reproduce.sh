#!/bin/bash
# Run in a fresh subdirectory so archived evidence stays untouched.
set -euo pipefail
src="$(cd "$(dirname "$0")" && pwd)"
mkdir "$src/rebuild"
cd "$src/rebuild"
c++ -std=c++17 -O3 "$src/join.cpp" -o join
python3 -B "$src/prepare.py"
./join c3 c7 6 23
python3 -B "$src/verify.py"
python3 -B "$src/extended.py"
./join 6x{0..15} 23x{0..15}
python3 -B "$src/verify_extended.py"
python3 -B "$src/audit.py" "$src/repair-2000.jsonl"
if [[ "${1-}" == "--cross-check" ]]; then
    c++ -std=c++17 -O3 -DFIRST_ONLY "$src/join.cpp" -o check
    ./check c3 c7 6 23
    python3 -B - <<'PY'
for name in ('c3','c7','6','23'):
    assert sorted(open(name+'.check'))==sorted(open(name+'.tsv'))
    print(name,'all products identical')
PY
fi
