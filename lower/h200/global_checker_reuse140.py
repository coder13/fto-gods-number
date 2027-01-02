"""Count exact terminal keys per fixed prefix depth, expanding only body ties."""
from global_checker_repair_audit import targets,folder,require,Path
from model import moves,allow,identity,step
from collections import defaultdict,Counter
from time import perf_counter
import json
def run():
    d=folder/'dense15/repair7'
    xs=targets(d/'left140.tsv')
    groups=defaultdict(list)
    for x in sorted(xs):groups[x[24:]].append(x[:24])
    require(len(xs)==140 and len(groups)==6 and len({k[:12] for k in groups})==1,'domain')
    layer=[(identity,-1)]
    report=[]
    for n in range(5):
        start=perf_counter()
        edges=defaultdict(list)
        for p,m in layer:edges[p[24:36]].append(p)
        counts=Counter()
        for ps in edges.values():
            bodies=defaultdict(list)
            for p in ps:
                for b,cs in groups.items():
                    bodies[step(bytes(36)+b[12:],p[36:])].append((p[:24],cs))
            counts['bodies']+=len(bodies)
            for v in bodies.values():
                if len(v)==1:
                    counts['full']+=len(v[0][1])
                    continue
                counts['tied_bodies']+=1
                counts['full']+=len({step(c,p) for p,cs in v for c in cs})
        row=dict(depth=n,prefixes=len(layer),edges=len(edges),queries=len(layer)*len(xs),**counts)
        if n<=2:
            states={step(x,p) for x in xs for p,m in layer}
            require(len(states)==row['full'] and len({x[24:] for x in states})==row['bodies'],'brute')
        print(row,perf_counter()-start)
        report.append(row)
        if n<4:layer=[(step(p,q),i) for p,m in layer for i,q in enumerate(moves) if m<0 or allow[m*16+i]]
    (d/'reuse.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':run()
