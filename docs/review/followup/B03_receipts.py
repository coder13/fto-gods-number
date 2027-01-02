"""Read-only B03 mass audit. Checks receipts, not the native equality tests."""
from pathlib import Path
import hashlib,sys,json,gzip,itertools
h=Path(__file__).resolve().parent
b=Path(sys.argv[1]).resolve()
d=b/'decision'
def sha(raw):return hashlib.sha256(raw).hexdigest()
target=(h/'B03.tsv').read_bytes()
assert target==(b/'cases/B03.tsv').read_bytes()
n=416888
layers=[1,1,6,56,726,9341,120276,1545965,19855181]
# Enumerate axis-normal continuation counts directly, forbidding out-of-order
# pairs and repetitions. The axis representatives 0..3 are arbitrary here.
def normal(k):
    return sum(all(u%8!=v%8 and (u%8<4 or u%8-4!=v%8) for u,v in zip(w,w[1:]))
               for w in itertools.product(range(16),repeat=k))
left=48*sum(layers)*(1+normal(2))
right=sum(layers)*(1+normal(3))
assert (left,right)==(216004539696,57898346017)
plan=json.loads((d/'plan.json').read_text())
seen=bytearray(n)
L=R=lv=rv=multi=empty=0
candidates=set()
folders=sorted((d/'03').glob('shard-??'))
for i,f in enumerate(folders):
    assert f.name=='shard-%02d'%i
    m=json.loads((f/'receipt.json').read_text())
    assert m['exit']==0 and m['group']=='03' and m['model']==plan['model']
    assert m['cases']['B03.tsv']==sha(target)
    assert len(m['candidate'])==64
    candidates.add(m['candidate'])
    assert m['config'][:5]==[8,2,3,8,'normal']
    a,count,stride,mask=m['config'][5:]
    assert (a,count)==(i*26055+min(i,8),26055+(i<8)) and stride==1 and mask&1
    for k,digest in m['source'].items():
        assert sha(((b.parent if k.startswith('boundary-b/') else b.parent.parent)/k).read_bytes())==digest,k
    log=(f/'run.log').read_bytes()
    assert sha(log)==m['files']['run.log'] and (f/'run.err').stat().st_size==0
    lines=log.decode().splitlines()
    assert lines[0]=='config '+' '.join(map(str,m['config']))
    assert lines[1].startswith('setup 48 ')
    assert [int(s.split()[2]) for s in lines if s.startswith('layer ')]==layers
    assert list(map(int,next(s for s in lines if s.startswith('totals ')).split()[1:4]))==[n,left,right]
    if any(s.startswith('meet 0 ') for s in lines):sys.exit('B03 meet reported. Verify its word instead.')
    last=lines[-1].split()
    assert last[0]=='finish' and int(last[1])&1 and int(last[2])==count
    raw=gzip.decompress((f/'buckets.tsv.gz').read_bytes())
    assert sha(raw)==m['files']['buckets.tsv']
    vl=vr=0
    for row in raw.splitlines():
        j,k,l,r,s,t=map(int,row.split())
        vl+=s;vr+=t
        if k!=0:continue
        assert a<=j<a+count and not seen[j] and min(l,r,s,t)>=0
        seen[j]=1
        if not l*r:
            assert s==t==0
            empty+=1
        else:
            assert s==l and t>=r and t%r==0
            multi+=t>r
        L+=l;R+=r;lv+=s;rv+=t
    assert (vl,vr)==tuple(map(int,last[3:5]))
    assert all(seen[a:a+count])
assert len(candidates)==1
print('B03',sha(target),'candidate',next(iter(candidates)))
print('shards',len(folders),'buckets',sum(seen),'empty',empty,'multiple right passes',multi)
print('declared left/right',L,R,'visits',lv,rv)
if len(folders)!=16:sys.exit('Partial only. No decision.')
assert all(seen) and (L,R)==(left,right)
print('PASS all bucket receipts and both independent arrival masses. Exclusion conditional on native search.')
