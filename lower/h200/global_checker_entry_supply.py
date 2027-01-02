"""Bound whole named slices reached by short entries and one checkerboard."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json,struct,subprocess,tempfile
from global_checker_guard_slice_seeds import S
from global_checker_route import A,B
from global_checker_fixed13_ceiling import normal_counts
from model import moves,rotations,frames,solved,allow,step

ROOT=Path(__file__).resolve().parent
POP=1019744590233600000
H=933120

def pack(z):return sum(v<<(2*i) for i,v in enumerate(z))

def main():
    start=monotonic()
    sites=S[0];idx={v:i for i,v in enumerate(sites)}
    colors=sorted({solved[i] for i in sites})
    assert len(colors)==4
    perms=[[idx[m[i]] for i in sites] for m in moves]
    assert all({m[i] for i in sites}==set(sites) for m in moves+rotations)
    assert all({f[i] for i in sites}==set(colors) for f in frames)
    for r in rotations:
        ri=bytes(r.index(i) for i in range(60))
        assert step(step(solved,r),ri)==solved
        assert all(step(ri,step(m,r)) in moves for m in moves)
    def act(z,p):return bytes(z[i] for i in p)
    def orbit(z,faces):
        seen={z};q=[z]
        for x in q:
            for f in faces:
                y=act(x,perms[f])
                if y not in seen:seen.add(y);q.append(y)
        return seen
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets=[bytes(colors.index(v) for v in bytes.fromhex(o['representative']))
             for r in plan['rows'] for o in r['color_orbits']]
    assert len(targets)==24
    initial=bytes(colors.index(solved[i]) for i in sites)
    invrot=[[idx[r.index(i)] for i in sites] for r in rotations]
    # Each orbit is a palette orbit under the indicated full checkerboard.
    orbcache={};orbits={}
    for sid,z in enumerate(targets):
        assert sorted(z)==sorted(initial)
        for side,faces in enumerate((A,B)):
            k=(side,z)
            if k not in orbcache:
                o=orbit(z,faces)
                for y in o:orbcache[side,y]=o
            o=orbcache[k]
            assert H%len(o)==0
            orbits[sid,side]=o
    payload=' '.join(map(str, [v for p in perms for v in p]+list(allow)+list(initial)))
    with tempfile.TemporaryDirectory(prefix='fto-entry-supply-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_entry_supply.cpp'),
                        '-o',exe],check=True,timeout=30)
        raw=subprocess.run([exe],input=payload.encode(),stdout=subprocess.PIPE,
                           check=True,timeout=60).stdout
    rec=struct.Struct('<IQQQQQQ')
    assert len(raw)==369600*rec.size
    counts={k:(b,c,d,e,f) for k,a,b,c,d,e,f in rec.iter_unpack(raw)}
    shallow={k:a for k,a,b,c,d,e,f in rec.iter_unpack(raw)}
    n=normal_counts(15)
    assert tuple(sum(v[i] for v in counts.values()) for i in range(3))==tuple(
        sum(n[:d+1]) for d in (10,12,13))
    # Independent shallow projected walk check, including the grammar.
    brute=Counter()
    def visit(z,last,d):
        brute[pack(z)]+=1
        if d==3:return
        for m,p in enumerate(perms):
            if last is None or allow[16*last+m]:visit(act(z,p),m,d+1)
    visit(initial,None,0)
    assert sum(brute.values())==sum(n[:4])
    assert all(shallow[k]==brute[k] for k in shallow)
    # All shallow words also appear in each of the larger cumulative counts.
    assert all(v<=counts[k][0]<=counts[k][1]<=counts[k][2]<=counts[k][3]<=counts[k][4] for k,v in brute.items())
    rows=[]
    for sid in range(24):
        byside=[]
        for side in (0,1):
            o=orbits[sid,side];q=len(o)
            roots=[0]*5
            for r in invrot:
                for z in o:
                    v=counts[pack(act(z,r))]
                    for j in range(5):roots[j]+=v[j]
            size=H//q
            # One root through 12 buys an entire block at 23. At 21 a
            # specified pair of distinct <=12 entries can buy a block.
            # Allowing <=10 single roots plus <=12 pairs yields the last cap.
            cap23=min(POP,roots[1]*size)
            cap21single=min(POP,roots[0]*size)
            cap21mixed=min(POP,((roots[1]+roots[0])//2)*size)
            cap23mixed=min(POP,((roots[2]+roots[1])//2)*size)
            unrestricted={str(d):min(POP,r*size) for d,r in zip((10,12,13,14,15),roots)}
            byside.append(dict(palette_orbit=q,states_per_block_in_slice=size,
                root_word_upper=dict(zip(('10','12','13','14','15'),roots)),
                one_root_23=cap23,one_root_21=cap21single,
                one_le12_or_two_le13_23=cap23mixed,any_roots_by_depth=unrestricted,
                one_le10_or_two_le12_21=cap21mixed))
        def both(key):
            return min(POP,sum(v[key] for v in byside))
        upper={str(d):min(POP,sum(v['any_roots_by_depth'][str(d)] for v in byside))
               for d in (10,12,13,14,15)}
        rows.append(dict(slice=sid,sides=byside,union_upper_by_root_depth=upper,
            union_upper_one12_or_two13_at23=both('one_le12_or_two_le13_23'),
            union_upper_one10_or_two12_at21=both('one_le10_or_two_le12_21')))
    out=dict(population=POP,subgroup_order=H,rows=rows,
        seconds=round(monotonic()-start,3),
        scope='Upper bounds for one checkerboard block per entry, all 12 frames. '
              'Projected normalized words overcount distinct roots. Mixed 21 cap '
              'assumes each certified block has one <=10 root or two distinct '
              '<=12 roots. Both checkerboard sides are separate bounds.')
    (ROOT/'results/global-checker-entry-supply.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(seconds=out['seconds'],rows=len(rows),
        max_one_side_23=max(s['one_root_23'] for r in rows for s in r['sides']),
        max_one_side_mixed21=max(s['one_le10_or_two_le12_21'] for r in rows for s in r['sides'])),indent=2))
if __name__=='__main__':main()
