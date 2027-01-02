"""Audit the chained eight-turn replacement receipts against raw baseline files."""
from pathlib import Path
from model import play,undo,frames
from extend23 import check
import gzip,sys,json
from collections import Counter
from hashlib import sha256
d,w=map(Path,sys.argv[1:])
p=Path('results/global-reverse3/dense15/projected-refill')
seeds=dict(map(str.split,gzip.open(p.parent/'recover6722/verified.tsv.gz','rt')))
def parse(v):return [int(a,16) for a in v]
def proj(x):return x[24:36]+x[45:51]+x[54:]
mid={}
for y,v,x,i in map(str.split,(w/'mid.tsv').read_text().splitlines()):
    i=int(i)
    assert i==len(seeds[x])-8 and v[:i]==seeds[x][:i] and len(v)-i<=8
    assert y not in mid and y not in seeds
    mid[y]=v,x,i
old={l.split()[0] for name in ('union','eight') for l in (p/(name+'.tsv')).read_text().splitlines()}
hits={}
sources=set()
for z,v,y,i,j in map(str.split,(w/'both.tsv').read_text().splitlines()):
    a,x,k=mid[y]
    i,j=int(i),int(j)
    assert max(i,j)==8 and i<=k and v[j:]==a[i:] and z not in hits
    b,c,e=map(bytes.fromhex,(x,y,z))
    assert proj(b)==proj(c)==proj(e)
    assert play(c,parse(a))==play(b,parse(seeds[x])) in frames
    assert play(c,parse(a[:i]))==play(e,parse(v[:j]))
    check(c,parse(a));check(e,parse(v))
    hits[z]=v
    sources.add(y)
external=set()
for name in ('bank','draw','free','paired','repair','reverse'):
    with (d/f'b-{name}/verified.tsv').open() as f:
        external.update(l.split()[0] for l in f if l.split()[0] in hits)
delta=hits.keys()-external-old
rows={int(l.split()[0]):i for i,l in enumerate((d/'stream/exact.tsv').read_text().splitlines())}
corners={bytes(map(int,l.split())):i for i,l in enumerate((d/'eight-g/combined-corners.in').read_text().splitlines()[16:11536])}
used=Counter()
with (d/'eight-g/union.bin').open('rb') as f:
    for z in hits:
        x=bytes.fromhex(z)
        r=rows[int(''.join(str((36,37,38,41).index(x[i])) for i in (*range(36,45),51,52,53)),4)]
        f.seek(r*1440)
        m=int.from_bytes(f.read(1440),'little')
        assert not m>>corners[x[:24]]&1
        used[r]+=1
        assert used[r]<11520-m.bit_count()
data=''.join(z+'\t'+hits[z]+'\n' for z in sorted(delta)).encode()
(w/'delta.tsv').write_bytes(data)
(w/'sources.tsv').write_text(''.join(f'{y}\t{mid[y][0]}\t{mid[y][1]}\t{mid[y][2]}\n' for y in sorted(sources)))
print(json.dumps(dict(total=len(hits),sources=len(sources),local=len(hits.keys()&old),external=len(external),delta=len(delta),bodies=len({x[48:] for x in delta}),lengths=Counter(len(hits[z]) for z in delta),sha=sha256(data).hexdigest())))
