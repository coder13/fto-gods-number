"""Join generated keys with frozen stage-10 eligibility."""
import sys,struct,hashlib
from pathlib import Path
from collections import Counter
def run(folder,path):
    data=(folder/'eligible.bin').read_bytes()
    if hashlib.sha256(data).hexdigest()!='e37223024b37c64eb7d319b36e371a15b7159d762b532952623f73f8bad75605':raise ValueError('eligible')
    it=iter(struct.iter_unpack('<i',data))
    eligible={(j,next(it)[0]) for j,stage,_,_,n,*_ in (map(int,l.split()) for l in (folder/'results10.tsv').read_text().splitlines()) if stage==10 for _ in range(n)}
    prior={(int(i),int(t)) for i,t in (l.split() for l in (folder/'ordinary.cert').read_text().splitlines()) if len(t)<9}
    if not (len(eligible)==210101 and len(prior)==36472 and prior<eligible):raise ValueError('inventory')
    keys={}
    lines=path.read_text().splitlines()
    for l in lines:
        j,x,closed,f,w,*_=l.split()
        key=int(j),int(x)
        keys.setdefault(key,[int(closed),[]])[1].append(len(w))
    late={(int(i),int(t)) for i,t in (l.split() for l in (folder/'late.cert').read_text().splitlines()) if len(t)<9}
    intake=set()
    with (folder/'intake.tsv').open() as f:
        for l in f:
            j,x,_=l.split(maxsplit=2)
            k=int(j),int(x)
            if k in keys:intake.add(k)
    print('late complete',len(late),'intake overlap',len(intake),'late overlap',len(late & keys.keys()),'late duplicate closures',sum(keys[k][0] for k in keys.keys() & late))
    remaining=Counter(k[0] for k in keys.keys()-late-prior if keys[k][0])
    if len(sys.argv)>3:
        with Path(sys.argv[3]).open('w') as out:
            for l in lines:
                j,x,closed,*_=l.split()
                k=int(j),int(x)
                if closed=='1' and k not in prior|late:print(l,file=out)
    print('increment',sum(remaining.values()),'draws',len(remaining),'top two',remaining.most_common(2),'without 41/42',sum(remaining.values())-remaining[41]-remaining[42])
    for label,sel in [('closed',prior),('incomplete',eligible-prior),('outside',keys.keys()-eligible)]:
        rows=[(c,d) for k,(c,d) in keys.items() if k in sel]
        print(label,len(rows),sum(c for c,d in rows),sum(len(d) for c,d in rows),Counter(min(d) for c,d in rows))
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
