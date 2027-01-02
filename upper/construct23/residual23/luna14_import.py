"""Transport the frozen Luna witness to its exact indexed representative."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23'))
from finalize import canonical
from short_receipts import play,frames
from model import corner_tree
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def sha(s):return hashlib.sha256(s).hexdigest()
def main(write):
    records=json.loads((HERE/'luna14-record.json').read_text())['records']
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    corners=sorted(corner_tree())
    prior={bytes.fromhex(l) for l in gzip.decompress((HERE/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    other=set()
    for folder in ('fresh','independent'):
        targets=dict(l.split() for l in (HERE/folder/'targets.tsv').open())
        other.update(canonical(bytes.fromhex(s)) for s in targets.values())
    bundle=json.loads((HERE/'local-bundle-manifest.json').read_text())
    out=[]
    for key,rec in records.items():
        r,i=rec['index']
        assert i in map(int,rows[r][3:])
        s=bytes.fromhex(rec['state']);w=tuple(int(c,16) for c in rec['word'])
        assert sha(min(transform(s,p,c) for p,c in ACTIONS))==key
        assert len(w)<=23 and play(s,w) in frames
        check(s,w)
        target=corners[i]+bytes.fromhex(rows[r][0])
        matches=[(p,c) for p,c in ACTIONS if transform(s,p,c)==target]
        assert matches
        words=[]
        for p,c in matches:
            mapping=[]
            for m in range(16):
                y=transform(play(s,(m,)),p,c)
                possible=[n for n in range(16) if play(target,(n,))==y]
                assert len(possible)==1
                mapping.append(possible[0])
            v=tuple(mapping[m] for m in w)
            assert play(target,v) in frames
            check(target,v)
            words.append(v)
        best=min(words,key=lambda x:(len(x),x))
        normalized=canonical(target)
        assert normalized not in prior
        print('overlap with separately certified panel',normalized in other)
        assert str(r) not in bundle
        out.append((r,i,''.join(format(m,'x') for m in best)))
    text=''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(out))
    dest=HERE.parent/'round50_hits.tsv'
    if write:
        with dest.open('x') as f:f.write(text)
    else: assert dest.read_text()==text
    print('transported indexed entries',len(out))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    main(a.write)
