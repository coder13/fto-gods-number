"""Count canonical and stabilizer-weighted gap coverage on the frozen panel."""
from pathlib import Path
from collections import Counter
from short_receipts import ROOT
from neighbor_seeds import ACTIONS
from model import corner_tree

HERE=Path(__file__).resolve().parent

def main():
    corners=sorted(corner_tree())
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').open()]
    def keys(name):
        f=HERE/name
        return {tuple(map(int,l.split()[:2])) for l in f.open()} if f.exists() else set()
    direct=keys('wave_direct.tsv')
    extensions=keys('extend_gaps.tsv')|keys('wave_gaps.tsv')
    searches=set().union(*(keys(f.name) for f in HERE.glob('*_hits.tsv')))
    missing=[set(map(int,r[3:])) for r in rows]
    def closed(covered):
        hits={}
        for r,i in covered:
            assert i in missing[r]
            hits.setdefault(r,set()).add(i)
        return {r for r,s in hits.items() if s==missing[r]}
    base=closed(direct)
    added=(extensions|searches)-direct
    total=direct|extensions|searches
    new=closed(total)-base
    weight=0
    byrow=Counter()
    for r,i in added:
        body=bytes.fromhex(rows[r][0])
        c0=corners[i]
        orbit={bytes(c[c0[j]] for j in p[:24]) for p,c in ACTIONS
               if bytes(c[body[j-24]] for j in p[24:])==body}
        byrow[r]+=len(orbit)
        weight+=len(orbit)
    print('direct representatives',len(direct),'additional canonical',len(added))
    print('additional oriented corners at fixed canonical bodies',weight)
    print('closed direct',len(base),sorted(base),'new complete rows',len(new),sorted(new))
    print('scope: frozen gap panel and listed banks only; no global diameter claim')

if __name__=='__main__': main()
