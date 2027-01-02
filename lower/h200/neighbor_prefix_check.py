"""Compare the native neighbor transfer with the Lean rerouting algorithm."""
import gzip
import itertools
from pathlib import Path
import random
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'upper/construct23/body_pilot'))
from neighbor_transfer import simplify_any
from neighbor_seeds import COMMUTES
from model import identity,moves,play,require

def reroute(m,w):
    if not w:return None
    a,*tail=w
    if a==m:return tuple(tail)
    if a==m^8:return (m,*tail)
    if COMMUTES[m][a]:
        v=reroute(m,tail)
        if v is not None:return (a,*v)
    return None

def main():
    lean=(ROOT/'lean/Fto/Lower/NeighborPrefix.lean').read_text()
    masks=list(map(int,re.search(r'\#\[([0-9,]+)\]',lean).group(1).split(',')))
    require(masks==[sum(int(v)<<j for j,v in enumerate(row)) for row in COMMUTES],
            'Lean commutation mask differs from native')
    require(all(COMMUTES[m][a]==COMMUTES[m^8][a] for m in range(16) for a in range(16)),
            'inverse commutation')
    n=0
    for size in range(4):
        for w in itertools.product(range(16),repeat=size):
            for m in range(16):
                v=reroute(m,w)
                if v is not None:
                    require(len(v)<=len(w) and play(identity,(m,*v))==play(identity,w),
                            'reroute action')
                n+=1
    # Check the exact production transfer on full-length archived scrambles.
    rng=random.Random(230031); sample=0
    path=ROOT/'upper/construct23/body_pilot/waves-family-bundle'
    for f in sorted(path.glob('*.txt.gz')):
        with gzip.open(f,'rt') as stream:
            next(stream)
            words=stream.read().splitlines()
        for line in rng.sample(words,min(3,len(words))):
            w=tuple(int(c,16) for c in line) if line!='-' else ()
            for m in range(16):
                expected=simplify_any(m,w)
                got=(m^8,*w) if len(w)<=22 else reroute(m,w)
                require(expected==got,'native transfer mismatch')
                if got is not None:
                    require(play(identity,(m,*got))==play(identity,w),'native action')
                sample+=1
    print(f'Commutation masks match; {n} short cases and {sample} archived transfers checked.')

if __name__=='__main__':main()
