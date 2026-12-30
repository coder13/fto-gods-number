"""Collect only the final pointwise residuals, preserving block order.

From data/upper. The output is a unit-weight solve-list input. Paths and
solution words in the original database are unnecessary for direct replay.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from all_blocks import file
from rank_checkpoint import batches


def collect(until):
    seen = set()
    slots = set()
    digest = sha256()
    out = []
    sources = []
    for first,stop in batches(until):
        name = f'{first}-{stop}'
        assert file(name,'done').is_file()
        starts = file(name,'starts').read_bytes()
        digest.update(starts)
        expected = {}
        for line in file(name,'finish').read_text().splitlines():
            slot,n,left = map(int,line.split())
            assert slot not in slots and n > 0 and left == 0
            expected[slot] = n
            slots.add(slot)
        actual = Counter()
        for line in starts.decode().splitlines():
            i,raw = line.split()
            actual[int(i)] += 1
            assert len(raw)==72 and set(raw)==set('01234567')
            if raw not in seen:
                seen.add(raw)
                out.append(raw+' 1\n')
                sources.append(line+'\n')
        assert actual == expected
    entries = ''.join(out).encode()
    Path(f'pointwise{until}.txt').write_bytes(entries)
    data = ''.join(sources).encode()
    Path(f'pointwise{until}.starts').write_bytes(data)
    print('starts',len(sources),'sha256',sha256(data).hexdigest())
    print('blocks',until,'slots',len(slots),'sources',digest.hexdigest())
    print('unique',len(out),'sha256',sha256(entries).hexdigest())


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--until',type=int,required=True)
    a = p.parse_args()
    assert __debug__ and 0 < a.until <= 766
    collect(a.until)
