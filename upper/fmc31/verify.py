"""Recheck archived positives without the search databases or any GPU."""
from collections import Counter
import csv
import gzip
from hashlib import sha256
from pathlib import Path
import sys

from check import (GOAL, HERE, check_windows, convert, lift, lift_tables, model,
                   moves, play, read_frontier, templates, test_window)

R = HERE/'results'


def require_hashes(manifest, directory, subset=None):
    seen = set()
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if subset is not None and name not in subset:
            continue
        h = sha256()
        with (directory/name).open('rb') as f:
            for chunk in iter(lambda: f.read(1<<20), b''):
                h.update(chunk)
        if h.hexdigest() != digest:
            raise ValueError(f'wrong digest for {name}')
        seen.add(name)
    if subset is not None and seen != subset:
        raise ValueError('incomplete manifest')


def compact_matches(path):
    # Archive only actual hits on the hard lifted starts for a fast replay.
    focus = {}
    with (path/'comparison.tsv').open() as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['seam']=='1':
                focus[int(r['row']),int(r['beta'])] = r['start']
    out = []
    with (path/'search5.tsv').open() as f:
        for i, line in enumerate(f):
            q, c, packed, digits, *hits = line.split()
            for h in hits:
                b, d, k, first, w = h.split(':')
                if (i,int(b)) in focus:
                    start = focus.pop((i,int(b)))
                    out.append(f'{i}\t{q}\t{c}\t{packed}\t{digits}\t{b}\t{w}\t{start}\n')
    assert not focus and len(out)==2747
    return ''.join(out).encode()


def replay():
    require_hashes(R/'checksums.sha256', R)
    keys = read_frontier()
    wins = check_windows(R)
    records = {}
    with (R/'repairs.tsv').open() as f:
        for row in csv.DictReader(f, delimiter='\t'):
            i = int(row['row'])
            assert i not in records
            assert tuple(int(row[k]) for k in ['q','pc','packedB']) in keys
            x = bytes(map(int,row['stickers']))
            s = convert.project(x)
            w = moves(row['solution'])
            assert len(w)<=22 and play(x,w) in GOAL and model.play(s,w) in model.frames
            if i in wins:
                b, d, h = map(int,(row['beta'],row['d'],row['h']))
                u, v = test_window(s,x,{b:(d,h,moves(row['original']))},wins[i])
                assert (row['before'],row['after']) == (u,v) and wins[i][-1]==w
            records[i] = (s,row)
    assert len(wins)==57 and len(records)==58 and wins.keys() <= records.keys()
    for z, row in records.values():
        source = records[int(row['source'])][0]
        p,c = model.group_actions()[int(row['sym'])]
        assert model.step(c, model.step(source,p)) == z
    t = templates(R/'templates.tsv')
    views = lift_tables(t)
    closed = set()
    with gzip.open(R/'complete.tsv.gz','rt') as f:
        for line in f:
            q, c, b, digits, *hits = line.split()
            assert (int(q),int(c),int(b)) in keys
            x = bytes(map(int,digits))
            assert len(hits)==8 and {int(s.split(':')[0]) for s in hits} == set(t[int(q)])
            for h in hits:
                m, d, shift, first, w = h.split(':')
                check_predecessor(x,int(m),moves(w))
            closed.add(convert.project(x))
    assert len(closed)==2876 and len(closed | {s for s,_ in records.values()})==2928

    with gzip.open(R/'comparison.tsv.gz','rt') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    starts = {r['start'] for r in rows}
    hard = {(int(r['row']),int(r['beta'])):r['start'] for r in rows if r['seam']=='1'}
    assert len(hard)==2747 and len(starts)==len(rows)==3998
    assert Counter(r['ranks'] for r in rows)=={'99':81,'910':3917}
    with gzip.open(R/'matched.tsv.gz','rt') as f:
        for line in f:
            i,q,c,key,digits,b,w,start = line.split()
            assert (int(q),int(c),int(key)) in keys
            x = bytes(map(int,digits))
            assert hard.pop((int(i),int(b))) == start
            assert lift(digits.encode(),views[int(q),int(b)])==start.encode()
            tail = check_predecessor(x,int(b),moves(w))
            prefix = t[int(q)][int(b)]
            lifted = play(x,model.undo(prefix))
            assert play(lifted,prefix[:-1]+tail) in GOAL
    assert not hard
    with gzip.open(R/'probe10.tsv.gz','rt') as f:
        for line in f:
            start, solution = line.rstrip().split('\t')
            starts.remove(start)
            w = list(map(convert.move,solution.split()))
            assert len(w)<=31 and play(bytes(map(int,start)),w) in GOAL
    assert not starts
    print('Verified 58 direct repairs, 2876 complete entrance sets, 2747 matched repairs and 3998 baseline solutions.')


def check_predecessor(x,m,w):
    assert w[0] in (m,m^8) and len(w) in (23,24)
    tail = ([m^8] if w[0]==m else []) + w[1:]
    assert len(tail)<=23 and play(x,w) in GOAL
    assert play(play(x,[m^8]),tail) in GOAL
    return tail


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('run without -O')
    if len(sys.argv)==1:
        replay()
    elif sys.argv[1]=='databases':
        expected = HERE.parent/'results/long31/long31-inputs.sha256'
        for name, path in zip(['words.bin','ranks.bin'],sys.argv[2:],strict=True):
            p = Path(path)
            assert p.name == name
            require_hashes(expected,p.parent,{name})
    elif sys.argv[1]=='lean':
        require_hashes(R/'replay.sha256',Path(sys.argv[2]),{'Certificate.lean'})
    elif sys.argv[1]=='full':
        root = Path(sys.argv[2])
        require_hashes(R/'replay.sha256',root)
        assert compact_matches(root) == gzip.decompress((R/'matched.tsv.gz').read_bytes())
        assert gzip.decompress((root/'complete.tsv.gz').read_bytes()) == gzip.decompress((R/'complete.tsv.gz').read_bytes())
        print('All search, replay and certificate digests match.')
    else:
        raise ValueError('unexpected test')
