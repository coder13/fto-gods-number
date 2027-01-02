"""Replay each emitted conditional action in native and geometric models."""
import argparse
from collections import Counter
import json
from pathlib import Path
from universal_corners import identity, solved, play, undo, word, check

def main():
    p=argparse.ArgumentParser()
    p.add_argument('actions',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    rows={}
    for line in a.actions.read_text().splitlines():
        corner,mask,raw=line.split('\t')
        corner=bytes.fromhex(corner); mask=int(mask,16); w=word(raw)
        assert (corner,mask) not in rows and len(w)<=23
        p=play(identity,w)
        assert p[:24]==corner and p[24:36]==identity[24:36]
        actual=0
        for i in range(36,60,3):
            t=p[i:i+3]
            assert sorted(t)==list(range(i,i+3))
            if t!=identity[i:i+3]:
                assert all(t[j]!=i+j for j in range(3))
                actual |= 1 << ((i-36)//3)
        assert actual==mask
        s=play(solved,w)
        assert s[24:]==solved[24:]
        check(s,undo(w))
        rows[corner,mask]=len(w)
    counts=[len({p for p,m in rows if m&mask==m}) for mask in range(256)]
    report=dict(conditions=len(rows),unconditional_actions=counts[0],
                max_actions=max(counts),min_actions=min(counts),
                word_costs=dict(sorted(Counter(rows.values()).items())),
                scope='All listed words independently replayed in native and geometric models. Each mask requires the indicated center faces to be monochromatic. Counts are distinct labelled corner actions.')
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__': main()
