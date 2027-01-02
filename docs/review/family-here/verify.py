"""Reconstruct all products and independently replay retained witnesses."""
from prepare import A,B,End,H,targets,step,rotations,moves,inv,solved,play,undo
from extend23 import check,rename
from model import frames
from collections import Counter
from pathlib import Path
import json,gzip,hashlib,time
def bfs(target,limit):
    states={solved:0};layer={solved}
    for d in range(1,limit+1):
        layer={step(x,p) for x in layer for p in moves}-states.keys()
        states.update((x,d) for x in layer)
    found={}
    for r in rotations:
        body=step(target,inv(r))[24:]
        for x,d in states.items():
            if x[24:]!=body:continue
            t=ids[step(x,r)[:24]]
            found[t]=min(found.get(t,999),d)
    return found
start=time.monotonic()
ends=End(A),End(B)
corners=sorted(step(solved,p)[:24] for p in ends[0].core)
ids={p:i for i,p in enumerate(corners)}
meta=json.loads((H/'results/global-checker-six-run-control.json').read_text())
refs=json.loads((H/'results/global-checker-five-run-join.json').read_text())
pis=json.loads((H/'center-fibers-audit/pi-two-body-witnesses.json').read_text())['targets']
summary=[]
print("Setup",time.monotonic()-start,flush=True)
for row,(name,target,cap) in enumerate(targets()):
    body=target[24:];seen=set();best={};tot=Counter()
    for line in Path(name+'.tsv').read_text().splitlines():
        side,frame,cost,*tokens=map(int,line.split())
        assert line not in seen;seen.add(line)
        assert cost<=cap
        order=ends[side],ends[1-side]
        pairs=list(zip(tokens[:6],tokens[6:]))
        path=sum((order[j%2].path(81*c+t) for j,(t,c) in enumerate(pairs)),[])
        assert len(path)==cost
        x=step(play(solved,path),rotations[frame])
        assert x[24:]==body
        ix=ids[x[:24]]
        if ix not in best or cost<best[ix][0]:
            best[ix]=(cost,rename(rotations[frame],undo(path)))
        if row<2:
            ref=meta["bodies"][row]['orders'][side]
            if ref['frame']==frame and ref['trits']==tokens[:6]:tot[side]+=1
    costs={k:v[0] for k,v in best.items()}
    info=dict(name=name,body=body.hex(),budget=cap,products=len(seen),
              distinct=len(best),cost_hist=dict(sorted(Counter(costs.values()).items())),
              holes=11520-len(best),le21=sum(c<=21 for c in costs.values()))
    if row<2:
        assert list(tot[i] for i in range(2))==[r['priced_products'] for r in meta["bodies"][row]['orders']]
        prior=gzip.decompress((H/f'results/global-checker-five-run-s{name}.tsv.gz').read_bytes())
        assert hashlib.sha256(prior).hexdigest()==refs['bodies'][row]['ledger_sha256']
        five={int(i):int(c) for i,c,*_ in (l.split() for l in prior.decode().splitlines()) if c!='-'}
        assert all(costs.get(k,99)<=v for k,v in five.items())
        info.update(five=len(five),new=len(best)-len(five),
                    pi_holes=[],pi_overlap=[])
        for p in pis:
            if str(p['slice'])!=name:continue
            ix=p['corner'];assert bytes.fromhex(p['state'])==corners[ix]+body
            w=[int(c,16) for c in p['word']]
            check(corners[ix]+body,w,cap)
            side=lambda x:int(x%8 in B)
            runs=1+sum(side(a)!=side(b) for a,b in zip(w,w[1:]))
            if runs<=6:assert costs[ix]<=len(w)
            info['pi_overlap' if ix in costs else 'pi_holes'].append([ix,runs])
    else:
        assert bfs(target,cap)==costs
        info.update(shallow_bfs=True)
    print(info, time.monotonic()-start,flush=True)
    rows=[]
    for ix in range(11520):
        if ix not in best:
            rows.append(f'{ix}\t-\n')
            continue
        cost,w=best[ix];assert cost==len(w)
        check(corners[ix]+body,w,cap)
        rows.append(f"{ix}\t{cost}\t{''.join(format(m,'x') for m in w)}\n")
    raw=''.join(rows).encode()
    Path('coverage-'+name+'.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    info.update(ledger_sha256=hashlib.sha256(raw).hexdigest(),dual_replayed=len(best));summary.append(info)
    print("Replayed",name,time.monotonic()-start,flush=True)
Path('six.json').write_text(json.dumps(summary,indent=2)+'\n')
