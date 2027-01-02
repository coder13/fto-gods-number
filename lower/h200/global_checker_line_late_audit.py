"""Independent explicit hole replay for nonuniform and late multi-head blocks."""
from global_checker_line_tile import *
from pathlib import Path
cases=json.loads(Path('results/global-checker-line-late.json').read_text())['cases']
tails={n:[h.path(i) for i,d in enumerate(h.depth) if d>23-n] for n in (13,14)}
total=Counter()
for row in cases:
    before=total['missed']
    w=row['w']
    grouped=defaultdict(list)
    for i,c in enumerate(h.core):
        x=play(mul(solved,c),w)
        z=mul(x,inverse(h.core[h.visible[x[:24]]]))
        grouped[bytes(active(z))].append(i)
    counts=Counter()
    for ids in grouped.values():
        if len(ids)<2:continue
        for t in range(81):
            a,b,*rest=sorted((h.depth[i*81+t]+4,i) for i in ids)
            if a[0]<=12 or b[0]<=13:continue
            sources=[]
            for n,i in [a,b]+rest:
                p=h.path(i*81+t)+w
                x=play(solved,p)
                assert len(p)==n
                sources.append((x,p))
            anchor=sources[0][0]
            left=0
            for tail in tails[a[0]]:
                y=play(anchor,tail)
                goal=h.core[h.visible[y[:24]]]
                for x,p in sources[1:]:
                    g=h.core[h.visible[x[:24]]]
                    c=h.corner[mul(inverse(g),goal)[:24]]
                    e=next(i for i,t0 in enumerate(h.trit)
                                  if mul(x,t0)[24:36]==y[24:36])
                    idx=c*81+e
                    suffix=h.path(idx)
                    assert play(x,suffix)==y
                    if len(p)+len(suffix)<=23:
                        if total['positive']%64==0:
                            assert check(y,undo(p+suffix))==solved
                            total['dual']+=1
                        total['positive']+=1
                        break
                else:left+=1
            counts[('partial' if left else 'filled')+str(a[0])+str(b[0])]+=1
            total['missed']+=left
            total['groups']+=1
    assert counts=={k:v for k,v in row['counts'].items() if k.startswith(('filled','partial')) and k!='filled1313'}
    assert (sum(len(tails[int(k[6:])])*v if k!='single15' else 168765*v for k,v in row['counts'].items() if k.startswith('single')) + total['missed']-before ==row['missing'])
print(json.dumps(dict(counts=total,seconds=perf_counter()-start),indent=2))
