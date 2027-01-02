"""Build a small ORW1 sample with witnesses from all ring-stabilizer images."""
import contextlib,io,random,struct
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('upper/explore_cover.py').read().split('# Check the proposed')[0])
rng=random.Random(2901)
sample=[(i,rng.randrange(M)) for i,w in stabs.items() if len(w)>1 for _ in range(8)]
inv=[next(l for l in range(24) if all(rename[l][rename[k][m]]==m for m in range(16))) for k in range(24)]
wanted={(i,sy(inv[k],v)) for i,v in sample for k,t in stabs[i]}
rows={}
with (D/'h200.ldDiOuwD/words.bin').open('rb',buffering=1<<20) as f:
    assert struct.unpack('<4I',f.read(16))==(0x3157524f,27*M,96,16)
    for i in range(27):
        for v in range(M):
            n=struct.unpack('<I',f.read(4))[0]
            raw=f.read(12*n)
            if (i,v) in wanted:
                rows[i,v]=[s for s,_,_ in struct.iter_unpack('<3I',raw)]
assert len(rows)==len(wanted)
with (D/'luna_cover/samples.bin').open('wb') as f:
    def put(*vals): f.write(struct.pack('<'+'I'*len(vals),*vals))
    put(len(sample))
    for i,v in sample:
        before=set(rows[i,v]); after=set(before)
        for k,t in stabs[i]:
            for s in rows[i,sy(inv[k],v)]:
                d,h=s>>20,s&0xfffff
                after.add((d<<20)|transform(i,k,t,h))
        put(i,v,len(before),len(after))
        put(*sorted(before)); put(*sorted(after))
print('sample',len(sample),'source rows',len(rows))
