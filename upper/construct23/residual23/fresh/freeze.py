"""Reconstruct the target-owned residuals from the frozen Global manifest."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
from functools import lru_cache
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'upper/construct23'))
from short_receipts import play,frames
from neighbor_seeds import ACTIONS
from extend_gaps import transform

def sha(s):return hashlib.sha256(s).hexdigest()
@lru_cache(None)
def canon(s):
    return min(transform(s,p,c) for p,c in ACTIONS)

def build():
    raw=gzip.decompress((HERE/'target11-manifest.json.gz').read_bytes())
    m=json.loads(raw)
    originals={a:bytes.fromhex(s) for a,s in (l.split() for l in (HERE.parent/'targets.tsv').open())}
    assert set(originals)==set(m['sources'])
    for a,s in originals.items():
        assert sha(s)==a and play(s,tuple(int(c,16) for c in m['sources'][a])) in frames
    universe={}
    for r in m['rows']:
        s=play(originals[r['source']],(int(r['move'],16),))
        t=canon(s);k=sha(t)
        assert k==r['key']
        universe[k]=t
    for a,s in originals.items():
        t=canon(s);universe[sha(t)]=t
    assert set(universe)==set(m['universe'])
    baseline=set(m['baseline'])|{r['key'] for r in m['rows'] if r['routes']}
    assert baseline<=set(universe)
    remaining=set(universe)-baseline
    assert len(universe)==1053 and len(baseline)==561 and len(remaining)==492
    provenance={}
    for r in m['rows']:
        k=r['key']
        if k in remaining:
            v=(r['source'],r['move'])
            provenance[k]=min(provenance.get(k,v),v)
    assert set(provenance)==remaining
    targets=''.join(f'{k}\t{universe[k].hex()}\n' for k in sorted(remaining))
    sources=''.join(f'{k}\t{provenance[k][0]}\t{provenance[k][1]}\n' for k in sorted(remaining))
    return targets,sources,sha(raw)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    targets,sources,digest=build()
    for name,text in [('targets.tsv',targets),('provenance.tsv',sources)]:
        dest=HERE/name
        if a.write:
            with dest.open('x') as f:f.write(text)
        else:assert dest.read_text()==text
    print('source SHA256',digest,'targets',len(targets.splitlines()),'target SHA256',sha(targets.encode()))
