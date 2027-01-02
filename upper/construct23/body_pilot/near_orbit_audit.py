"""Compare a published indexed batch with all earlier indexed receipts."""
from pathlib import Path
import sys,json,re
from functools import lru_cache
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree
from finalize import canonical,body_actions

def main(n):
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree())
    @lru_cache(None)
    def body(r):return bytes.fromhex(rows[r][0])
    @lru_cache(None)
    def basekey(r):return body_actions(body(r))[0]
    @lru_cache(None)
    def key(r,i):return canonical(corners[i]+body(r))
    new={key(int(r),int(i)) for r,i,w in (l.split() for l in (TOP/f'round{n}_hits.tsv').read_text().splitlines())}
    bases={s[24:] for s in new};prior=set()
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        m=re.fullmatch(r'round(\d+)_hits.tsv',f.name)
        if m and int(m[1])>=n:continue
        for l in f.read_text().splitlines():
            r,i=map(int,l.split()[:2])
            if basekey(r) in bases:prior.add(key(r,i))
    result=dict(round=n,distinct_orbits=len(new),prior_indexed_overlap=len(new&prior),
                scope='Earlier indexed receipts only. Other coverage may overlap.')
    (HERE/f'near-orbit{n}-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':main(int(sys.argv[1]))
