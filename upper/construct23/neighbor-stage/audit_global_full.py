"""Reconcile Global's completed ledgers with the frozen panel.

The ledger is treated as a source of words. This audit independently replays
only the formerly missing indices, avoiding another full family scan.
Kernel soundness of the complete family is established by its Lean proof.
"""
import gzip
import hashlib
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'lower/h200'))
from model import corner_tree, require
from extend23 import check

def main():
    panel=[bytes.fromhex(x) for x in (HERE/'input/panel.txt').read_text().splitlines()]
    corners=sorted(corner_tree())
    obligations=[line.split() for line in (HERE/'lean-residual.tsv').read_text().splitlines()]
    out=[]
    for j,path in [(1,'repair1/body1.txt.gz'),(3,'body3/family.txt.gz'),
                   (4,'repair4/body4.txt.gz'),(5,'repair5/body5.txt.gz'),
                   (7,'repair7/body7.txt.gz'),(8,'repair8/body8.txt.gz')]:
        p=ROOT/'lower/h200/results/global-reverse3/dense15'/path
        raw=gzip.decompress(p.read_bytes())
        lines=raw.decode().splitlines()
        require(lines[0]=='FTO1 '+panel[j][24:].hex() and len(lines)==11521,'ledger alignment')
        require(all(0<len(w)<=23 and all(c in '0123456789abcdef' for c in w)
                    for w in lines[1:]),'word format')
        selected=[(int(k),bytes.fromhex(s)) for i,k,s,status in obligations if int(i)==j]
        for k,s in selected:
            require(s==corners[k]+panel[j][24:],'physical rank')
            check(s,[int(c,16) for c in lines[k+1]])
        out.append(dict(panel=j,ledger=str(p.relative_to(ROOT)),
                        sha256=hashlib.sha256(raw).hexdigest(),rows=11520,
                        former_sparse_obligations_replayed=len(selected)))
    remaining=[line.split() for line in (HERE/'lean-residual.tsv').read_text().splitlines()]
    residual={bytes.fromhex(s) for i,k,s,status in remaining if int(i) in (2,6)}
    source=ROOT/'lower/h200/results/global-reverse3/dense15/repair4/left78.tsv'
    source_rows=[line.split() for line in source.read_text().splitlines()]
    actual={bytes.fromhex(s) for h,s in source_rows if bytes.fromhex(s)[24:] in
            (panel[2][24:],panel[6][24:])}
    require(len(residual)==54 and actual==residual, 'two-family residual')
    p=ROOT/'lower/h200/results/global-reverse3/four/splice.tsv'
    words={bytes.fromhex(s):w for s,w in (line.split() for line in p.read_text().splitlines())}
    state=corners[10333]+panel[6][24:]
    w=words[state]
    check(state,[int(c,16) for c in w])
    return dict(full_ledgers=out,remaining_two_families=len(residual),prior_extra=dict(panel=6,rank=10333,state=state.hex(),word=w),
                scope='Selected residual words dual-replayed; full-ledger kernel proof is separate.')

if __name__=='__main__':
    result=json.dumps(main(),indent=2,sort_keys=True)+'\n'
    if '--check' in sys.argv:
        require((HERE/'global-full-audit.json').read_text()==result,'audit changed')
    else:
        (HERE/'global-full-audit.json').write_text(result)
    print(result,end='')
