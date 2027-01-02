"""Validate two-turn experiments. Credit only replayed 23-or-shorter witnesses."""
from setup import *
from pathlib import Path
from collections import Counter
from extend23 import check,rename
from model import frames
import gzip,hashlib
base=Path('../family-here')
def decode(w):return [int(c,16) for c in w]
def code(w):return ''.join(format(m,'x') for m in w)
def stage(s):
    return {int(i):decode(w[0]) for i,d,*w in (ln.split() for ln in gzip.decompress((base/f'extension-{s}.tsv.gz').read_bytes()).decode().splitlines()) if d!='-'}
if __name__=='__main__':
    start=time.monotonic()
    e=End(A),End(B)
    cs=sorted(step(solved,p)[:24] for p in e[0].core)
    ids={c:i for i,c in enumerate(cs)}
    res=[]
    for s,target,cap in list(targets())[:2]:
        best=stage(s);prev=set(best)
        offers=Counter();added={};byexit=[]
        for job,(name,_,_,w,side) in enumerate(jobs()):
            if s!=name or len(w)!=2: continue
            n=len(best)
            for line in Path(f'{job}.tsv').read_text().splitlines():
                which,fr,d,*t=map(int,line.split())
                assert d<=21 and which==side and len(t)==12
                seq=sum((e[(side+j)%2].path(c*81+a) for j,(a,c) in enumerate(zip(t[:6],t[6:]))),[])
                assert len(seq)==d
                x=play(step(play(solved,seq),rotations[fr]),w)
                assert x[24:]==target[24:]
                i=ids[x[:24]];offers[i]+=1
                if i not in best or len(best[i])>2+d:
                    best[i]=list(undo(w))+rename(rotations[fr],undo(seq))
                    assert play(x,best[i]) in frames
                    if i not in prev:added[i]=code(w)
            byexit.append((code(w),len(best)-n))
        assert len(byexit)==208
        holes=sorted(set(ids.values())-set(best))
        repairs={}
        for p in sorted(base.glob('repair-*.jsonl')):
            for r in map(json.loads,p.read_text().splitlines()):
                if r['name']==s and r.get('word'):
                    i=r['index'];assert i not in prev and cs[i]+target[24:]==bytes.fromhex(r['state'])
                    repairs[i]=decode(r['word'])
        cross=set(repairs)&set(added)
        stats=dict(slice=s,body=target[24:].hex(),prior=len(prev),doublet_products=sum(offers.values()),doublet_distinct=len(offers),new=len(added),holes_after_doublets=holes,le21=sum(len(w)<=21 for w in best.values()),direct_repair=len(repairs),overlap=len(cross),direct_only=sorted(set(repairs)-cross),doublet_only=sorted(set(added)-cross),opening_counts=byexit)
        for k,v in repairs.items():
            if k not in best or len(v)<len(best[k]):best[k]=v
        lines=[]
        def runs(w):return 1+sum((a%8 in A)!=(b%8 in A) for a,b in zip(w,w[1:]))
        for i in range(11520):
            x=cs[i]+target[24:]
            if i not in best: lines.append(f'{i}\t{x.hex()}\t-\n');continue
            w=best[i]
            assert len(w)<=cap and play(x,w) in frames
            check(x,w,cap)
            lines.append(f'{i}\t{x.hex()}\t{code(w)}\n')
        raw=''.join(lines).encode()
        Path(f'final-{s}.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
        stats.update(verified=len(best),lengths=dict(sorted(Counter(map(len,best.values())).items())),runs=dict(sorted(Counter(map(runs,best.values())).items())),unresolved=sorted(set(ids.values())-set(best)),sha256=hashlib.sha256(raw).hexdigest())
        res.append(stats)
        print({k:v for k,v in stats.items() if k!='opening_counts'},time.monotonic()-start,flush=True)
    Path('summary.json').write_text(json.dumps(res,indent=2)+'\n')
