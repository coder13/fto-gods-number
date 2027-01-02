"""Recheck the eight-turn screen and subtract named prior receipts."""
from pathlib import Path
from model import play,undo,frames
from extend23 import check
from collections import Counter
import gzip,sys,json
from hashlib import sha256
p=Path('results/global-reverse3/dense15/projected-refill')
d=Path(sys.argv[1])
seeds=dict(map(str.split,gzip.open(p.parent/'recover6722/verified.tsv.gz','rt')))
old=dict(map(str.split,(p/'union.tsv').read_text().splitlines()))
hits={}
def parse(s):return [int(c,16) for c in s]
for z,v,x,i,j in map(str.split,(p/'eight.tsv').read_text().splitlines()):
    i,j=int(i),int(j)
    assert max(i,j)==8 and v[j:]==seeds[x][i:] and z not in hits
    y=play(bytes.fromhex(x),parse(seeds[x][:i]))
    assert play(y,undo(parse(v[:j])))==bytes.fromhex(z)
    check(bytes.fromhex(z),parse(v))
    hits[z]=v
prior=set()
for name in ('bank','draw','free','paired','repair','reverse'):
    with (d/f'b-{name}/verified.tsv').open() as f:
        prior.update(a.split()[0] for a in f if a.split()[0] in hits)
delta=hits.keys()-old.keys()-prior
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
(p/'delta8.tsv').write_bytes(data)
print(json.dumps(dict(total=len(hits),local_overlap=len(old.keys()&hits.keys()),external_overlap=len(prior),delta=len(delta),bodies=len({z[48:] for z in delta}),lengths=Counter(len(hits[z]) for z in delta),sha256=sha256(data).hexdigest())))
