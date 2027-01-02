"""Recover full six-run words from the older 48-body manifest. Retain shortest per corner."""
from panel import *
from extend23 import rename,check
from audit_rows import native_end,corners
from collections import Counter,defaultdict
from hashlib import sha256
import gzip
start=time.monotonic()
src=H/'center-fibers-audit'
manifest=src/'four-run-body-panel-manifest.json'
prev=json.loads((src/'four-run-body-panel.json').read_text())
assert sha256(manifest.read_bytes()).hexdigest()==prev['manifest_sha256']
prior=defaultdict(dict)
for l in gzip.open(src/'four-run-body-panel.tsv.gz','rt'):
    a,b,c,d,w=l.split();prior[a+'/'+b][int(c)]=int(d)
assert sum(map(len,prior.values()))==3998
ends=End(A),End(B)
cc=sorted(corners())
ids={v:k for k,v in enumerate(cc)}
rows=[];raw=bytearray()
for k,(name,x,cap,_,_) in enumerate(panel()):
    best={}; n=0
    for line in open(str(k)+'.tsv'):
        s,f,d,*t=map(int,line.split())
        assert s in (0,1) and d<=cap and len(t)==12
        seq=sum((ends[(s+j)%2].path(81*c+a) for j,(a,c) in enumerate(zip(t[:6],t[6:]))),[])
        y=step(native_end(solved,seq),rotations[f])
        assert y[24:]==x[24:] and len(seq)==d
        i=ids[y[:24]];n+=1
        if i not in best or len(best[i])>d:best[i]=rename(rotations[f],undo(seq))
    assert all(len(best[i])<=d for i,d in prior[name].items())
    if k in (13,47):
        ref={int(i):int(d) for i,d,*_ in (l.split() for l in gzip.open('../family-here/coverage-'+name.split('/')[0]+'.tsv.gz','rt')) if d!='-'}
        assert ref=={i:len(w) for i,w in best.items()}
    for i,w in sorted(best.items()):
        check(cc[i]+x[24:],w,cap)
        raw.extend((f"{name}\t{i}\t"+''.join(format(m,'x') for m in w)+'\n').encode())
    result=dict(body=name,products=n,le21=sum(len(w)<=21 for w in best.values()),le22=sum(len(w)<=22 for w in best.values()),le23=len(best),old4=len(prior[name]))
    print(result,round(time.monotonic()-start,3),flush=True)
    rows.append(result)
Path('witnesses.tsv.gz').write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
summary=dict(manifest=prev['manifest_sha256'],ledger=sha256(raw).hexdigest(),seconds=time.monotonic()-start,population=len(rows)*11520,
             totals={key:sum(r[key] for r in rows) for key in ('le21','le22','le23','old4','products')},rows=rows)
Path('summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary['totals'])
