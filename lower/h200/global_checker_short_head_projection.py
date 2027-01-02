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
    with tempfile.TemporaryDirectory(prefix='fto-named-head-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_short_head_projection.cpp'),
                        '-o',exe],check=True,timeout=30)
        def run(data):
            r=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=45)
            return {(int(s),int(k),int(j),int(b)):int(n)
                    for s,k,j,b,n in (v.split() for v in r.stdout.splitlines())},r.stderr.strip()
        counts,info=run(payload(targets,17,21,23,12))
        larger={cap:run(payload(targets,17,21,23,9,cap))[0] for cap in (4,5,6)}
        exceptional={(cap,n):run(payload(targets,17,21,23,9,cap,n))[0]
                     for cap,n in ((3,1),(3,2),(4,1),(5,1))}
        for key in larger[4]:
            assert counts[key]<=larger[4][key]<=larger[5][key]<=larger[6][key]
            assert counts[key]<=exceptional[3,1][key]<=exceptional[3,2][key]
            assert larger[4][key]<=exceptional[4,1][key]<=exceptional[5,1][key]
            assert larger[5][key]<=exceptional[5,1][key]
        # Independent labelled-action shallow enumeration, retaining color names.
        from global_checker_long_head_priced4_audit import bank
        banks=[bank(A),bank(B)]
        controls=sorted(set(bytes(f[i] for i in sites) for f in frames) |
                        {act(bytes(solved[i] for i in sites),proj(m,sites)) for m in moves})
        shallow_comparisons=0
        for cap,exceptions in ((3,0),(1,0),(1,1),(1,2)):
            shallow,_=run(payload([encode(p) for p in controls],1,5,5,3,cap,exceptions))
            direct=Counter()
            for first in (0,1):
                for k in (2,3):
                    def visit(p,d,cost,weight,used):
                        for (q,e),mult in banks[(first+d)%2].items():
                            if cost+e+(k-d-1)>5:continue
                            u=used+(d+1<k and e>cap)
                            if u>exceptions:continue
                            v=act(p,q)
                            if d+1==k:direct[first,k,v,5]+=weight*mult
                            else:visit(v,d+1,cost+e,weight*mult,u)
                    for p,w in Counter(bytes(f[i] for i in sites) for f in frames).items():
                        visit(p,0,0,w,0)
            for (s,k,j,b),n in shallow.items():
                assert n==direct[s,k,controls[j],b],(cap,exceptions,s,k,j,n,direct[s,k,controls[j],b])
            shallow_comparisons+=len(shallow)
    old=json.loads((ROOT/'results/global-checker-long-head-priced4.json').read_text())
    old={(r['slice'],r['budget'],r['max_runs']):r['upper'] for r in old['rows']}
    rows=[]
    for j in range(len(targets)):
        for b in (21,23):
            total=0
            for k in range(2,13):
                total+=sum(counts[s,k,j,b] for s in (0,1))
                assert total<=old[j,b,k],(j,b,k,total,old[j,b,k])
                rows.append(dict(slice=j,budget=b,max_runs=k,named_tuple_upper=total,
                                 unlabelled_tuple_upper=old[j,b,k]))
    pop=1019744590233600000
    result=dict(population=pop,rows=rows,orbit_info=info,shallow_comparisons=shallow_comparisons,
                seconds=round(monotonic()-start,3),scope='Exact named center tuple counts, '
                'not full-state counts. Head >=17, final run <=4, at most k alternating '
                'runs, both orders, all frames. Distinct full states bounded by tuples.')
    joint=json.loads((ROOT/'results/global-checker-joint-named-projection.json').read_text())
    prior={r['slice']:r['joint_upper'] for r in joint['rows'] if r['budget']==21}
    lookup={(r['slice'],r['budget'],r['max_runs']):r['named_tuple_upper'] for r in rows}
    extensions=[]
    for j in range(len(targets)):
        for k in range(8,13):
            # The preceding union already contains all <=7-run routes.
            # Add only the disjoint tuple-count buckets of length 8..k.
            extra=lookup[j,21,k]-lookup[j,21,7]
            upper=prior[j]+extra
            extensions.append(dict(slice=j,max_runs=k,short_head_extra_upper=extra,
                                   joint_upper=upper,complement_lower=max(0,pop-upper)))
    result['joint_extensions']=extensions
    larger_extensions=[]
    for cap, priced in larger.items():
        for j in range(len(targets)):
            for k in (8,9):
                extra=sum(priced[s,r,j,21] for s in (0,1) for r in range(8,k+1))
                upper=prior[j]+extra
                larger_extensions.append(dict(slice=j,head_run_cap=cap,max_runs=k,
                    short_head_extra_upper=extra,joint_upper=upper,
                    complement_lower=max(0,pop-upper)))
    result['larger_cap_extensions']=larger_extensions
    exception_extensions=[]
    for (cap,n), priced in exceptional.items():
        for j in range(len(targets)):
            for k in (8,9):
                extra=sum(priced[s,r,j,21] for s in (0,1) for r in range(8,k+1))
                upper=prior[j]+extra
                exception_extensions.append(dict(slice=j,head_run_cap=cap,
                    max_exceptional_runs=n,max_runs=k,short_head_extra_upper=extra,
                    joint_upper=upper,complement_lower=max(0,pop-upper)))
    result['exception_extensions']=exception_extensions
    # Disjoint run-count buckets allow different price constraints at 8 and 9.
    caprows={(r['slice'],r['head_run_cap'],r['max_runs']):r['short_head_extra_upper']
             for r in larger_extensions}
    exrows={(r['slice'],r['head_run_cap'],r['max_exceptional_runs'],r['max_runs']):
            r['short_head_extra_upper'] for r in exception_extensions}
    gates=[]
    for j in range(len(targets)):
        nine_short=lookup[j,21,9]-lookup[j,21,7]
        eight_short=lookup[j,21,8]-lookup[j,21,7]
        nine_only_short=nine_short-eight_short
        eight_exception=exrows[j,3,1,8]
        eight_cap4=caprows[j,4,8]
        for name,extra in (
            ('8-9-all-head-runs-at-most-3',nine_short),
            ('8-head-at-most-4-or-9-head-at-most-3',eight_cap4+nine_only_short),
            ('8-at-most-one-head-run-over-3-or-9-head-at-most-3',
             eight_exception+nine_only_short)):
            complement=max(0,pop-prior[j]-extra)
            gates.append(dict(slice=j,gate=name,extra_upper=extra,
                complement_lower=complement,
                complement_after_removing_up_to_576=max(0,complement-576)))
    result['combined_gates']=gates
    result['scope'] += (' The base rows cap each head run at three. Separate extension '
                        'tables vary the cap or allow a bounded number of exceptions.')
    (ROOT/'results/global-checker-short-head-projection.json').write_text(json.dumps(result,indent=2)+'\n')
    for b in (21,23):
        for k in (6,7,8,9):
            v=[r['named_tuple_upper'] for r in rows if r['budget']==b and r['max_runs']==k]
            print(b,k,round(100*min(v)/pop,6),round(100*max(v)/pop,6))
    for k in range(8,13):
        v=[r['complement_lower'] for r in extensions if r['max_runs']==k]
        print('joint complement through',k,round(100*min(v)/pop,6),
              round(100*max(v)/pop,6))
    for cap in (4,5,6):
        for k in (8,9):
            v=[r['short_head_extra_upper'] for r in larger_extensions
               if r['head_run_cap']==cap and r['max_runs']==k]
            print('extra cap/runs',cap,k,round(100*min(v)/pop,6),
                  round(100*max(v)/pop,6))
    for cap,n in exceptional:
        for k in (8,9):
            v=[r['short_head_extra_upper'] for r in exception_extensions
               if r['head_run_cap']==cap and r['max_exceptional_runs']==n and r['max_runs']==k]
            print('extra cap/exceptions/runs',cap,n,k,round(100*min(v)/pop,6),
                  round(100*max(v)/pop,6))
    for name in sorted({g['gate'] for g in gates}):
        v=[g['complement_after_removing_up_to_576'] for g in gates if g['gate']==name]
        print('gate remainder after exceptional orbit',name,round(100*min(v)/pop,6),
              round(100*max(v)/pop,6))
    print(info,'shallow',shallow_comparisons,'seconds',result['seconds'])


if __name__=='__main__':
    main()
