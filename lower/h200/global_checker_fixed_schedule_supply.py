"""Measure a frozen full trit/price schedule's distinct named-slice supply."""
from collections import defaultdict
from hashlib import sha256
from itertools import groupby, product
from math import prod
from pathlib import Path
from time import monotonic
import json
import sys

from extend23 import check
from global_checker_route import A, B, End
from model import frames, group_actions, identity, moves, play, step, undo
from global_checker_guard_slice_seeds import S
from inverse_six_test import conjugate
from collections import Counter
import gzip

CAP=200_000

def main():
    start=monotonic()
    source=Path(sys.argv[1]).read_bytes()
    pair='--edge-pair' in sys.argv[2:]
    triple='--triple' in sys.argv[2:]
    capped_prices='--capped-prices' in sys.argv[2:] or triple or pair
    preflight='--preflight' in sys.argv[2:]
    ends=[End(A),End(B)]
    setup_done=monotonic()
    supports=[set(range(24,36)) | {36+3*f+i for f in faces for i in range(3)}
              for faces in (A,B)]
    zones=[tuple(i for i in range(36,60) if (i-36)//3 in faces) for faces in (A,B)]
    cores=[{p:i for i,p in enumerate(e.core)} for e in ends]
    trits=[{p:i for i,p in enumerate(e.trit)} for e in ends]
    board={f:s for s,faces in enumerate((A,B)) for f in faces}
    pools=[defaultdict(list) for _ in ends]
    for s,e in enumerate(ends):
        for r,d in enumerate(e.depth):
            pools[s][d,r%81].append(r)
    def rank(s,w):
        p=play(identity,w); support=supports[s]
        c=bytes(i if i in support else p[i] for i in range(60))
        t=bytes(p[i] if i in support else i for i in range(60))
        return 81*cores[s][c]+trits[s][t]
    def normalize(w):
        runs=[(s,list(v)) for s,v in groupby(w,key=lambda m:board[m%8])]
        while True:
            out=[]
            for s,v in runs:
                r=rank(s,v)
                if not r:continue
                if out and out[-1][0]==s:
                    r=rank(s,out.pop()[1]+ends[s].path(r))
                    if not r:continue
                out.append((s,ends[s].path(r)))
            if len(out)==len(runs):
                assert play(identity,w)==play(identity,[m for _,v in out for m in v])
                return [(s,rank(s,v)) for s,v in out]
            runs=out
    manifest_path=Path(__file__).parent/'results/global-checker-guard-selected-slices.json'
    manifest=json.loads(manifest_path.read_text())
    reps=[(s['side'],bytes.fromhex(o['representative']))
          for s in manifest['rows'] for o in s['color_orbits']]
    group=group_actions()
    lookup={}
    for j,(side,palette) in enumerate(reps):
        d=dict(zip(S[side],palette))
        for p,c in group:
            z=next(z for z in (0,1) if p[S[z][0]] in d)
            key=(z,bytes(c[d[p[i]]] for i in S[z]))
            assert lookup.setdefault(key,j)==j
    def memberships(x):
        return [lookup[s,bytes(x[i] for i in S[s])] for s in (0,1)
                if (s,bytes(x[i] for i in S[s])) in lookup]
    def canon(x):return min(step(c,step(x,p)) for p,c in group)
    known={canon(bytes.fromhex(line.split()[2])) for line in source.decode().splitlines()}
    excluded_raw=(Path(sys.argv[1]).parent/'B03.tsv').read_bytes()
    excluded=canon(bytes.fromhex(excluded_raw.decode().split()[1]))
    baseline=set()
    if capped_prices and not preflight:
        base_suffix='-capped' if (triple or pair) else ''
        base_path=Path(__file__).parent/f'results/global-checker-fixed-schedule-supply{base_suffix}.tsv.gz'
        for line in gzip.decompress(base_path.read_bytes()).decode().splitlines():
            baseline.add(canon(bytes.fromhex(line.split()[3])))
    turns=[]
    for p,c in group:
        cm=conjugate(p)
        assert all(step(c,step(f,p)) in frames for f in frames)
        assert all(step(moves[i],p)==step(p,moves[cm[i]]) for i in range(16))
        turns.append(cm)
    reference_done=monotonic()
    union={}; representatives={}; receipts=[]
    rows=[];seen=set()
    for line in source.decode().splitlines():
        label,key,state,word=line.split()
        if label in seen:continue
        seen.add(label)
        x=bytes.fromhex(state);w=[int(c,16) for c in word]
        goal=check(x,w,21)
        hits=[(s,lookup[s,bytes(x[i] for i in S[s])]) for s in (0,1)
              if (s,bytes(x[i] for i in S[s])) in lookup]
        assert len(hits)==1
        literal_side,slice_id=hits[0]
        selected=1-literal_side  # zones are ordered A, B; S is B, A
        assert set(zones[selected])==set(S[literal_side])
        assert slice_id==12
        runs=normalize(undo(w))
        sides=[s for s,r in runs]
        prices=[ends[s].depth[r] for s,r in runs]
        ts=[r%81 for s,r in runs]
        choices=[([r for (q,u),rs in pools[s].items() if u==t and q<=d for r in rs]
                   if capped_prices else pools[s][d,t])
                 for s,d,t in zip(sides,prices,ts)]
        positions=[[i for i,s in enumerate(sides) if s==b] for b in (0,1)]
        # Only core A changes B centers. Restrict that stream to the
        # selected target, keeping every other core stream free.
        active=1-selected
        work=prod(len(choices[i]) for i in positions[active])
        row=dict(label=label,frame=frames.index(goal),slice=slice_id,prices=prices,trits=ts,
                 core_tuple_upper=prod(map(len,choices)),selected_side=selected,
                 active_stream_work=work)
        if pair:
            from global_checker_edge_pair_schedule import schedules
            best,alternatives=schedules(ends,pools,sides,prices,ts,active)
            row.update(pair_options=[dict(start=j,schedules=n,raw=raw,active=work)
                                     for j,n,raw,work in alternatives])
            if preflight:
                rows.append(row);continue
            if best is None:
                row.update(complete=False,reason='pair preflight cap')
                rows.append(row);continue
            j,candidates,raw,active_work=best
            row.update(pair_start=j,trit_schedules=len(candidates),
                       raw_core_tuple_upper=raw,active_stream_work=active_work)
            schedule_choices=candidates
        elif triple:
            from global_checker_triple_schedule import schedules
            best,alternatives=schedules(ends,pools,sides,prices,ts,goal,x,active)
            row.update(triple_options=[dict(start=j,schedules=len(c),raw=raw,active=work)
                                       for j,c,raw,work in alternatives])
            if preflight:
                rows.append(row);continue
            if best is None:
                row.update(complete=False,reason='triple preflight cap')
                rows.append(row);continue
            j,candidates,raw,active_work=best
            row.update(triple_start=j,trit_schedules=len(candidates),
                       raw_core_tuple_upper=raw,active_stream_work=active_work)
            schedule_choices=candidates
        else:
            schedule_choices=[(ts,choices)]
        if preflight:
            row.update(other_stream_choices=prod(len(choices[i]) for i in positions[selected]),
                       run_choices=list(map(len,choices)))
            rows.append(row);continue
        states={}
        total_good=total_joins=total_work=0
        complete=True; plans=[]
        for current_ts,current_choices in schedule_choices:
            work=prod(len(current_choices[i]) for i in positions[active])
            total_work+=work
            if total_work>CAP:
                complete=False;break
            good=[]
            for vals in product(*(current_choices[i] for i in positions[active])):
                y=goal; bypos=dict(zip(positions[active],vals))
                for i,(s,t) in enumerate(zip(sides,current_ts)):
                    r=bypos.get(i)
                    core=ends[s].core[r//81] if r is not None else identity
                    y=step(y,step(core,ends[s].trit[t]))
                if all(y[i]==x[i] for i in zones[selected]):good.append(vals)
            other=prod(len(current_choices[i]) for i in positions[selected])
            total_good+=len(good)
            total_joins+=len(good)*other
            if not pair and total_joins>CAP:
                complete=False;break
            plans.append((current_choices,good))
        if pair and total_joins>3000:
            complete=False
        if not complete:
            row.update(complete=False,reason='stream or full join cap',
                       stream_work_before_stop=total_work,joins_before_stop=total_joins)
            rows.append(row);continue
        for current_choices,good in plans:
            for a,b in product(good,product(*(current_choices[i] for i in positions[selected]))):
                rs=[0]*len(runs)
                for side,vals in ((active,a),(selected,b)):
                    for i,r in zip(positions[side],vals):rs[i]=r
                y=goal
                for s,r in zip(sides,rs):
                    y=step(y,step(ends[s].core[r//81],ends[s].trit[r%81]))
                assert (pair or y[24:36]==x[24:36]) and all(y[i]==x[i] for i in zones[selected])
                states.setdefault(y,rs)
        row.update(selected_center_passes=total_good,full_tuple_joins=total_joins)
        assert x in states
        if pair:
            row['distinct_edges']=len({y[24:36] for y in states})
            if len(states)>3000:
                row.update(complete=False,reason='dual replay output cap')
                rows.append(row);continue
        orbit_set=set()
        for y,rs in states.items():
            assert slice_id in memberships(y)
            path=[m for s,r in zip(sides,rs) for m in ends[s].path(r)]
            assert play(goal,path)==y
            # Solve back to the same frame.
            sol=undo(path)
            assert check(y,sol,21)==goal
            cy=canon(y)
            orbit_set.add(cy)
            union.setdefault(cy,set()).add(label)
            representatives.setdefault(cy,(y,sol))
            receipts.append((label,str(slice_id),str(frames.index(goal)),y.hex(),
                             ''.join(format(m,'x') for m in sol)))
        row.update(complete=True,distinct_full_states=len(states),
                   distinct_opposite_palettes=len({bytes(y[i] for i in zones[active]) for y in states}),
                   distinct_paired_orbits=len(orbit_set),
                   outside_frozen_positive_orbits=len(orbit_set-known-{excluded}),
                   outside_baseline_orbits=len(orbit_set-baseline) if capped_prices else None,
                   in_b03_orbit=int(excluded in orbit_set))
        rows.append(row)
    assert len(rows)==5
    if preflight:
        print(json.dumps(rows,indent=2));return
    generation_done=monotonic()
    union_keys=set(union)
    if capped_prices and not pair: assert baseline <= union_keys
    # Each full orbit is processed once. Within it, deduplicate physical
    # images before counting either fixed-side target or named slice.
    transported=Counter(); fresh_transported=Counter(); literal_fresh=Counter()
    additional_transported=Counter(); literal_additional=Counter(); additional_physical=Counter()
    physical=Counter(); fresh_physical=Counter(); controls=0
    for cy,(y,sol) in representatives.items():
        images={}
        for (p,c),cm in zip(group,turns):
            z=step(c,step(y,p))
            images.setdefault(z,cm)
        for z,cm in images.items():
            keys=[(side,lookup[side,bytes(z[i] for i in S[side])])
                  for side in (0,1) if (side,bytes(z[i] for i in S[side])) in lookup]
            if not keys:continue
            physical['either_side']+=1
            if cy not in known and cy!=excluded:fresh_physical['either_side']+=1
            if capped_prices and cy not in known and cy!=excluded and cy not in baseline:
                additional_physical['either_side']+=1
            for side,slice_id in keys:
                transported[side,slice_id]+=1
                if cy not in known and cy!=excluded:
                    fresh_transported[side,slice_id]+=1
                    literal_fresh[side,bytes(z[i] for i in S[side])]+=1
                    if capped_prices and cy not in baseline:
                        additional_transported[side,slice_id]+=1
                        literal_additional[side,bytes(z[i] for i in S[side])]+=1
            if controls<32:
                assert check(z,[cm[m] for m in sol],21) in frames
                controls+=1
    literal_rows=[]
    for side in (0,1):
        for slice_id in range(len(reps)):
            nums=[literal_fresh[s,p] for (s,p),j in lookup.items()
                  if s==side and j==slice_id]
            assert nums
            extra=[literal_additional[s,p] for (s,p),j in lookup.items()
                   if s==side and j==slice_id]
            literal_rows.append(dict(side=side,slice=slice_id,palettes=len(nums),
                                     minimum=min(nums),maximum=max(nums),
                                     additional_minimum=min(extra),additional_maximum=max(extra)))
    transport=dict(literal_palette_ranges=literal_rows,
                   additional_vs_baseline_union=dict(additional_physical),
                   physical_union=dict(physical),outside_frozen_positive_and_b03=dict(fresh_physical),
                   per_side_slice=[dict(side=s,slice=j,states=n,
                        outside_frozen_positive_and_b03=fresh_transported[s,j])
                        for (s,j),n in sorted(transported.items())],
                   dual_replay_controls=controls,checked_symmetries=len(group))
    data=''.join('\t'.join(row)+'\n' for row in receipts).encode()
    suffix='-edge-pair' if pair else ('-triple' if triple else ('-capped' if capped_prices else ''))
    dest=Path(__file__).parent/f'results/global-checker-fixed-schedule-supply{suffix}.tsv.gz'
    with dest.open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as g:g.write(data)
    transport_done=monotonic()
    scope=('One frozen frame and board order. Two adjacent trits may vary, '
           'with their edge actions free and per-run prices capped. ' if pair else
           'One frozen frame and board order. Three consecutive trits may vary, '
           'with the edge product fixed and per-run prices capped. ' if triple else
           'One frozen frame, board order and trit per run. Each core may have '
           'any price at most the corresponding frozen run price. ' if capped_prices else
           'One frozen frame, board order, exact price and trit per run. ')
    out=dict(timings_seconds=dict(board_setup=round(setup_done-start,3),
              reference_and_symmetry_setup=round(reference_done-setup_done,3),
              generation_and_dual_replay=round(generation_done-reference_done,3),
              transport_and_controls=round(transport_done-generation_done,3)),
             source_sha256=sha256(source).hexdigest(),
             excluded_sha256=sha256(excluded_raw).hexdigest(),
             manifest_sha256=sha256(manifest_path.read_bytes()).hexdigest(),
             receipt_uncompressed_sha256=sha256(data).hexdigest(),
             baseline_receipt_sha256=sha256(base_path.read_bytes()).hexdigest()
                 if capped_prices else None,
             union_paired_orbits=len(union_keys),
             union_outside_frozen_positive_and_b03=len(union_keys-known-{excluded}),
             union_b03_overlap=int(excluded in union_keys),transport=transport,
             baseline_kind=('per-run capped trits fixed' if (triple or pair) else 'exact prices')
                 if capped_prices else None,
             additional_vs_baseline_union=len(union_keys-known-{excluded}-baseline)
                 if capped_prices else None,
             cross_schedule_orbits=sum(len(v)>1 for v in union.values()),
             cap=CAP,pair_active_preflight_cap=40_000 if pair else None,
             pair_join_cap=3000 if pair else None,rows=rows,
             seconds=round(monotonic()-start,3),
             scope=scope+('Selected center side fixed, opposite colors and corners free. '
                   'Seed states are dual replayed. Transport uses checked move and '
                   'goal conjugations. Novelty is relative only to the frozen positive '
                   'source and B03; other catalogues remain unreconciled.' if pair else
                   'Selected center side and edge fixed, opposite colors and corners '
                   'free. Seed states are dual replayed. Transport uses checked move '
                   'and goal conjugations. Novelty is relative only to the frozen '
                   'positive source and B03; other catalogues remain unreconciled.'))
    (Path(__file__).parent/f'results/global-checker-fixed-schedule-supply{suffix}.json').write_text(
        json.dumps(out,indent=2)+'\n')
    for row in rows:print({k:v for k,v in row.items() if k not in ('prices','trits')})
    print('transport', {k:v for k,v in transport.items() if k not in ('per_side_slice','literal_palette_ranges')})

if __name__=='__main__':main()
