"""Retain named colors in the long-head projection, quotienting paired symmetries."""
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
    def payload(ts,head,b0,b1,k):
        return common+line([len(ts)])+line(ts)+line([head,b0,b1,k])+action_data
    with tempfile.TemporaryDirectory(prefix='fto-named-head-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_named_head_projection.cpp'),
                        '-o',exe],check=True,timeout=30)
        def run(data):
            r=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,timeout=45)
            return {(int(s),int(k),int(j),int(b)):int(n)
                    for s,k,j,b,n in (v.split() for v in r.stdout.splitlines())},r.stderr.strip()
        counts,info=run(payload(targets,17,21,23,9))
        # Independent labelled-action shallow enumeration, retaining color names.
        from global_checker_long_head_priced4_audit import bank
        banks=[bank(A),bank(B)]
        controls=sorted(set(bytes(f[i] for i in sites) for f in frames) |
                        {act(bytes(solved[i] for i in sites),proj(m,sites)) for m in moves})
        shallow,_=run(payload([encode(p) for p in controls],1,4,4,3))
        direct=Counter()
        for first in (0,1):
            for k in (2,3):
                def visit(p,d,cost,weight):
                    for (q,e),mult in banks[(first+d)%2].items():
                        if cost+e+(k-d-1)>4:continue
                        v=act(p,q)
                        if d+1==k:direct[first,k,v,4]+=weight*mult
                        else:visit(v,d+1,cost+e,weight*mult)
                for p,w in Counter(bytes(f[i] for i in sites) for f in frames).items():
                    visit(p,0,0,w)
        for (s,k,j,b),n in shallow.items():
            assert n==direct[s,k,controls[j],b],(s,k,j,n,direct[s,k,controls[j],b])
    old=json.loads((ROOT/'results/global-checker-long-head-priced4.json').read_text())
    old={(r['slice'],r['budget'],r['max_runs']):r['upper'] for r in old['rows']}
    rows=[]
    for j in range(len(targets)):
        for b in (21,23):
            total=0
            for k in range(2,10):
                total+=sum(counts[s,k,j,b] for s in (0,1))
                assert total<=old[j,b,k],(j,b,k,total,old[j,b,k])
                rows.append(dict(slice=j,budget=b,max_runs=k,named_tuple_upper=total,
                                 unlabelled_tuple_upper=old[j,b,k]))
    pop=1019744590233600000
    result=dict(population=pop,rows=rows,orbit_info=info,shallow_comparisons=len(shallow),
                seconds=round(monotonic()-start,3),scope='Exact named center tuple counts, '
                'not full-state counts. Head >=17, final run <=4, at most k alternating '
                'runs, both orders, all frames. Distinct full states bounded by tuples.')
    (ROOT/'results/global-checker-named-head-projection.json').write_text(json.dumps(result,indent=2)+'\n')
    for b in (21,23):
        for k in (6,7,8,9):
            v=[r['named_tuple_upper'] for r in rows if r['budget']==b and r['max_runs']==k]
            print(b,k,round(100*min(v)/pop,6),round(100*max(v)/pop,6))
    print(info,'shallow',len(shallow),'seconds',result['seconds'])


if __name__=='__main__':
    main()
