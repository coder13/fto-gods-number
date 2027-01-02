"""Independently replay exported body-meeting joins."""
import argparse,gzip,hashlib,json
from pathlib import Path
from corner_kernel_report import play,undo,check
from audit_rows import native_end

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('witnesses',type=Path);a=p.parse_args()
    with gzip.open(a.source,'rt') as f:rows=[l.rstrip("\n").split("\t") for l in f]
    def path(i):
        _,x,w=rows[i];x=bytes.fromhex(x);w=tuple(int(c,16) for c in w)
        return native_end(x,w),tuple(undo(w)),x
    seen=set();digest=hashlib.sha256()
    with gzip.open(a.witnesses,'rb') as f:
        for line in f:
            digest.update(line);x,w,i,j,k,l=line.decode().rstrip("\n").split("\t")
            x=bytes.fromhex(x);w=tuple(int(c,16) for c in w)
            i,j,k,l=map(int,(i,j,k,l))
            s,u,xi=path(i);t,v,xk=path(k)
            assert 0<=j<=len(u) and 0<=l<=len(v) and xi[24:]==xk[24:]==x[24:]
            assert play(s,u[:j])[24:]==play(t,v[:l])[24:]
            z=u[:j]+v[l:]
            assert tuple(undo(z))==w and play(s,z)==x and x not in seen
            check(x,w);seen.add(x)
    print(json.dumps(dict(verified=len(seen),uncompressed_sha256=digest.hexdigest()),indent=2))
if __name__=='__main__':main()
