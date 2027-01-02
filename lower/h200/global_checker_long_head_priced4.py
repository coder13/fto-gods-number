"""Extend saved long-head projections to prices 1–4 and longer run counts."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json
import subprocess
import tempfile

from global_checker_guard_slice_seeds import ROOT, S
from global_checker_interleaved_projection import quotient, norm
from global_checker_route import A, B, End
from global_checker_segment_supply import prepare
from model import frames, group_actions


def main():
    start = monotonic()
    _, index, _, _, _ = quotient(0)
    sizes = Counter(index.values())
    plan = json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    palettes = [bytes.fromhex(o['representative']) for r in plan['rows']
                for o in r['color_orbits']]
    group = [(p,c) for p,c in group_actions() if {p[i] for i in S[0]} == set(S[0])]
    assert len(group) == 288
    assert all(__import__('global_checker_guard_slice_seeds').transform(f,p,c) in frames
               for p,c in group for f in frames)
    ids = [index[norm(x)] for x in palettes]
    orbit_sizes = []
    for x in palettes:
        d = dict(zip(S[0],x))
        images = {bytes(c[d[p[i]]] for i in S[0]) for p,c in group}
        assert all(index[norm(y)] == index[norm(x)] for y in images)
        orbit_sizes.append(len(images))
    assert set(orbit_sizes) == {288}
    unique = sorted(set(ids))
    data, _ = prepare(0,[End(A),End(B)])
    data += str(len(unique))+'\n'+' '.join(map(str,unique))+'\n17 21 23 22\n'
    with tempfile.TemporaryDirectory(prefix='fto-priced4-') as td:
        exe = str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_long_head_priced4.cpp'),
                        '-o',exe],check=True,timeout=30)
        raw = subprocess.run([exe],input=data,text=True,capture_output=True,
                             check=True,timeout=45).stdout
    counts = {(int(s),int(k),int(j),int(b),int(e)):int(n)
              for s,k,j,b,e,n in (line.split() for line in raw.splitlines())}
    old = json.loads((ROOT/'results/global-checker-long-head-projection.json').read_text())
    prior = {(r['slice'],r['budget'],r['tail_cap'],r['max_runs']):
             r['partition_tuple_upper'] for r in old['rows']}
    rows = []
    for rid, orbit in enumerate(ids):
        j = unique.index(orbit)
        for budget in (21,23):
            extra = 0
            for k in range(2,budget+1):
                for e in ((3,4) if k<=7 else (1,2,3,4)):
                    n = sum(counts[s,k,j,budget,e] for s in (0,1))
                    assert n % sizes[orbit] == 0
                    extra += (12*n)//orbit_sizes[rid]
                if k<=7:
                    upper = prior[rid,budget,2,k]+extra
                else:
                    upper = prior[rid,budget,2,7]+extra
                rows.append(dict(slice=rid,budget=budget,max_runs=k,upper=upper))
    pop = old['slice_population']
    result = dict(slice_population=pop,rows=rows,seconds=round(monotonic()-start,3),
                  scope='Tuple upper bound for head price >=17, final price 1..4, '
                        'at most max_runs alternating runs, both orders and all frames. '
                        'Prices 1..2 reuse the previous saved bound; 3 and 4 counted separately. '
                        'Named orbit division and native premises as in long-head projection.')
    (ROOT/'results/global-checker-long-head-priced4.json').write_text(json.dumps(result,indent=2)+'\n')
    for b in (21,23):
        for k in (4,5,6,7,8,9,10,12,15,21):
            v=[r['upper'] for r in rows if r['budget']==b and r['max_runs']==k]
            print(b,k,round(100*min(v)/pop,6),round(100*max(v)/pop,6))
    print('seconds',result['seconds'])


if __name__ == '__main__':
    main()
