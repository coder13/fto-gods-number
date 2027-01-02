"""Canonicalize a state-first witness fixture with dual replay."""
import argparse,gzip
from pathlib import Path
from quotient_audit import EdgeCanonical,key
from extend23 import rename,check

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--limit',type=int,default=512);a=p.parse_args()
    can=EdgeCanonical();d={}
    with gzip.open(a.source,'rt') as f:
        for i,l in enumerate(f):
            if i>=a.limit:break
            x,w,*_=l.rstrip('\n').split('\t');x=bytes.fromhex(x);w=tuple(int(m,16) for m in w)
            k,g,_=key(can,x);v=tuple(rename(can.can.group[g][0],w));check(k,v)
            if k not in d or len(v)<len(d[k]):d[k]=v
    with gzip.open(a.output,'wt') as f:
        for x,w in sorted(d.items()):f.write(x.hex()+'\t'+''.join(f'{m:x}' for m in w)+'\n')
if __name__=='__main__':main()
