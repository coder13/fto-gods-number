"""Certify a second tail by full edge and B-centre separation."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from operator import itemgetter
from global_checker_route import B, B_SITES
from model import identity,moves,play,step,solved

def audit(groups,k,trits,volume,counts):
    # All blocks use the same normalized edge k and solved corners.
    states=[solved[:24]+bytes(k)+c for c in groups[k]]
    sites=tuple(range(24,36))+B_SITES
    assert all({p[i] for i in sites}==set(sites) for p in moves)
    project=itemgetter(*sites)
    keys={project(step(s,t)) for s in states for t in trits}
    # Independent forward check. All edge and palette sites are invariant
    # as a set under each turn. Apply both two-turn paths in forward order
    # to the projected bank without using the inverse or relative action.
    rows=[[project(step(s,t)) for t in trits] for s in states]
    direct=[itemgetter(*(sites.index(m[j]) for j in sites)) for m in moves]
    def forward(w,x):
        return direct[w[1]](direct[w[0]](x))
    def edge(p):
        return min(bytes(t[i] for i in p[24:36]) for t in trits)
    @lru_cache(None)
    def keep(a,b):
        # Undo the primary tail after the alternate tail. If a collision
        # exists this relative action must return to the projected cluster.
        v=play(identity,b)
        r=step(play(identity,a),bytes(v.index(i) for i in identity))
        get=itemgetter(*(r[i] for i in sites))
        tests=[itemgetter(*(t[i] for i in (r[j] for j in sites))) for t in trits]
        retained=tuple(i for i,s in enumerate(states) if all(f(s) not in keys for f in tests))
        for s in states[::83]:
            for t,f in zip(trits,tests):
                assert f(s)==get(step(s,t))==project(step(step(s,t),r))
        primary={forward(b,x) for x in keys}
        assert retained==tuple(i for i,row in enumerate(rows)
                               if all(forward(a,x) not in primary for x in row))
        return retained
    choices=defaultdict(list)
    for a in product(range(16),repeat=2):
        if a[0]%8 not in B:choices[edge(play(identity,a))].append(a)
    # One BFS representative per coset. Replacing the first two moves
    # commutes with keeping the common suffix, which cancels in the test.
    seen={edge(identity)}; front=[((),identity)]
    routes=list(groups[k].values())
    delta=0
    via={edge(identity):set()}
    control={}
    for d in range(1,6):
        nxt=[]; successors={}
        for w,p in front:
            parent=edge(p)
            for i,m in enumerate(moves):
                q=step(p,m)
                # Canonicalize left trits by first occurrence.
                ren={}
                for x in q[24:36]:
                    if x in ren:continue
                    f=next(f for f in B if moves[f][x]!=x)
                    g=moves[f];y=min(x,g[x],g[g[x]])
                    ren[x],ren[g[x]],ren[g[g[x]]]=y,g[y],g[g[y]]
                key=bytes(ren[x] for x in q[24:36])
                if key not in seen:
                    seen.add(key);nxt.append((w+(i,),q))
                    successors[key]=set()
                if key in successors and d>2:
                    successors[key].update(via[parent])
        if d==2:
            for key in successors:
                if len(choices[key])==2:successors[key].add(min(choices[key]))
        via=successors
        front=nxt
        assert len(front)==counts[d] and all(edge(p) in seen for w,p in front[:4])
        if d<2:continue
        prefixes=Counter(w[:2] for w,p in front)
        gain=used=0; score={}
        for b in sorted(set(prefixes).union(*via.values())):
            n=prefixes[b]
            alts=[a for a in choices[edge(play(identity,b))] if a!=b]
            if not alts:continue
            gain1=max(sum(volume[routes[i]][d] for i in keep(a,b)) for a in alts)
            score[b]=gain1
            used+=n*(gain1>0)
            gain+=n*gain1
        control[d]=(used,gain,sum(bool(s) for s in via.values()),
                    sum(max((score[b] for b in s),default=0) for s in via.values()))
        delta+=gain
        print('paired depth',d,'keys',used,'gain',gain,'cumulative',delta)
    assert delta==172488229467 and keep.cache_info().misses==24
    print('relative tests',keep.cache_info())
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from subprocess import run
    # One seed per two-turn geodesic coset with a second shortest path.
    prior={edge(identity)} | {edge(m) for m in moves}
    seeds=[]
    for key,pair in choices.items():
        if key in prior or len(pair)==1: continue
        assert len(pair)==2
        b,a=sorted(pair)
        gain=[sum(volume[routes[i]][d] for i in keep(a,b)) for d in range(11)]
        seeds.append([16*b[0]+b[1]]+gain)
    assert len(seeds)==24
    data=[x-24 for p in moves for x in p[24:36]]+[x for row in seeds for x in row]
    from global_checker_tail_detours import prices
    extras=prices(states,trits,routes,volume)
    data.extend(x for row in extras for x in row)
    src=Path(__file__).with_name('global_checker_tail_dense.cpp')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'dense'
        run(['c++','-std=c++17','-O3',src,'-o',exe],check=True)
        r=run([exe,'paired','detours'],input=' '.join(map(str,data)),capture_output=True,text=True,check=True)
    assert r.stdout==src.with_suffix('.tsv').read_text()
    layers=Counter()
    for line in r.stdout.splitlines():
        d,_,n=map(int,line.split())
        layers[d]+=n
    primary=sum(layers[d]*sum(volume[t][d] for t in routes) for d in range(11))
    fixed=best=paired=0
    recovered=additional=0
    for line in r.stderr.splitlines():
        if line.startswith('extra '):
            d,n,v=map(int,line.split()[1:])
            recovered+=n
            additional+=v
            print(line)
            continue
        d,n,f,m,g=map(int,line.split())
        assert n<=m<=layers[d] and f<=g
        if d<=5:assert control[d]==(n,f,m,g)
        paired+=m
        fixed+=f
        best+=g
        if d==5:assert fixed==delta
        print('dense',d,n,f,m,g)
    assert (primary,primary+fixed,primary+best,paired)==(1016118772497,1374922122168,1491586355328,2471158)
    print('unpaired',sum(layers[d] for d in range(11))-paired)
    print('primary',primary,'lex paired',primary+fixed,'flex paired',primary+best)
    print('detour-only recovered',recovered,'still single',sum(layers[d] for d in range(11))-paired-recovered,
          'added',additional,'combined',primary+best+additional)
