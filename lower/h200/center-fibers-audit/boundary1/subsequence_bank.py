"""Enumerate subsequences of the newly verified boundary1 solution."""
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
sys.path.insert(0,str(H200))
from model import frames,group_actions,moves,play,undo
from global_checker_guard_slice_seeds import S,transform,inv
from extend23 import check,rename

def main():
    witness=json.loads((HERE/'mapped-witness.json').read_text())
    source=bytes.fromhex(witness['original'])
    sol=[int(c,16) for c in witness['solution']]
    frame=check(source,sol,21)
    word=undo(sol)
    assert len(word)==21 and play(frame,word)==source
    plan=json.loads((H200/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    group=group_actions();lookup={}
    for rid,(s,pal) in enumerate(reps):
        d=dict(zip(S[s],pal))
        for gi,(p,c) in enumerate(group):
            t=next(t for t in range(2) if p[S[t][0]] in d)
            key=(t,bytes(c[d[p[i]]] for i in S[t]))
            if key in lookup:assert lookup[key][0]==rid
            else:lookup[key]=(rid,gi)
    maps=[(inv(p),inv(c)) for p,c in group]
    best={};visits=0;hits=0
    def visit(x,w,offset):
        nonlocal visits,hits
        visits+=1
        for s in range(2):
            hit=lookup.get((s,bytes(x[i] for i in S[s])))
            if hit is None:continue
            rid,gi=hit;hits+=1
            p,c=maps[gi]
            y=transform(x,p,c)
            assert bytes(y[i] for i in S[reps[rid][0]])==reps[rid][1]
            key=rid,y
            if key not in best or len(w)<len(best[key][0]):
                best[key]=(w,gi)
        for j in range(offset,len(word)):
            m=word[j]
            visit(play(x,[m]),w+(m,),j+1)
    visit(frame,(),0)
    assert visits==2**21
    baseline=set()
    with gzip.open(H200/'results/global-checker-guard-slice-witnesses.tsv.gz','rt') as f:
        for line in f:
            rid,x,_=line.split()
            baseline.add((int(rid),bytes.fromhex(x)))
    rows=[];hist={}
    for (rid,y),(w,gi) in sorted(best.items()):
        p,_=maps[gi]
        solution=rename(p,undo(w))
        assert len(solution)==len(w) and play(y,solution) in frames
        check(y,solution,21)
        hist[len(w)]=hist.get(len(w),0)+1
        rows.append(f'{rid}\t{y.hex()}\t'+''.join(format(m,'x') for m in solution)+'\n')
    raw=''.join(rows).encode()
    (HERE/'subsequence-witnesses.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    return dict(subsequences=visits,matching_visits=hits,distinct_named_states=len(best),
        baseline_states=len(baseline),overlap_baseline=len(best.keys()&baseline),
        new_vs_named_baseline=len(best.keys()-baseline),cost_histogram=hist,
        sha256=sha256(raw).hexdigest(),
        scope='All subsequences of one 21-turn witness, transported to the 24 named '
              'slice representatives. Every retained word dual-replayed. Baseline is '
              'global-checker-guard-slice-witnesses.tsv.gz only.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
