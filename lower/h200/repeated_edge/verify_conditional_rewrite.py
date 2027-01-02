"""Replay exported conditional replacement provenance and compare to a prior ledger."""
import argparse,gzip,hashlib,json
from pathlib import Path
from corner_kernel_report import check,decode,play,undo
from audit_rows import native_end

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('prior',type=Path)
    p.add_argument('witnesses',type=Path);p.add_argument('--window',type=int,default=6);a=p.parse_args()
    with gzip.open(a.base,'rt') as f: rows=[l.split() for l in f]
    with gzip.open(a.prior,'rt') as f:
        prior={bytes.fromhex(v[0] if len(v[0])==120 else v[1]) for l in f if (v:=l.split())}
    count=overlap=0;seen=set();digest=hashlib.sha256()
    with gzip.open(a.witnesses,'rb') as f:
        for line in f:
            digest.update(line)
            raw,answer,row,j,n,alt=line.decode().split()
            x=bytes.fromhex(raw);w=tuple(int(c,16) for c in answer)
            _,src,sol=rows[int(row)];src=bytes.fromhex(src)
            sol=tuple(int(c,16) for c in sol);frame=native_end(src,sol)
            u=tuple(undo(sol));j=int(j);n=int(n)
            assert 0<=j and j+a.window<=len(u) and 0<=n<=a.window
            v=u[:j]+decode(n,int(alt))+u[j+a.window:]
            mid=play(frame,u[:j])
            assert play(mid,u[j:j+a.window])[24:]==play(mid,decode(n,int(alt)))[24:]
            assert play(frame,v)==x and x[24:]==src[24:] and tuple(undo(v))==w
            check(x,w);assert x not in seen;seen.add(x)
            count+=1;overlap+=x in prior
    print(json.dumps(dict(witnesses=count,prior_overlap=overlap,novel=count-overlap,
                          uncompressed_sha256=digest.hexdigest()),indent=2))
if __name__=='__main__':main()
