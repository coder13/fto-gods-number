"""Matched prefix probes on the frozen 120 against recorded solution suffixes."""
from global_checker_inverse_audit import audit,read,folder,check,require
from model import moves,identity,step,allow,play
from time import perf_counter
from operator import itemgetter
from collections import defaultdict
from pathlib import Path
import json,sys
def run(dst):
    begin=perf_counter()
    known,gaps=audit()
    d=folder/'dense15'
    for name in ('added.tsv.gz','body3/direct3.tsv','repair7/added.tsv','repair1/p1/hits.tsv','repair1/p2/hits.tsv','repair1/p3/hits.tsv','repair1/refill.tsv'):
        for x,w in read(d/name):
            require(x in gaps,'duplicate')
            check(x,[int(a,16) for a in w])
            gaps.remove(x)
            known[x]=w
    require(gaps=={bytes.fromhex(l.split()[1]) for l in (d/'repair1/left120.tsv').read_text().splitlines()},'snapshot')
    loaded=perf_counter()
    groups=defaultdict(list)
    for x in sorted(gaps):groups[x[24:]].append(x)
    controls=set()
    layer=[(identity,b'')]
    for _ in range(4):
        layer=[(step(p,q),w+bytes([i])) for p,w in layer for i,q in enumerate(moves) if not w or allow[16*w[-1]+i]]
    heads={w for p,w in layer}
    index=defaultdict(dict)
    for x,raw in sorted(known.items()):
        w=bytes(int(a,16) for a in raw)
        y=play(x,w[:4])
        index[y[24:]].setdefault(y[:24],w[4:])
        if x[24:] in groups and w[:4] in heads and len(groups[x[24:]])<sum(1 for g in gaps if g[24:]==x[24:])+2:
            controls.add(x)
            groups[x[24:]].append(x)
    require(len(controls)==10,'controls')
    prepared=perf_counter()
    def scan(shared):
        t=perf_counter()
        queries=0
        corners=0
        hits={}
        for p,w in layer:
            body=itemgetter(*p[24:])
            corner=itemgetter(*p[:24])
            for xs in groups.values():
                if shared:
                    table=index.get(bytes(body(xs[0])))
                    queries+=1
                    if table is None:continue
                for x in xs:
                    if not shared:
                        table=index.get(bytes(body(x)))
                        queries+=1
                        if table is None:continue
                    corners+=1
                    tail=table.get(bytes(corner(x)))
                    if tail is not None:hits.setdefault(x,w+tail)
        return hits,[shared,queries,corners,perf_counter()-t]
    stats=[]
    ref=None
    for shared in (False,True,True,False):
        result,s=scan(shared)
        if ref is None:ref=result
        require(ref==result and controls<=result.keys(),'divergence')
        stats.append(s)
        print(s,flush=True)
    for x,w in ref.items():check(x,list(w))
    dst.mkdir(exist_ok=False)
    (dst/'new.tsv').write_text(''.join(x.hex()+'\t'+''.join(format(i,'x') for i in ref[x])+'\n' for x in sorted(ref.keys()-controls)))
    report=dict(load=loaded-begin,setup=prepared-loaded,seconds=perf_counter()-begin,controls=len(controls),fresh=len(ref)-len(controls),rows=len(known),bodies=len(index),distinct=sum(map(len,index.values())),runs=stats)
    print(report)
    (dst/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))
