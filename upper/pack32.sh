#!/usr/bin/env bash
# Produce the portable input kit from an existing checkout with frozen data.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
out=data/upper/production32.tar.zst
test ! -e "$out"
dir=$(mktemp -d data/upper/pack32.XXXXXXXX)
# Preserve paths relative to the repository. Exclude build products, local
# research notes, ssh state and all results from the current attempt.
git ls-files lean upper | grep -E '^(lean/|upper/[^/]+\.(rs|sh|py|cu|cuh|cpp|hpp|h|toml|lock)$)' > "$dir/files"
for f in targets.txt destinations.log run32-inputs.sha256 run32-reference.sha256 \
         routes417.txt stage16.log check-actions.log descent.log audit-products.log \
         audit-lift.log native-rank.log checkpoint560.log; do
    echo "upper/results/$f" >> "$dir/files"
done
awk '{print "data/upper/" $2}' upper/results/run32-inputs.sha256 >> "$dir/files"
printf '%s\n' data/upper/remote-src/{dependencies,.cargo/config.toml} >> "$dir/files"
for f in build32.sh check_starts.rs stage32.sh run32.sh prepare32.py census32.py evidence32.py; do
    grep -Fxq "upper/$f" "$dir/files"
done
(cd data/upper && python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
rows=Path('../../upper/results/run32-inputs.sha256').read_text().splitlines()
assert __debug__ and len(rows)==17
for line in rows:
    expected, name = line.split()
    h=sha256()
    with open(name,'rb') as src:
        for buf in iter(lambda: src.read(2**20),b''):
            h.update(buf)
    assert h.hexdigest()==expected, name
PY
)
while read -r f; do test -r "$f" && test ! -L "$f" || exit 1; done < "$dir/files"
COPYFILE_DISABLE=1 tar --no-xattrs -cf - -T "$dir/files" | zstd -q -2 -T2 > "$dir/kit.zst"
mv "$dir/kit.zst" "$out"
shasum -a 256 "$out"
