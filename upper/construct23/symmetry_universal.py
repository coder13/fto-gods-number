"""Close a body-fixed bank under cost-preserving move symmetries."""
import argparse
from collections import Counter
import json,sys,time
from pathlib import Path
from universal_corners import ROOT,identity,solved,play,undo,word,fmt,check
from model import moves,step
from neighbor_seeds import ACTIONS

def main():
    p=argparse.ArgumentParser()
    p.add_argument('bank',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args(); tick=time.monotonic()
    src={bytes.fromhex(k):word(w) for k,w in
         (l.split('\t') for l in a.bank.read_text().splitlines())}
    out={k:(w,None) for k,w in src.items()}
    sym=[]
    for p,c in ACTIONS:
        inv=bytes(p.index(i) for i in identity)
        rename=tuple(moves.index(step(inv,step(m,p))) for m in moves)
        assert all(step(moves[m],p)==step(p,moves[rename[m]]) for m in range(16))
        sym.append((p,inv,rename))
    for key,w in src.items():
        for g,(p,inv,rename) in enumerate(sym):
            k=bytes(inv[key[p[i]]] for i in range(24))
            old=out.get(k)
            if old is not None and len(old[0])<len(w): continue
            v=tuple(rename[m] for m in w)
            if old is None or (len(v),v)<(len(old[0]),old[0]):
                out[k]=(v,(key.hex(),g))
    for k,(w,_) in out.items():
        s=play(identity,w)
        assert s[:24]==k and s[24:]==identity[24:] and len(w)<=23
        check(play(solved,w),undo(w))
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'bank.tsv').write_text(''.join(f'{k.hex()}\t{fmt(w)}\n' for k,(w,_) in sorted(out.items())))
    (a.output/'provenance.json').write_text(json.dumps(
        {k.hex():dict(source=src[0],symmetry=src[1]) for k,(_,src) in sorted(out.items()) if src is not None},
        separators=(',',':'))+'\n')
    r=dict(input=len(src),symmetries=len(sym),actions=len(out),additional=len(out)-len(src),
           costs=dict(sorted(Counter(len(w) for w,_ in out.values()).items())),
           seconds=round(time.monotonic()-tick,3),
           scope='Symmetry conjugates of the supplied bank, cost preserved. Every word dual-replayed; no optimality claim.')
    (a.output/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r))
if __name__=='__main__': main()
