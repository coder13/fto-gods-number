"""Test cancellations across charged corner macro boundaries.

Only the explicitly supplied macro words are searched. Results describe
corner site actions under face-monochromatic center conditions, not puzzle
diameters. No arbitrary full-puzzle word search is performed.
"""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
from universal_corners import HERE, identity, play, word, fmt, simplify

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    local=[word(s) for s in (HERE/'corner-loops/loops.tsv').read_text().splitlines()]
    bank=[word(s.split('\t')[1]) for s in (HERE/'universal-corners/union.tsv').read_text().splitlines()]
    # A key records corner action and the faces whose colors must be equal.
    def key(w):
        p=play(identity,w)
        assert p[24:36]==identity[24:36]
        mask=0
        for i in range(36,60,3):
            t=p[i:i+3]
            assert sorted(t)==list(range(i,i+3))
            if t!=identity[i:i+3]:
                assert all(t[j]!=i+j for j in range(3))
                mask |= 1 << ((i-36)//3)
        return p[:24],mask
    old={}
    def keep(d,w):
        k=key(w)
        if k not in d or (len(w),w)<(len(d[k]),d[k]):
            d[k]=w
    keep(old,())
    for w in local+bank: keep(old,w)
    for x,y in product(local,repeat=2): keep(old,x+y)
    found=dict(old)
    stats={}
    def test(label,seqs):
        tested=accepted=0
        for seq in seqs:
            tested+=1
            raw=sum(seq,())
            w=tuple(simplify(raw))
            if len(w)>23: continue
            assert play(identity,w)==play(identity,raw)
            accepted+=1
            keep(found,w)
        stats[label]=dict(tested=tested,within_23=accepted)
    test('two_universal',product(bank,repeat=2))
    test('universal_local_both_orders',((x,y) for x,y in
         list(product(bank,local))+list(product(local,bank))))
    test('three_local',product(local,repeat=3))
    test('four_local',product(local,repeat=4))
    test('five_local',product(local,repeat=5))
    test('universal_two_local_all_orders', (
        seq for b in bank for x,y in product(local,repeat=2)
        for seq in ((b,x,y),(x,b,y),(x,y,b))))
    # Compare exact projected actions for each possible mono-face mask.
    hist=Counter()
    for mask in range(256):
        before={p for (p,m) in old if m & mask == m}
        after={p for (p,m) in found if m & mask == m}
        hist[(len(before),len(after-before))]+=1
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'actions.tsv').write_text(''.join(
        f'{p.hex()}\t{m:02x}\t{fmt(w)}\n' for (p,m),w in sorted(found.items())))
    report=dict(search=stats,old_conditions=len(old),new_conditions=len(found),
        mask_histogram=[dict(before=k[0],additional=k[1],masks=v) for k,v in sorted(hist.items())],
        scope='Only the listed sequences of universal and local macros, reduced by the existing sound same-face/commuting simplifier. Face mask conditions are sufficient for preservation of colored centers. No global coverage claim.')
    (a.output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='mask_histogram'}))

if __name__=='__main__': main()
