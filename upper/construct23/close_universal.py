"""Measure two-word cancellation among discovered body-site-fixed macros."""
import argparse
from collections import Counter
import json
from pathlib import Path
from universal_corners import identity, play, word, fmt, simplify

def main():
    p=argparse.ArgumentParser()
    p.add_argument('actions',type=Path)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--rounds',type=int,default=1,choices=range(1,6))
    p.add_argument('--plain',action='store_true',help='Read corner-action and word TSV')
    a=p.parse_args()
    bank={}
    for line in a.actions.read_text().splitlines():
        if a.plain:
            k,w=line.split('\t')
            bank[bytes.fromhex(k)]=word(w)
        else:
            k,mask,w=line.split('\t')
            if mask=='00':
                bank[bytes.fromhex(k)]=word(w)
    initial=dict(bank)
    rounds=[]
    for iteration in range(a.rounds):
        before=dict(bank)
        hits=0
        for x in before.values():
            for y in before.values():
                w=tuple(simplify(x+y))
                if len(w)>23: continue
                hits+=1
                s=play(identity,w)
                assert s[24:]==identity[24:]
                k=s[:24]
                if k not in bank or (len(w),w)<(len(bank[k]),bank[k]):
                    bank[k]=w
        rounds.append(dict(before=len(before),pairs=len(before)**2,within_23=hits,
                           after=len(bank),new=len(bank)-len(before)))
        if bank==before: break
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'bank.tsv').write_text(''.join(f'{k.hex()}\t{fmt(w)}\n' for k,w in sorted(bank.items())))
    r=dict(before=len(initial),rounds=rounds,after=len(bank),
           new=len(bank)-len(initial),costs=dict(sorted(Counter(map(len,bank.values())).items())),
           scope='Bounded pairwise closure rounds using sound commuting/same-face reductions. Labelled body fixed. No global completeness claim.')
    (a.output/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r))
if __name__=='__main__': main()
