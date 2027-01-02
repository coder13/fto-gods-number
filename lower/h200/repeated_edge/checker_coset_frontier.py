"""Bound one-checkerboard coverage using exact shallow labelled coset shells."""
import argparse,collections,json,subprocess,tempfile,time
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import identity,moves,allow,step,require
from global_checker_route import B
from family_wave_mixed_incidence_verify import components,mul,inv

def normal_ending(depth):
    # Number of normal words by final face, including turn direction.
    layer={m:1 for m in range(16)};out=[[0]*8,[2]*8]
    for d in range(2,depth+1):
        nxt=collections.Counter()
        for m,n in layer.items():
            for q in range(16):
                if allow[16*m+q]:nxt[q]+=n
        layer=nxt
        out.append([sum(n for m,n in layer.items() if m%8==f) for f in range(8)])
    return out

def bounds(hist,max_depth):
    shell=[1]+[sum(row.values()) for row in hist[1:]]
    endings=normal_ending(max_depth)
    exact_bounds=[1]
    choices=[0]
    for d in range(1,max_depth+1):
        if d<len(shell):
            exact_bounds.append(shell[d]);choices.append(d);continue
        # Choose a shortlex-minimal shortest path to the target coset.
        # Its suffix q can be replaced by any shortest representative of
        # qH. If its adjacent extension ends in g, an inward f with g=f
        # combines, and a commuting f<g swaps to a lex smaller path.
        candidates=[]
        for r in range(1,len(shell)):
            n=sum(count*sum(v for g,v in enumerate(endings[d-r])
                            if all(not (int(mask)>>f&1) or allow[16*g+f]
                                   for f in range(8)))
                  for mask,count in hist[r].items())
            candidates.append((n,r))
        n,r=min(candidates)
        exact_bounds.append(n);choices.append(r)
    return shell,exact_bounds,choices

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('--depth',type=int,default=7)
    p.add_argument('--cap',type=int,default=1500000);p.add_argument('--bound-depth',type=int,default=15)
    a=p.parse_args();assert not a.output.exists() and 1<=a.depth<=9 and a.cap>0 and a.bound_depth>=a.depth
    start=time.perf_counter();core,trit=components(B)
    require(all(allow[16*g+f]==allow[16*(g+8)+f]==allow[16*g+f+8]==allow[16*(g+8)+f+8]
                for g in range(8) for f in range(8)), 'face-only boundary grammar')
    require(len(core)==11520 and len(trit)==81,'factor sizes')
    require(all(t[:24]==identity[:24] for t in trit),'edge factor corners')
    require(all(t[24:36]==identity[24:36] for t in core),'core edges')
    # Independently validate the factor product and closure in components().
    # Small direct canonical control, using full-site right multiplication.
    ci={c[:24]:inv(c) for c in core}
    def canonical(x):
        q=mul(x,ci[x[:24]])
        return min((mul(q,t) for t in trit),key=lambda p:p[24:36])
    import random
    rng=random.Random(718)
    for _ in range(50):
        x=identity
        for _ in range(5):x=mul(rng.choice(moves),x)
        h=mul(rng.choice(core),rng.choice(trit))
        require(canonical(x)==canonical(mul(x,h)),'coset invariance')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);(d/'data').write_bytes(b''.join(list(moves)+list(core)+list(trit)))
        subprocess.run(['c++','-O3','-std=c++17',str(Path(__file__).with_suffix('.cpp')),
                        '-o',str(d/'bfs')],check=True)
        data=json.loads(subprocess.check_output([d/'bfs',d/'data',str(a.depth),str(a.cap)],text=True))
    hist=data['inward_mask_histogram'];shell,upper,choices=bounds(hist,a.bound_depth)
    n=31408133379194880000000
    rows=[]
    for d in range(13,a.bound_depth+1):
        cosets=sum(upper[:d+1]);mass=2*933120*cosets
        rows.append(dict(depth=d,cosets_upper=str(cosets),both_sides_upper=str(mass),
                         census_fraction=mass/n))
    result=dict(**data,exact_shells=shell,exact_distance_upper=list(map(str,upper)),
        shell_choice=choices,bounds=rows,seconds=time.perf_counter()-start,
        scope='Labelled pH cosets, left multiplication BFS; all shortest inward faces and shortlex boundary pruning. '
              'Unlimited single-checkerboard suffix, both sides, ignores overlaps and colour stabilizers. '
              'Native computation; no global coverage credit.')
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
