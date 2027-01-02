"""Aggregate the five certified waves without double-counting full states."""
import hashlib,json,sys
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent;TOP=HERE.parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from finalize import canonical
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import check

def main():
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree());old=defaultdict(set);new=defaultdict(set);keys=set();weight=0;counts={}
    for f in [TOP/'wave_direct.tsv',TOP/'wave_gaps.tsv',TOP/'extend_gaps.tsv',*TOP.glob('*_hits.tsv')]:
        wave=next((n for n in range(52,108) if f.name==f'round{n}_hits.tsv'),None)
        for l in f.open():
            r,i,w=l.split();r,i=int(r),int(i)
            if wave is None:old[r].add(i);continue
            assert i not in new[r] and i in map(int,rows[r][3:])
            new[r].add(i);counts[wave]=counts.get(wave,0)+1
            b=bytes.fromhex(rows[r][0]);s=corners[i]+b
            v=tuple(int(c,16) for c in w);assert len(v)<=23 and play(s,v) in frames
            check(s,v);k=canonical(s);assert k not in keys;keys.add(k)
            weight+=len({transform(s,p,c)[:24] for p,c in ACTIONS
                         if bytes(c[b[j-24]] for j in p[24:])==b})
    assert all(not old[r]&v for r,v in new.items())
    closed=[r for r,v in new.items() if old[r]|v==set(map(int,rows[r][3:]))]
    out=dict(waves=counts,distinct_full_state_orbits=len(keys),fixed_body_oriented=weight,
        newly_closed_indexed_rows=sorted(closed),scope='Relative to prior listed indexed hits. Other live inventories excluded; indexed closure assumes baseline completeness.')
    (HERE/'constructive-wave-audit107.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
