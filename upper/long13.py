"""Prepare the nonzero long-ring exclusions for the --new13 search.

Run in data/upper after reproducing long23 and the Lean LongList pages.
"""
from pathlib import Path
from hashlib import sha256

from return_keys import RECORD, read

out = Path('long13')
out.mkdir(exist_ok=True)
if not (out/'native-key.bin').exists():
    (out/'native-key.bin').symlink_to('../native-key.bin')
assert (out/'native-key.bin').read_bytes() == Path('native-key.bin').read_bytes()
total = 0
for k in range(12, 27):
    dest = out/f'key{k}-12.bin'
    paths = [Path('long23')/(s+dest.name) for s in ('','ret8-')]
    best = {}
    for path in paths:
        rows = read(path)
        assert len(rows)*RECORD.size == path.stat().st_size
        for b, (a, w, f) in rows.items():
            assert w.bit_length() <= 49 and f < 12
            if b not in best or w.bit_length() < best[b][1].bit_length():
                best[b] = a, w, f
    data = b''.join(RECORD.pack(b,*v) for b,v in sorted(best.items()))
    dest.write_bytes(data)
    total += len(best)
    print(k, len(best), sha256(data).hexdigest())
assert total == 1628054
print('prior', total, 'remaining', 15*369600-total)
