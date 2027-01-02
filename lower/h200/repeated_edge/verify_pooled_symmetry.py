"""Replay the three symmetry transports and both source paths of each join."""
import argparse,gzip,hashlib,json
from pathlib import Path
from corner_kernel_report import play,undo,check
from audit_rows import native_end
from quotient_audit import EdgeCanonical
from extend23 import rename

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('witnesses',type=Path);a=p.parse_args()
    with gzip.open(a.source,'rt') as f:rows=[l.rstrip("\n").split("\t") for l in f]
    c=EdgeCanonical();digest=hashlib.sha256();n=0;seen=set()
    def source(i):
        x,w,*_=rows[i];x=bytes.fromhex(x);w=tuple(int(m,16) for m in w)
        return native_end(x,w),tuple(undo(w))
    with gzip.open(a.witnesses,'rb') as f:
        for line in f:
            digest.update(line);x,w,r,j,g,q,l,h,d=line.decode().rstrip('\n').split('\t')
            x=bytes.fromhex(x);w=tuple(int(m,16) for m in w)
            r,j,g,q,l,h,d=map(int,(r,j,g,q,l,h,d))
            s,u=source(r);t,v=source(q)
            p=c.can.group[g][0];z=c.can.group[h][0];m=c.can.group[d][0]
            a0=tuple(rename(p,u[:j]));b0=tuple(rename(z,v[l:]))
            assert c.can.apply(play(s,u[:j]),g)[24:]==c.can.apply(play(t,v[:l]),h)[24:]
            y=play(c.can.apply(s,g),a0+b0)
            assert c.can.apply(y,d)==x and tuple(rename(m,undo(a0+b0)))==w
            check(x,w);assert x not in seen;seen.add(x);n+=1
    print(json.dumps(dict(verified=n,uncompressed_sha256=digest.hexdigest()),indent=2))
if __name__=='__main__':main()
