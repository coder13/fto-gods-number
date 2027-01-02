"""Bound long heads made of runs with a common price cap."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json
import subprocess
import tempfile

from global_checker_guard_slice_seeds import ROOT, S, transform
from global_checker_interleaved_fiber import hist, proj, act
from global_checker_interleaved_projection import partitions
from global_checker_route import A, B, End
from model import frames, group_actions, solved, moves


def main():
    start = monotonic()
    sites = S[0]
    colors = sorted({solved[i] for i in sites})
    assert len(colors) == 4
    def encode(p):
        return sum(colors.index(c) << (2*i) for i,c in enumerate(p))
    def line(xs):
        return ' '.join(map(str,xs))+'\n'
    parts = list(partitions())
    group = [(p,c) for p,c in group_actions() if {p[i] for i in sites}==set(sites)]
    assert len(group)==288
    assert all(transform(f,p,c) in frames for p,c in group for f in frames)
    # Conjugation permutes the generators within each board, preserving prices.
    from model import step, identity
    for p,c in group:
        pi=bytes(p.index(i) for i in identity)
        cm=[moves.index(step(pi,step(m,p))) for m in moves]
        assert {cm[f]%8 for f in A}==set(A) and {cm[f]%8 for f in B}==set(B)
        assert {c[x] for x in colors}==set(colors)
    sy=[(*proj(p,sites),*(colors.index(c[x]) for x in colors)) for p,c in group]
    starts=[encode(bytes(f[i] for i in sites)) for f in frames]
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    palettes=[bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    targets=[encode(p) for p in palettes]
    acts=[hist(End(faces),sites) for faces in (A,B)]
    common=line([len(parts)])+''.join(line([sum(v<<(2*i) for i,v in enumerate(p))]) for p in parts)
    common+=line([len(sy)])+''.join(line(s) for s in sy)+line([len(starts)])+line(starts)
    action_data=''
    for table in acts:
        action_data+=line([len(table)])
        for p,h in table.items():action_data+=line((*p,*h))
    def payload(ts,head,b0,b1,k,cap=3,exceptions=0):
        return common+line([len(ts)])+line(ts)+line([head,b0,b1,k,cap,exceptions])+action_data
    with tempfile.TemporaryDirectory(prefix='fto-board-price-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_board_price_projection.cpp'),
                        '-o',exe],check=True,timeout=30)
        def run(data):
            r=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=45)
            return {(int(s),int(k),int(j),int(a),int(b),int(z)):int(n)
                    for s,k,j,a,b,z,n in (v.split() for v in r.stdout.splitlines())},r.stderr.strip()
        counts,info=run(payload(targets,17,21,21,13))
    old=json.loads((ROOT/'results/global-checker-named-head-projection.json').read_text())
    old={(r['slice'],r['max_runs']):r['named_tuple_upper']
         for r in old['rows'] if r['budget']==21}
    short=json.loads((ROOT/'results/global-checker-short-head-projection.json').read_text())
    short_extra={(r['slice'],r['max_runs']):r['short_head_extra_upper']
                 for r in short['joint_extensions']}
    short_total={(r['slice'],r['max_runs']):r['named_tuple_upper']
                 for r in short['rows'] if r['budget']==21}
    joint=json.loads((ROOT/'results/global-checker-joint-named-projection.json').read_text())
    prior={r['slice']:r['joint_upper'] for r in joint['rows'] if r['budget']==21}
    N=1019744590233600000
    price_hist=Counter()
    for (s,k,j,a,b,z),w in counts.items():price_hist[j,k,min(a,b),z]+=w
    for j in range(len(targets)):
        for k in (8,9):
            assert sum(price_hist[j,k,q,z] for q in range(11) for z in range(3))==old[j,k]-old[j,k-1]
            assert sum(price_hist[j,r,q,z] for r in range(8,k+1)
                       for q in range(11) for z in (0,1))==short_extra[j,k]
        for k in (10,11):
            assert sum(price_hist[j,r,q,z] for r in range(8,k+1)
                       for q in range(11) for z in (0,1))==short_total[j,k]-short_total[j,7]
    rows=[]
    for j in range(len(targets)):
        for k in (8,9):
            for q in range(11):
                for allow_short_head in (False,True):
                    extra=sum(price_hist[j,r,d,z] for r in range(8,k+1)
                        for d in range(11) for z in range(3)
                        if d<=q or (allow_short_head and z<2))
                    rows.append(dict(slice=j,max_runs=k,cheap_board_cap=q,
                        allow_short_head=allow_short_head,extra_upper=extra,
                        complement_lower=max(0,N-prior[j]-extra)))
    lookup={(r['slice'],r['max_runs'],r['cheap_board_cap'],r['allow_short_head']):
            r['extra_upper'] for r in rows}
    gates=[]
    for q8,q9 in ((4,4),(5,4),(5,5),(6,4),(6,5)):
        for j in range(len(targets)):
            # Remove the 8-run bucket evaluated under the 9-run condition.
            extra=lookup[j,8,q8,True]+lookup[j,9,q9,True]-lookup[j,8,q9,True]
            lower=max(0,N-prior[j]-extra)
            gates.append(dict(slice=j,cheap_cap_8=q8,cheap_cap_9=q9,
                extra_upper=extra,complement_lower=lower,
                complement_after_removing_up_to_576=max(0,lower-576)))
    result=dict(population=N,rows=rows,combined_gates=gates,seconds=round(monotonic()-start,3),
        scope='Head >=17, final <=4, exactly 8 or 9 runs, total <=21. '
              'Cheap board means the smaller of the two sums of subgroup prices. '
              'Tuple upper counts, not distinct full states.')
    longer=[]
    for j in range(len(targets)):
        for q in (4,5):
            # Include the 8–9 union above, then only the new 10–11 buckets.
            base=next(r['complement_lower'] for r in gates if r['slice']==j
                      and r['cheap_cap_8']==q and r['cheap_cap_9']==q)
            extra=sum(price_hist[j,k,d,z] for k in (10,11)
                      for d in range(q+1) for z in range(3))
            longer.append(dict(slice=j,cheap_board_cap=q,extra_10_11_upper=extra,
                complement_after_removing_up_to_576=max(0,base-extra-576)))
    result['longer_gates']=longer
    extended=[]
    for j in range(len(targets)):
        base=next(r['complement_lower'] for r in gates if r['slice']==j
                  and r['cheap_cap_8']==5 and r['cheap_cap_9']==5)
        for q in (4,5,6):
            extra=sum(price_hist[j,k,d,z] for k in (10,11)
                      for d in range(11) for z in range(3) if d<=q or z==0)
            extended.append(dict(slice=j,cheap_board_cap=q,extra_10_11_upper=extra,
                complement_after_removing_up_to_576=max(0,base-extra-576)))
    result['extended_gates']=extended
    extended_profiles=[]
    for gate in gates:
        j=gate['slice']
        for maxhead in (2,3):
            for cheap in (4,5):
                extra=sum(price_hist[j,k,d,z] for k in (10,11)
                          for d in range(11) for z in range(3)
                          if d<=cheap or z<=(maxhead-2))
                extended_profiles.append(dict(slice=j,cheap_cap_8=gate['cheap_cap_8'],
                    cheap_cap_9=gate['cheap_cap_9'],cheap_cap_10_11=cheap,
                    head_cap_10_11=maxhead,extra_upper=extra,
                    complement_after_removing_up_to_576=max(0,gate['complement_lower']-extra-576)))
    result['extended_profiles']=extended_profiles
    final_gates=[]
    for row in extended_profiles:
        if row['cheap_cap_8']!=4 or row['cheap_cap_9']!=4:continue
        if row['cheap_cap_10_11']!=4 or row['head_cap_10_11']!=2:continue
        j=row['slice']
        extra=sum(price_hist[j,k,d,0] for k in (12,13) for d in range(11))
        final_gates.append(dict(slice=j,extra_12_13_head_at_most_2_upper=extra,
            complement_after_removing_up_to_576=max(0,row['complement_after_removing_up_to_576']-extra)))
    result['final_gates']=final_gates
    (ROOT/'results/global-checker-board-price-projection.json').write_text(json.dumps(result,indent=2)+'\n')
    for k in (8,9):
        for q in (4,5,6):
            for short_head in (False,True):
                v=[r['complement_lower'] for r in rows if r['max_runs']==k
                   and r['cheap_board_cap']==q and r['allow_short_head']==short_head]
                print(k,q,short_head,round(100*min(v)/N,6),round(100*max(v)/N,6))
    for q8,q9 in ((4,4),(5,4),(5,5),(6,4),(6,5)):
        v=[r['complement_after_removing_up_to_576'] for r in gates
           if r['cheap_cap_8']==q8 and r['cheap_cap_9']==q9]
        print('joint gate',q8,q9,round(100*min(v)/N,6),round(100*max(v)/N,6))
    for q in (4,5):
        v=[r['complement_after_removing_up_to_576'] for r in longer if r['cheap_board_cap']==q]
        print('longer gate',q,round(100*min(v)/N,6),round(100*max(v)/N,6))
    for q in (4,5,6):
        v=[r['complement_after_removing_up_to_576'] for r in extended if r['cheap_board_cap']==q]
        print('extended gate',q,round(100*min(v)/N,6),round(100*max(v)/N,6))
    for a,b in ((4,4),(5,4),(5,5)):
        for c in (2,3):
            v=[r['complement_after_removing_up_to_576'] for r in extended_profiles
               if r['cheap_cap_8']==a and r['cheap_cap_9']==b
               and r['cheap_cap_10_11']==4 and r['head_cap_10_11']==c]
            print('profile gate',a,b,c,round(100*min(v)/N,6),round(100*max(v)/N,6))
    v=[r['complement_after_removing_up_to_576'] for r in final_gates]
    print('final gate',round(100*min(v)/N,6),round(100*max(v)/N,6))
    print(info,'seconds',result['seconds'])

if __name__=='__main__':
    main()
