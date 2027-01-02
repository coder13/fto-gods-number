"""Conjugate body-site-fixed corner words by short ordinary move words."""
import argparse
from collections import Counter
import json
from pathlib import Path
from universal_corners import identity,solved,play,undo,word,fmt,simplify,check

def main():
    p=argparse.ArgumentParser()
    p.add_argument('bank',type=Path)
    p.add_argument('--depth',type=int,choices=(1,2),default=2)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    bank={}
    for line in a.bank.read_text().splitlines():
        k,w=line.split('\t');k=bytes.fromhex(k);w=word(w)
        s=play(identity,w)
        assert s[:24]==k and s[24:]==identity[24:]
        bank[k]=(w,None)
    original=dict(bank)
    conjs=[()]+[(m,) for m in range(16)]
    if a.depth==2:
        conjs += [(m,n) for m in range(16) for n in range(16) if m%8!=n%8]
    tested=accepted=0
    for p in conjs:
        back=tuple(undo(p))
        for key,(w,_) in original.items():
            tested+=1
            raw=p+w+back
            # Sound commuting and same-face reduction can cross both boundaries.
            v=tuple(simplify(raw))
            if len(v)>23: continue
            accepted+=1
            s=play(identity,v)
            assert s==play(identity,raw) and s[24:]==identity[24:]
            k=s[:24];old=bank.get(k)
            if old is None or (len(v),v)<(len(old[0]),old[0]):
                bank[k]=(v,(p,key.hex()))
    for k,(w,_) in bank.items():
        s=play(solved,w)
        assert s[24:]==solved[24:]
        check(s,undo(w))
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'bank.tsv').write_text(''.join(f'{k.hex()}\t{fmt(w)}\n' for k,(w,_) in sorted(bank.items())))
    (a.output/'provenance.json').write_text(json.dumps(
        {k.hex():dict(conjugator=list(src[0]),source=src[1]) for k,(w,src) in sorted(bank.items()) if src is not None},
        indent=2)+'\n')
    report=dict(initial=len(original),conjugators=len(conjs),tested=tested,within_23=accepted,
        actions=len(bank),additional=len(bank)-len(original),
        costs=dict(sorted(Counter(len(w) for w,_ in bank.values()).items())),
        scope='One conjugation pass on the frozen bank, with sound commuting and same-face reduction. Every output word dual-replayed. No claim of shortest costs or global coverage.')
    (a.output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__': main()
