"""Price-aware upper bounds for any short prefix and two checkerboard runs."""
import json,struct,subprocess,tempfile
from pathlib import Path
from time import monotonic
from global_checker_entry_supply import ROOT,POP,pack
from global_checker_guard_slice_seeds import S
from global_checker_route import A,B,End
from global_checker_interleaved_fiber import inv,proj
from model import moves,frames,solved,allow
from global_checker_fixed13_ceiling import normal_counts

def main():
    start=monotonic()
    s=S[0];ix={v:i for i,v in enumerate(s)}
    colors=sorted({solved[i] for i in s})
    initial=bytes(colors.index(solved[i]) for i in s)
    perms=[bytes(ix[m[i]] for i in s) for m in moves]
    frame_maps=[]
    for f in frames:
        mapping={}
        for a,b in zip(initial,(colors.index(f[i]) for i in s)):
            assert a not in mapping or mapping[a]==b
            mapping[a]=b
        assert sorted(mapping.values())==list(range(4))
        frame_maps.append(bytes(mapping[i] for i in range(4)))
    targets=[bytes(colors.index(v) for v in bytes.fromhex(o['representative']))
       for r in json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())['rows']
       for o in r['color_orbits']]
    a,b=End(A),End(B)
    assert all(proj(p,s)==bytes(range(12)) for p in a.trit+b.core)
    assert len({proj(p,s) for p in b.trit})==81
    with tempfile.TemporaryDirectory(prefix='fto-paid-pair-bound-') as td:
        td=Path(td);exe=td/'words';bound=td/'bound'
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_entry_supply.cpp'),'-o',str(exe)],check=True,timeout=30)
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_paid_pair_bound.cpp'),'-o',str(bound)],check=True,timeout=30)
        payload=' '.join(map(str,[v for p in perms for v in p]+list(allow)+list(initial)))
        raw=subprocess.run([str(exe),'--depths'],input=payload.encode(),capture_output=True,check=True,timeout=60).stdout
        assert len(raw)==369600*(4+16*8)
        (td/'counts').write_bytes(raw)
        sums=[0]*16
        for _,*vs in struct.iter_unpack('<I16Q',raw):
            for d,v in enumerate(vs):sums[d]+=v
        assert sums==normal_counts(15)
        cfg=b''.join(frame_maps)+b''.join(targets)
        cfg+=b''.join(inv(proj(p,s)) for p in a.core)
        cfg+=b''.join(inv(proj(p,s)) for p in b.trit)
        cfg+=bytes(a.depth)+bytes(b.depth)
        (td/'config').write_bytes(cfg)
        p=subprocess.run([str(bound),str(td/'config'),str(td/'counts')],
                         capture_output=True,text=True,check=True,timeout=60)
    rows=[dict(slice=i,orders={}) for i in range(24)]
    for line in p.stdout.splitlines():
        sid,order,budget,*v=map(int,line.split())
        assert len(v)==15 and v==sorted(v)
        rows[sid]['orders'].setdefault(('AB','BA')[order],{})[str(budget)]=v
    for r in rows:
        r['union_upper']={str(b):[min(POP,sum(r['orders'][o][str(b)][d] for o in ('AB','BA')))
                                 for d in range(15)] for b in (21,23)}
    result=dict(population_per_slice=POP,prefix_depth_max=14,rows=rows,
        seconds=round(monotonic()-start,3),
        scope='Upper bound on arbitrary normalized prefix followed by one A and one B '
              'in either order, priced by exact native endpoint distances. All 12 frames. '
              'Counts tuples with multiplicity and ignores other sites; not unrestricted distance.')
    (ROOT/'results/global-checker-paid-pair-bound.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(seconds=result['seconds'],max_union_percent={str(b):[
        round(max(r['union_upper'][str(b)][d] for r in rows)/POP*100,6)
        for d in range(15)] for b in (21,23)}),indent=2))
if __name__=='__main__':main()
