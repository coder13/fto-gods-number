"""Meet cheap trits while retaining the expensive trits."""
from collections import Counter
from hashlib import sha256
from itertools import groupby, product
from math import prod
from pathlib import Path
from time import monotonic
import json
import sys
from extend23 import check
from global_checker_route import A, B, End
from global_checker_interleaved_fiber import mul, inv
from global_checker_guard_slice_seeds import S
from model import group_actions, identity, play, step, undo

ROOT=Path(__file__).resolve().parent
CAP=100_000

def main():
    start=monotonic()
    raw=Path(sys.argv[1]).read_bytes()
    manifest=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    palettes=[bytes.fromhex(o['representative']) for r in manifest['rows'] for o in r['color_orbits']]
    group=group_actions()
    selected={}
    for j,palette in enumerate(palettes):
        source=dict(zip(S[0],palette))
        for p,c in group:
            side=next(s for s in (0,1) if p[S[s][0]] in source)
            colors=bytes(c[source[p[i]]] for i in S[side])
            assert selected.setdefault((side,colors),j)==j
    excluded_raw=(Path(sys.argv[1]).parent/'B03.tsv').read_bytes()
    excluded=bytes.fromhex(excluded_raw.decode().split()[1])
    orbit={step(c,step(excluded,p)) for p,c in group}
    ends=[End(A),End(B)]
    supports=[set(range(24,36))|{36+3*f+i for f in faces for i in range(3)}
              for faces in (A,B)]
    cores=[{p:i for i,p in enumerate(e.core)} for e in ends]
    trits=[{p:i for i,p in enumerate(e.trit)} for e in ends]
    board={f:s for s,faces in enumerate((A,B)) for f in faces}
    byprice={}
    for s,e in enumerate(ends):
        for t in range(81):
            for c in range(11520):
                d=e.depth[81*c+t]
                byprice.setdefault((s,t,d),[]).append(81*c+t)

    def rank(s,w):
        p=play(identity,w); support=supports[s]
        c=bytes(i if i in support else p[i] for i in range(60))
        t=bytes(p[i] if i in support else i for i in range(60))
        return 81*cores[s][c]+trits[s][t]

    def normalize(w):
        runs=[(s,list(g)) for s,g in groupby(w,key=lambda m:board[m%8])]
        while True:
            out=[]
            for s,v in runs:
                r=rank(s,v)
                if not r:continue
                v=ends[s].path(r)
                if out and out[-1][0]==s:
                    r=rank(s,out.pop()[1]+v)
                    if not r:continue
                    v=ends[s].path(r)
                out.append((s,v))
            if len(out)==len(runs):
                assert play(identity,w)==play(identity,[m for _,v in out for m in v])
                return [(s,rank(s,v)) for s,v in out]
            runs=out

    edge=[[bytes(v-24 for v in t[24:36]) for t in e.trit] for e in ends]
    assert all(len(set(row))==81 for row in edge)
    ident=bytes(range(12))
    def edge_product(sides,ts):
        p=ident
        for s,t in zip(sides,ts):p=mul(p,edge[s][t])
        return p

    records=[]; seen=set()
    for line in raw.decode().splitlines():
        label,key,state,word=line.split()
        if label in seen:continue
        seen.add(label)
        x=bytes.fromhex(state); w=[int(c,16) for c in word]
        memberships=[(s,selected[s,bytes(x[i] for i in S[s])]) for s in (0,1)
                     if (s,bytes(x[i] for i in S[s])) in selected]
        assert len(memberships)==1 and x not in orbit
        literal_side,slice_id=memberships[0]
        goal=check(x,w,21)
        runs=normalize(undo(w))
        sides=[s for s,r in runs]
        prices=[ends[s].depth[r] for s,r in runs]
        ts=[r%81 for s,r in runs]
        maxprice=int(sys.argv[2]) if len(sys.argv)>2 else 1
        assert maxprice in (1,2)
        variables=[k for k,d in enumerate(prices) if d<=maxprice]
        assert len(variables)>=2
        opts={k:[t for t in range(81) if (sides[k],t,prices[k]) in byprice] for k in variables}
        cut=min(variables[1:],key=lambda c:prod(len(opts[k]) for k in variables if k<c)
                +prod(len(opts[k]) for k in variables if k>=c))
        leftvars=[k for k in variables if k<cut]
        rightvars=[k for k in variables if k>=cut]
        half_sizes=[prod(len(opts[k]) for k in v) for v in (leftvars,rightvars)]
        if max(half_sizes)>CAP:
            records.append(dict(label=label,literal_side=literal_side,slice=slice_id,
                variable_runs=variables,half_sizes=half_sizes,complete=False,
                reason='raw half cap',edge_schedules=None,side_assignments_tested=0,
                center_pairs_joined=0,distinct_corners=0,words=[]))
            continue
        target=edge_product(sides,ts)
        center_sites=[[36+3*f+h for f in faces for h in range(3)] for faces in (A,B)]
        buckets={}
        for values in product(*(opts[k] for k in leftvars)):
            trial=ts[:]
            for k,t in zip(leftvars,values):trial[k]=t
            p=edge_product(sides[:cut],trial[:cut])
            buckets.setdefault(p,[]).append(values)
        right=[];schedules=0
        for values in product(*(opts[k] for k in rightvars)):
            trial=ts[:]
            for k,t in zip(rightvars,values):trial[k]=t
            p=edge_product(sides[cut:],trial[cut:])
            hits=buckets.get(mul(target,inv(p)),[])
            schedules+=len(hits)
            right.append((values,hits))
        edge_tests=sum(prod(len(opts[k]) for k in v) for v in (leftvars,rightvars))
        def trials():
            for values,hits in right:
                for left in hits:
                    trial=ts[:]
                    for k,t in zip(leftvars,left):trial[k]=t
                    for k,t in zip(rightvars,values):trial[k]=t
                    assert edge_product(sides,trial)==target
                    yield trial
        # Independent small control on three variable positions.
        small=variables[:3]
        small_cut=small[1]
        small_left={}
        for t in opts[small[0]]:
            trial=ts[:];trial[small[0]]=t
            p=edge_product(sides[:small_cut],trial[:small_cut])
            small_left.setdefault(p,[]).append(t)
        joined=set()
        for values in product(*(opts[k] for k in small[1:])):
            trial=ts[:]
            for k,t in zip(small[1:],values):trial[k]=t
            p=edge_product(sides[small_cut:],trial[small_cut:])
            for t in small_left.get(mul(target,inv(p)),[]):
                joined.add((t,*values))
        direct=set()
        for values in product(*(opts[k] for k in small)):
            trial=ts[:]
            for k,t in zip(small,values):trial[k]=t
            if edge_product(sides,trial)==target:direct.add(values)
        assert joined==direct
        side_work=join_work=processed=0
        complete=True; corners={}
        for trial in trials():
            processed+=1
            choices=[byprice[s,t,d] for s,t,d in zip(sides,trial,prices)]
            positions=[[k for k,s in enumerate(sides) if s==side] for side in (0,1)]
            work=[prod(len(choices[k]) for k in pos) for pos in positions]
            if side_work+sum(work)>CAP:
                complete=False;break
            side_work+=sum(work)
            passes=[]
            for side,pos in enumerate(positions):
                accepted=[]
                for rs in product(*(choices[k] for k in pos)):
                    candidate=[a[0] for a in choices]
                    for k,r in zip(pos,rs):candidate[k]=r
                    y=goal
                    for s,r in zip(sides,candidate):
                        y=step(y,step(ends[s].core[r//81],ends[s].trit[r%81]))
                    if all(y[k]==x[k] for k in center_sites[1-side]):
                        accepted.append(rs)
                passes.append(accepted)
            n=prod(map(len,passes))
            if join_work+n>CAP:
                complete=False;break
            join_work+=n
            for a,b in product(*passes):
                rs=[0]*len(runs)
                for pos,values in zip(positions,(a,b)):
                    for k,r in zip(pos,values):rs[k]=r
                y=goal
                for s,r in zip(sides,rs):
                    y=step(y,step(ends[s].core[r//81],ends[s].trit[r%81]))
                assert y[24:]==x[24:]
                corners.setdefault(y[:24],tuple(rs))
        words=[]
        for corner,rs in corners.items():
            path=[m for s,r in zip(sides,rs) for m in ends[s].path(r)]
            assert play(goal,path)==corner+x[24:]
            check(corner+x[24:],undo(path),21)
            y=goal;changes=0
            for s,r in zip(sides,rs):
                z=step(y,step(ends[s].core[r//81],ends[s].trit[r%81]))
                changes+=any(y[k]!=z[k] for k in S[literal_side])
                y=z
            words.append(dict(corner=corner.hex(),literal_side_changes=changes,
                solution=''.join(format(m,'x') for m in undo(path))))
        if complete:assert x[:24] in corners
        records.append(dict(label=label,literal_side=literal_side,slice=slice_id,
            variable_runs=variables,half_sizes=half_sizes,edge_tests=edge_tests,edge_schedules=schedules,
            schedules_visited=processed,distinct_left_keys=len(buckets),
            side_assignments_tested=side_work,center_pairs_joined=join_work,
            complete=complete,distinct_corners=len(corners),words=words))
    assert len(records)==5
    out=dict(source_sha256=sha256(raw).hexdigest(),excluded_sha256=sha256(excluded_raw).hexdigest(),
             cap=CAP,records=records,
             seconds=round(monotonic()-start,3),
             scope='All trits up to the selected price varied at fixed other trits, at each saved label’s fixed '
                   'goal frame and body. Censored rows are lower bounds only.')
    (ROOT/f'results/global-checker-cheap-trit-join-{maxprice}.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(r['label'],r['edge_schedules'],r['side_assignments_tested'],
            r['center_pairs_joined'],r['distinct_corners'],r['complete']) for r in records],
          'seconds',out['seconds'])

if __name__=='__main__':
    main()
