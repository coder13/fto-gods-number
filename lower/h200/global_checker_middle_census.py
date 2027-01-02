"""Check sparse mask equivalence and marginal closures for a frozen inventory."""
from pathlib import Path
from array import array
from collections import Counter
import sys,json
from time import perf_counter
from hashlib import sha256
t=perf_counter()
d,w=map(Path,sys.argv[1:])
base=Path('results/global-reverse3/dense15/projected-refill')
e=d/'eight-g'
assert sys.byteorder=='little' and __debug__
offsets=array('I',(e/'offsets.u32').read_bytes())
holes=array('H',(e/'missing.u16').read_bytes())
assert len(offsets)==369601 and offsets[0]==0 and offsets[-1]==len(holes)==7766426
digest=sha256()
full=(1<<11520)-1
with (e/'union.bin').open('rb') as f:
    for i in range(369600):
        raw=f.read(1440)
        assert len(raw)==1440
        digest.update(raw)
        m=full^int.from_bytes(raw,'little')
        assert m.bit_count()==offsets[i+1]-offsets[i]
        prev=-1
        for c in holes[offsets[i]:offsets[i+1]]:
            assert prev<c<11520 and m>>c&1
            prev=c
    assert not f.read(1)
assert digest.hexdigest()=='1eec731fc5759d63921b589bfad312aac3c8d34a36b05eda9ff2cf50839518ed'
masked=perf_counter()
rows={int(l.split()[0]):i for i,l in enumerate((d/'stream/exact.tsv').read_text().splitlines())}
corners={bytes(map(int,l.split())):i for i,l in enumerate((e/'combined-corners.in').read_text().splitlines()[16:11536])}
assert len(rows)==369600 and len(corners)==11520
remaining=[offsets[i+1]-offsets[i] for i in range(369600)]
seen=set()
def add(files):
    before=len(seen);closed=0;used=set()
    for path in files:
        for line in path.open():
            x=bytes.fromhex(line.split()[0])
            assert len(x)==60 and x[24:36]==bytes.fromhex('1e1b191c1a1f1d1822202123')
            assert x[45:51]+x[54:]==bytes([39]*3+[40]*3+[42]*3+[43]*3)
            r=rows[int(''.join(str((36,37,38,41).index(x[i])) for i in (*range(36,45),51,52,53)),4)]
            c=corners[x[:24]]
            assert c in holes[offsets[r]:offsets[r+1]]
            if (r,c) in seen:continue
            used.add(r);seen.add((r,c));remaining[r]-=1
            closed+=remaining[r]==0
    print(json.dumps(dict(gain=len(seen)-before,closed=closed,affected=len(used),min_remaining=min(remaining[r] for r in used),left=sum(remaining))))
add([d/f'b-{k}/verified.tsv' for k in ('bank','draw','free','paired','repair','reverse')])
add([base/k for k in ('union.tsv','eight.tsv','both8/both.tsv','middle/more.tsv')])
add([base/'middle/heads/union.tsv'])
add([w/'full.tsv'])
print(json.dumps(dict(mask_sec=masked-t,merge_sec=perf_counter()-masked,remaining_bodies=sum(x>0 for x in remaining),lengths=Counter(len(l.split()[1]) for l in (w/'delta.tsv').read_text().splitlines()))))
