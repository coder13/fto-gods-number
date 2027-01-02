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
    with tempfile.TemporaryDirectory(prefix='fto-observed-profiles-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_observed_price_profiles.cpp'),
                        '-o',exe],check=True,timeout=30)
        def run(data):
            r=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=45)
            return {(int(s),int(k),int(j)):int(n)
                    for s,k,j,n in (v.split() for v in r.stdout.splitlines())},r.stderr.strip()
        from collections import Counter
        audit=json.loads((ROOT/'results/global-checker-price-witness-audit.json').read_text())
        profiles=sorted({tuple(Counter(r['prices'])[d] for d in range(1,5))
                         for r in audit['rows']})
        assert len(profiles)==5 and all(sum((i+1)*v for i,v in enumerate(p))==21 for p in profiles)
        data=payload(targets,17,21,21,13)+line([len(profiles)])+''.join(line(p) for p in profiles)
        counts,info=run(data)
        from global_checker_long_head_priced4_audit import bank
        from global_checker_interleaved_fiber import act
        small=[(1,1,0,0),(2,1,0,0)]
        controls=sorted(set(bytes(f[i] for i in sites) for f in frames) |
                        {act(bytes(solved[i] for i in sites),proj(m,sites)) for m in moves})
        data=payload([encode(p) for p in controls],1,21,21,3)
        data+=line([len(small)])+''.join(line(p) for p in small)
        shallow,_=run(data)
        direct=Counter()
        banks=[bank(A),bank(B)]
        wanted=set(controls)
        for first in (0,1):
            for k,profile in enumerate(small):
                def visit(p,remaining,depth,weight):
                    if not any(remaining):
                        if p in wanted:direct[first,k,p]+=weight
                        return
                    for (move,d),mult in banks[(first+depth)%2].items():
                        if d>4 or not remaining[d-1]:continue
                        rest=list(remaining);rest[d-1]-=1
                        visit(act(p,move),rest,depth+1,weight*mult)
                for p,weight in Counter(bytes(f[i] for i in sites) for f in frames).items():
                    visit(p,profile,0,weight)
        for (s,k,j),n in shallow.items():
            assert n==direct[s,k,controls[j]],(s,k,j,n,direct[s,k,controls[j]])
    N=1019744590233600000
    rows=[]
    for j in range(len(targets)):
        for i,p in enumerate(profiles):
            rows.append(dict(slice=j,profile=list(p),tuple_upper=sum(counts[s,i,j] for s in (0,1))))
    totals=[sum(r['tuple_upper'] for r in rows if r['slice']==j) for j in range(len(targets))]
    result=dict(population=N,profiles=profiles,rows=rows,shallow_comparisons=len(shallow),
                seconds=round(monotonic()-start,3),
                scope='All orders of the five observed run-price multisets, both starting boards '
                      'and all goal frames. Counts are labelled tuples, not distinct full states.')
    (ROOT/'results/global-checker-observed-price-profiles.json').write_text(json.dumps(result,indent=2)+'\n')
    print(info,'profiles',profiles,'min/max upper percent',100*min(totals)/N,100*max(totals)/N,
          'seconds',result['seconds'])

if __name__=='__main__':
    main()
