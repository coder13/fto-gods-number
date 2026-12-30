"""Verify a replay TSV independently and optionally produce packed Lean pages.

The first argument is the aggregate .starts from pointwise.py. With
--cache, use previously solved physical input files in exception-cache.
--limit checks only a prefix, with a separate namespace for the trial.
--flexible uses separate pages for the two-sided variable-split replay.
"""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
from convert import record
from sliced import generate


def catalogue(source, limit, tsv, cache):
    rows = source.read_text().splitlines()
    if limit is not None:
        assert 0 < limit <= len(rows)
        rows = rows[:limit]
    raw = [s.split()[1] for s in rows]
    assert raw and len(raw) == len(set(raw))
    if tsv is not None:
        data = tsv.read_bytes()
        print('tsv sha256',sha256(data).hexdigest())
        lines = data.decode().splitlines()
        lookup = dict(line.split('\t') for line in lines)
        assert len(lines) == len(lookup) == len(rows)
        assert lookup.keys() == set(raw)
    else:
        lookup = {s:(cache/s).read_text().strip() for s in raw}
    records = [record(s+'\t'+lookup[s]) for s in raw]
    assert len({s for s,w,f in records}) == len(rows)
    digest = sha256()
    lengths = Counter()
    for s,w,f in records:
        digest.update(s.to_bytes(60,'little')+bytes([f,len(w)])+bytes(w))
        lengths[len(w)] += 1
    print('native',len(rows),'lengths',sorted(lengths.items()),'sha256',digest.hexdigest())
    return records


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--tsv',type=Path)
    g.add_argument('--cache',type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--limit',type=int)
    mode.add_argument('--flexible',action='store_true')
    mode.add_argument('--census',action='store_true',help='use a separate namespace for the final rank-ten census')
    p.add_argument('--lean',type=Path,help='path to lean/Fto')
    a = p.parse_args()
    assert __debug__
    recs = catalogue(a.source,a.limit,a.tsv,a.cache)
    if a.lean:
        ns = ('CensusPoints' if a.census else 'FlexibleWords' if a.flexible
              else 'PointTrial' if a.limit else 'Pointwise')
        dest = a.lean/('CensusPages' if a.census else 'FlexiblePages' if a.flexible else 'PointWords')
        f = a.lean/(ns+'.lean')
        with f.with_suffix('.tmp').open('w') as out, redirect_stdout(out):
            generate(recs,4096,ns,4,None if a.limit else dest)
        f.with_suffix('.tmp').replace(f)
