"""Join verified paths across different bodies at equal intermediate bodies."""
import argparse,gzip,hashlib,json,time
from pathlib import Path
from operator import itemgetter
from corner_kernel_report import identity,moves,play,undo,check
from audit_rows import native_end
from model import frames,step
from quotient_audit import EdgeCanonical,key
from extend23 import rename

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--stride',type=int,default=123);p.add_argument('--offset',type=int,default=0)
    p.add_argument('--pair-limit',type=int,default=5000000);a=p.parse_args()
    assert 0<=a.offset<a.stride
    a.output.mkdir(parents=True,exist_ok=False);t=time.perf_counter()
    known=set();selected=[]
    with gzip.open(a.source,'rt') as f:
        for i,l in enumerate(f):
            x,w,*_=l.rstrip('\n').split('\t');x=bytes.fromhex(x);known.add(x)
            if i%a.stride==a.offset:selected.append((i,x,tuple(int(c,16) for c in w)))
    rows=[];groups={}
    for i,x,w in selected:
        f=native_end(x,w);assert f in frames and len(w)<=23
        u=tuple(undo(w));assert play(f,u)==x
        states=[f]
        for m in u:states.append(step(states[-1],moves[m]))
        perms=[identity]*(len(u)+1)
        for j in reversed(range(len(u))):perms[j]=step(moves[u[j]],perms[j+1])
        r=len(rows);rows.append((i,x,u,states,perms))
        for j,s in enumerate(states):
            pre,suf=groups.setdefault(s[24:],({},{}))
            old=pre.get(s[:24])
            if old is None or j<old[1]:pre[s[:24]]=(r,j)
            k=(perms[j][:24],x[24:]);old=suf.get(k)
            if old is None or len(u)-j<len(rows[old[0]][2])-old[1]:suf[k]=(r,j)
    setup=time.perf_counter()-t
    pairs=sum(len(p)*len(s) for p,s in groups.values() if len(p)>1 and len(s)>1)
    if pairs>a.pair_limit:raise RuntimeError(f'pair budget exceeded: {pairs}')
    can=EdgeCanonical();found={};eligible=0;raw=0
    for pre,suf in groups.values():
        if len(pre)<2 or len(suf)<2:continue
        for r,j in pre.values():
            _,_,u,states,_=rows[r]
            for q,l in suf.values():
                _,target,v,_,perms=rows[q]
                if j+len(v)-l>23:continue
                eligible+=1
                y=bytes(itemgetter(*perms[l][:24])(states[j]))+target[24:]
                if y in known:continue
                raw+=1
                k,g,_=key(can,y)
                if k in known:continue
                w=tuple(rename(can.can.group[g][0],undo(u[:j]+v[l:])))
                if k not in found or (len(w),w)<(len(found[k][0]),found[k][0]):
                    found[k]=(w,rows[r][0],j,rows[q][0],l,g)
    digest=hashlib.sha256()
    with gzip.GzipFile(filename=str(a.output/'witnesses.tsv.gz'),mode='wb',mtime=0) as f:
        for x,(w,r,j,q,l,g) in sorted(found.items()):
            check(x,w)
            line=(x.hex()+'\t'+''.join(f'{m:x}' for m in w)+f'\t{r}\t{j}\t{q}\t{l}\t{g}\n').encode()
            f.write(line);digest.update(line)
    report=dict(source_classes=len(known),selected=len(rows),stride=a.stride,offset=a.offset,
        groups=len(groups),cross_pairs=pairs,eligible_pairs=eligible,raw_non_source_hits=raw,
        new_vs_source=len(found),setup_s=setup,total_s=time.perf_counter()-t,
        witness_sha256=digest.hexdigest(),
        scope='Pooled intermediate-body joins, canonicalized and dual-replayed. Novelty relative only to supplied source classes.')
    (a.output/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
