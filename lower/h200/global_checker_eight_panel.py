"""Evaluate a single directed eighth-opening slice against the frozen residual."""
from global_checker_complete3 import *
from global_checker_panel_gaps import keys
from collections import Counter
source=Path(sys.argv[1])
with gzip.open(folder/'four/splice-left.txt.gz','rt') as f:
    left={bytes.fromhex(l) for l in f}
require(len(left)==6481,'prior')
begin=perf_counter()
rev='--inverse' in sys.argv
starts=None
if rev:
    from global_checker_four_panel import mappings
    trans=mappings()
    starts={j:[mul(inv(c),mul(solved[:24]+key,inv(p))) for key in keys] for j,(p,c) in trans.items()}
    for l in source.read_text().splitlines():
        _,j,n,raw=l.split()
        p,c=trans[int(j)]
        w=[int(a,16) for a in raw]
        x=mul(c,mul(play(solved,undo(w)),p))
        require(all(x[k]==body(False)[k] for k in list(range(24,36))+list(sites)),'inverse projection')
        require(play(x,rename(p,w)) in frames,'inverse mapping')
with TemporaryDirectory() as tmp:
    exe=tmp+'/panel'
    subprocess.run(['c++','-O3','-std=c++17','global_checker_complete3.cpp','-o',exe],check=True)
    result,jobs=trial(exe,rev,source,[body(True)]*9 if rev else [body(False)]+[solved[:24]+k for k in keys],starts)
print(result.stderr)
out={}
for line in result.stdout.splitlines():
    i,k,h=line.split()
    if not int(i):continue
    j,p=jobs[int(k)]
    w=p+[int(a,16) for a in h]
    if rev:
        a,c=trans[j]
        x=mul(c,mul(play(solved,undo(w)),a))
        v=rename(a,w)
    else:
        x=play(frames[j],w)
        v=undo(w)
    require(len(w)<=23 and x[24:]==keys[int(i)-1],'site replay')
    if x in left:
        if x not in out or (len(v),v)<(len(out[x]),out[x]):out[x]=v
for x,v in out.items():check(x,v)
print('new',len(out),'per body',[sum(x[24:]==k for x in out) for k in keys],Counter(map(len,out.values())),perf_counter()-begin)
Path(sys.argv[2]).write_text(''.join(x.hex()+'\t'+''.join(format(a,'x') for a in out[x])+'\n' for x in sorted(out)))
