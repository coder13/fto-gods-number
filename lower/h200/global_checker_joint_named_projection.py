"""Joint low-head / long-head named-color tuple upper bound."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json
import subprocess
import tempfile

from global_checker_guard_slice_seeds import ROOT, S, transform
from global_checker_interleaved_fiber import hist, proj, act, inv
from global_checker_interleaved_projection import partitions
from global_checker_route import A, B, End
from model import frames, group_actions, solved, moves, step, identity


def main():
    start=monotonic()
    sites=S[0]
    colors=sorted({solved[i] for i in sites})
    def encode(p):
        return sum(colors.index(c)<<(2*i) for i,c in enumerate(p))
    def line(xs):
        return ' '.join(map(str,xs))+'\n'
    axes=((0,7),(1,6),(2,3),(4,5))
    axis={f:i for i,pair in enumerate(axes) for f in pair}
    assert len(axis)==8
    sy=[]
    for p,c in group_actions():
        if {p[i] for i in sites}!=set(sites):continue
        pi=bytes(p.index(i) for i in identity)
        cm=[moves.index(step(pi,step(m,p))) for m in moves]
        assert {cm[f]%8 for f in A}==set(A) and {cm[f]%8 for f in B}==set(B)
        am=[axis[cm[pair[0]]%8] for pair in axes]+[4]
        assert all(axis[cm[f]%8]==am[axis[f]] for f in range(8))
        assert all(transform(f,p,c) in frames for f in frames)
        sy.append((*proj(p,sites),*(colors.index(c[x]) for x in colors),*am))
    assert len(sy)==288
    blocks=[]
    for i,(f,g) in enumerate(axes):
        for m in (f,f+8,g,g+8):blocks.append((i,1,0 if m%8 in A else 1,proj(moves[m],sites)))
        for m in (f,f+8):
            for n in (g,g+8):
                assert step(moves[m],moves[n])==step(moves[n],moves[m])
                blocks.append((i,2,-2,proj(step(moves[m],moves[n]),sites)))
    assert len(blocks)==32
    common=line([15400])+''.join(line([sum(v<<(2*i) for i,v in enumerate(p))])
                                for p in partitions())
    common+=line([len(sy)])+''.join(line(s) for s in sy)
    starts=[encode(bytes(f[i] for i in sites)) for f in frames]
    common+=line([len(starts)])+line(starts)
    blockdata=line([len(blocks)])+''.join(line((a,d,b,*p)) for a,d,b,p in blocks)
    tables=[hist(End(f),sites) for f in (A,B)]
    actiondata=''
    for table in tables:
        actiondata+=line([len(table)])
        for p,h in table.items():actiondata+=line((*p,*h))
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    palettes=[bytes.fromhex(o['representative']) for r in plan['rows'] for o in r['color_orbits']]
    def payload(ts,head,b0,b1):
        return common+line([len(ts)])+line([encode(p) for p in ts])+line([head,b0,b1])+blockdata+actiondata
    with tempfile.TemporaryDirectory(prefix='fto-joint-named-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_joint_named_projection.cpp'),
                        '-o',exe],check=True,timeout=30)
        def run(ts,head,b0,b1):
            r=subprocess.run([exe],input=payload(ts,head,b0,b1),text=True,
                             capture_output=True,check=True,timeout=45)
            return {(int(b),int(j)):int(n) for b,j,n in (v.split() for v in r.stdout.splitlines())},r.stderr.strip()
        counts,info=run(palettes,16,21,23)
        # Direct shallow enumeration checks the axis and cost bookkeeping.
        controls=sorted(set(bytes(f[i] for i in sites) for f in frames) |
                        {act(bytes(solved[i] for i in sites),proj(m,sites)) for m in moves})
        shallow,_=run(controls,2,4,4)
        direct=Counter()
        tails={}
        for side,table in enumerate(tables):
            for d in range(3):
                row={}
                for j,target in enumerate(controls):
                    for q,h in table.items():
                        n=sum(h[1:5-d])
                        if n:
                            pre=act(target,inv(q))
                            row.setdefault(pre,Counter())[j]+=n
                tails[side,d]=row
        def finish(p,d,w,lastboard):
            for side in (0,1):
                if lastboard not in (-1,1-side):continue
                for j,n in tails[side,d].get(p,{}).items():
                    direct[controls[j]]+=w*n
        def visit(p,last,d,w,board):
            finish(p,d,w,board)
            for a,e,b,q in blocks:
                if a!=last and d+e<=2:visit(act(p,q),a,d+e,w,b)
        for p,w in Counter(bytes(f[i] for i in sites) for f in frames).items():
            visit(p,-1,0,w,-1)
        for (_,j),n in shallow.items():
            assert n==direct[controls[j]],(j,n,direct[controls[j]])
    long=json.loads((ROOT/'results/global-checker-named-head-projection.json').read_text())
    long={(r['budget'],r['slice']):r['named_tuple_upper'] for r in long['rows'] if r['max_runs']==7}
    pop=1019744590233600000
    rows=[]
    for b in (21,23):
        for j in range(len(palettes)):
            low=counts[b,j]
            high=long[b,j] if b==21 else None
            # At total 21, a head >=17 leaves at most four for the tail.
            union=low+high if high is not None else None
            rows.append(dict(budget=b,slice=j,low_head_one_run=low,
                             high_head_at_most_seven_runs=high,
                             joint_upper=union,
                             complement_lower=max(0,pop-union) if union is not None else None))
    out=dict(population=pop,rows=rows,orbit_info=info,shallow_comparisons=len(shallow),
             seconds=round(monotonic()-start,3),scope='Named-color tuple upper, all frames. '
             'Low head uses axis-block normal form of cost <=16 followed by one arbitrary '
             'checkerboard run. At 21 add the >=17-head, <=7-run, <=4-tail family. '
             'At 23 the latter requires a different tail cap, so no joint claim is made.')
    (ROOT/'results/global-checker-joint-named-projection.json').write_text(json.dumps(out,indent=2)+'\n')
    for b in (21,23):
        v=[r['low_head_one_run'] for r in rows if r['budget']==b]
        print(b,'low',round(100*min(v)/pop,6),round(100*max(v)/pop,6))
    v=[r['complement_lower'] for r in rows if r['budget']==21]
    print('joint complement',round(100*min(v)/pop,6),round(100*max(v)/pop,6))
    print(info,'shallow',len(shallow),'seconds',out['seconds'])


if __name__=='__main__':main()
