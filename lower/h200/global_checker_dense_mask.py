"""Recover the exact complement directly from eight rows of the external dense mask."""
from global_checker_panel_gaps import keys,corners,A,require,folder,gzip
from pathlib import Path
from hashlib import sha256
import sys
def run(src,dst):
    def code(k):
        v=0
        for j in A:
            for a in k[12+3*j:15+3*j]:v=4*v+A.index(a-36)
        return v
    codes={code(k):k for k in keys}
    positions={}
    with (src.parent/'stream/exact.tsv').open() as f:
        for i,l in enumerate(f):
            a=int(l.split()[0])
            if a in codes:
                require(a not in positions,'duplicate')
                positions[a]=i
    rows=sorted(corners)
    require(len(positions)==8 and len(rows)==11520,'domain')
    with (src/'combined-corners.in').open() as f:
        for _ in range(16):next(f)
        require(all(bytes(map(int,next(f).split()))==c for c in rows),'corner order')
    with (folder/'four/splice.tsv').open() as f:
        repairs={bytes.fromhex(l.split()[0]) for l in f}
    gaps=set()
    with (src/'union.bin').open('rb') as f:
        for a,k in codes.items():
            f.seek(1440*positions[a])
            raw=f.read(1440)
            require(len(raw)==1440,'mask')
            gaps.update(c+k for i,c in enumerate(rows) if not raw[i//8]>>(i%8)&1)
    print('raw',len(gaps),'prior repairs',len(gaps&repairs))
    gaps-=repairs
    counts=[sum(x[24:]==k for x in gaps) for k in keys]
    print('remaining',counts,len(gaps))
    k=keys[counts.index(min(counts))]
    dst.mkdir(exist_ok=False)
    (dst/'left.txt').write_text(''.join(x.hex()+'\n' for x in sorted(gaps)))
    (dst/'targets.tsv').write_text(''.join(sha256(x).hexdigest()+'\t'+x.hex()+'\n' for x in sorted(gaps) if x[24:]==k))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
