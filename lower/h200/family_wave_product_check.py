"""Independent full-state replay of the corner gate and its surviving bodies."""
from pathlib import Path
import argparse,json
from hashlib import sha256
from time import perf_counter
from model import frames, solved, moves, step, play, require, allow, undo
from run import parse
from extend23 import check

def shape(x):
    seen={}
    return bytes(seen.setdefault(c,len(seen)) for c in x[36:])

def audit(folder,index):
    line=(folder/'inputs').read_text().splitlines()[index].split()
    root,mid=[solved[:24]+bytes.fromhex(line[j]) for j in [0,2]]
    rs,ms=shape(root),shape(mid)
    need=[solved[:24],step(solved,moves[0])[:24]]
    start=perf_counter()
    banks=[{},{}]
    selected=[set(),set()]
    count=0
    receipts=set()
    digest=sha256()
    with (folder/'picks').open('rb') as f:
        for raw in f:
            digest.update(raw)
            c,p,s,k,hexstate=raw.decode().split()
            x=bytes.fromhex(hexstate);c=int(c)
            u,v=parse(p),parse(s)
            require((p,s) not in receipts,'duplicate')
            receipts.add((p,s))
            require(c in (0,1) and x[:24]==need[c] and shape(x)==rs,'root')
            require(all(x[root.index(j)]==j for j in (36,37)),'orientation')
            require(len(u)==14 and len(v)<=9 and all(allow[16*i+j] for w in [u,v]
                    for i,j in zip(w,w[1:])),'split')
            require(check(x,u+v)==frames[int(k)] and shape(play(x,u))==ms,'replay')
            banks[c].setdefault(x[24:],raw)
            if p[:2]==line[1][:2]:selected[c].add(x[24:])
            count+=1
    common=sorted(banks[0].keys()&banks[1].keys())
    (folder/'survivors').write_text(''.join(b.hex()+'\n' for b in common))
    (folder/'control.tsv').write_bytes(b''.join(bank[b] for b in common for bank in banks))
    result=dict(index=index,paths=count,picks_sha256=digest.hexdigest(),
                counts=[len(s) for s in banks],both=len(common),
                reference_counts=[len(s) for s in selected],
                reference_both=len(selected[0]&selected[1]),seconds=perf_counter()-start)
    (folder/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('index',type=int)
    a=p.parse_args()
    audit(a.folder,a.index)
