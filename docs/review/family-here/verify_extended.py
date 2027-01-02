"""Replay the seventh-run terminal singleton, retaining one word per corner."""
from prepare import A,B,End,H,targets,step,rotations,moves,inv,solved,play,undo
from extend23 import check,rename
from collections import Counter
from pathlib import Path
import json,gzip,hashlib,time
start=time.monotonic()
ends=End(A),End(B)
corners=sorted(step(solved,p)[:24] for p in ends[0].core)
ids={p:i for i,p in enumerate(corners)}
meta=json.loads(Path('six.json').read_text())
summary=[]
print("Setup",time.monotonic()-start,flush=True)
def sideof(m):return int(m%8 in B)
for row,(name,target,cap) in enumerate(list(targets())[:2]):
    body=target[24:]
    raw=gzip.decompress(Path('coverage-'+name+'.tsv.gz').read_bytes())
    assert hashlib.sha256(raw).hexdigest()==meta[row]['ledger_sha256']
    best={int(i):[int(m,16) for m in w[0]] for i,d,*w in (l.split() for l in raw.decode().splitlines()) if d!='-'}
    covered=set(best.keys())
    offers=Counter()
    for move in range(16):
        for line in Path(name+'x'+str(move)+'.tsv').read_text().splitlines():
            side,frame,cost,*tokens=map(int,line.split())
            assert side==sideof(move) and cost<cap
            order=ends[side],ends[1-side]
            pairs=list(zip(tokens[:6],tokens[6:]))
            path=sum((order[j%2].path(81*c+t) for j,(t,c) in enumerate(pairs)),[])
            assert len(path)==cost
            x=step(step(play(solved,path),rotations[frame]),moves[move])
            assert x[24:]==body
            ix=ids[x[:24]];offers[ix]+=1
            if ix not in best or cost+1<len(best[ix]):
                best[ix]=[move^8]+rename(rotations[frame],undo(path))
    new=set(best)-covered
    info=dict(name=name,body=body.hex(),budget=cap,extension_products=sum(offers.values()),
              extension_distinct=len(offers),six_plus_extension=len(best),new23=len(new),
              cost_hist=dict(sorted(Counter(map(len,best.values())).items())),
              holes=11520-len(best),le21=sum(len(w)<=21 for w in best.values()))
    rows=[]
    for ix in range(11520):
        if ix not in best:
            rows.append(f'{ix}\t-\n')
            continue
        w=best[ix]
        check(corners[ix]+body,w,cap)
        runs=1+sum(sideof(x)!=sideof(y) for x,y in zip(w,w[1:]))
        if ix in new:assert runs==7
        elif ix not in offers:assert runs<=6
        assert runs<=7
        rows.append(f"{ix}\t{len(w)}\t{''.join(format(m,'x') for m in w)}\n")
    raw=''.join(rows).encode()
    Path('extension-'+name+'.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    info.update(ledger_sha256=hashlib.sha256(raw).hexdigest(),dual_replayed=len(best),example=rows[min(new)].strip())
    summary.append(info)
    print(info,time.monotonic()-start,flush=True)
Path('extended.json').write_text(json.dumps(summary,indent=2)+'\n')
