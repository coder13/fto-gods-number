"""Transport each requested target to the start of an inverse projected route."""
from global_checker_complete3 import *
from global_checker_panel_gaps import keys,seen
begin=perf_counter()
seven='--seven' in sys.argv
if seven:
    with gzip.open(folder/'reciprocal6.tsv.gz','rt') as f:
        for l in f:
            raw,path=l.split()
            x=bytes.fromhex(raw)
            check(x,[int(m,16) for m in path])
            require(x[:24] not in seen[x[24:]],'duplicate')
            seen[x[24:]].add(x[:24])
    require(sum(map(len,seen.values()))==75006,'prior')
source=folder/('seven/inverse.tsv' if seven else 'inverse-projected.tsv')
trans={}
starts={}
for _,j,_,raw in map(str.split,source.read_text().splitlines()):
    j=int(j)
    z=play(solved,undo([int(c,16) for c in raw]))
    if j not in trans:
        (p,c),=[(p,c) for p,c in align(z[24:36]+frames[j][36:]) if p[36] not in sites]
        trans[j]=p,c
        starts[j]=[mul(inv(c),mul(solved[:24]+key,inv(p))) for key in keys]
        require(all(mul(t,bytes(sites))==mul(frames[j],bytes(sites)) for t in starts[j]),'inactive')
    p,c=trans[j]
    require(all(c[z[p[i]]]==body(False)[i] for i in range(24,36)),'edge')
with TemporaryDirectory() as tmp:
    exe=tmp+'/inverse'
    subprocess.run(['c++','-O3','-std=c++17','global_checker_complete3.cpp','-o',exe],check=True)
    result,jobs=trial(exe,True,source,[body(True)]*9,starts)
print(result.stderr)
rows=[{} for _ in range(9)]
for l in result.stdout.splitlines():
    i,k,h=l.split()
    i=int(i)
    j,pre=jobs[int(k)]
    p,c=trans[j]
    w=pre+[int(a,16) for a in h]
    x=mul(c,mul(play(solved,undo(w)),p))
    require(x[24:]==(keys[i-1] if i else body(False)[24:]) and len(w)<=23,'target')
    v=rename(p,w)
    if x not in rows[i] or len(v)<len(rows[i][x]):rows[i][x]=v
print('control',len(rows[0]))
require(len(rows[0])==(6427 if seven else 1570),'control')
out={}
for i,r in enumerate(rows):
    for x,w in r.items():check(x,w)
    if i:
        fresh={x:w for x,w in r.items() if x[:24] not in seen[keys[i-1]]}
        print(i,len(r),len(fresh))
        out.update(fresh)
Path(sys.argv[1]).write_text(''.join(x.hex()+'\t'+''.join(format(m,'x') for m in out[x])+'\n' for x in sorted(out)))
print('new',len(out),'seconds',perf_counter()-begin)
