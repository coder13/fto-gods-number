"""Freeze unresolved full-state targets at the edb9276 constructive snapshot."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23'))
from short_receipts import ROOT
from model import corner_tree
from neighbor_seeds import ACTIONS
from extend_gaps import transform

REV='edb9276'
def sha(x): return hashlib.sha256(x).hexdigest()
def at(path):
    return subprocess.check_output(['git','show',f'{REV}:{path}'],cwd=ROOT).decode()

def make():
    rows=[s.split() for s in at('lower/h200/results/global-return-gaps.tsv').splitlines()]
    files=subprocess.check_output(['git','ls-tree','-r','--name-only',REV,'upper/construct23'],cwd=ROOT,text=True).splitlines()
    names=[p for p in files if p.endswith('_hits.tsv') or p in
           ['upper/construct23/'+x for x in ('wave_direct.tsv','wave_gaps.tsv','extend_gaps.tsv')]]
    known={tuple(map(int,l.split()[:2])) for p in names for l in at(p).splitlines()}
    corners=sorted(corner_tree())
    candidates=[]
    for r,row in enumerate(rows):
        ids=[int(i) for i in row[3:] if (r,int(i)) not in known]
        if len(ids)>=13:
            candidates.append((sha(bytes.fromhex(row[0])),r,ids))
    selected=sorted(candidates)[:16]
    assert len(selected)==16
    targets=[];meta=[];orbits=set()
    for _,r,ids in selected:
        states=[corners[i]+bytes.fromhex(rows[r][0]) for i in ids]
        bystate={sha(s):s for s in states}
        for digest in sorted(bystate)[:4]:
            s=bystate[digest]
            orbit=min(transform(s,p,c) for p,c in ACTIONS)
            assert orbit not in orbits
            orbits.add(orbit)
            i=corners.index(s[:24])
            targets.append(f'{digest}\t{s.hex()}\n')
            meta.append(f'{digest}\t{r}\t{i}\n')
    return ''.join(sorted(targets)),''.join(sorted(meta))

if __name__=='__main__':
    a,b=make()
    for name,raw in [('targets.tsv',a),('provenance.tsv',b)]:
        path=HERE/name
        if '--write' in sys.argv:
            with path.open('x') as f:f.write(raw)
        else: assert path.read_text()==raw
    print('targets',len(a.splitlines()),'SHA256',sha(a.encode()))
