"""Extend all subsequences of the boundary1 witness by one turn."""
from collections import defaultdict,Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
H200=HERE.parents[1]
sys.path.insert(0,str(H200))
from model import frames,group_actions,moves,play,undo
from global_checker_guard_slice_seeds import S,transform,inv
from global_checker_interleaved_fiber import proj
from global_checker_unseamed_three_run import act
from inverse_six_test import conjugate
from extend23 import check

def main():
    witness=json.loads((HERE/'mapped-witness.json').read_text())
    sol=[int(c,16) for c in witness['solution']]
    frame=frames[witness['goal_frame']]
    word=undo(sol)
    assert play(frame,word).hex()==witness['original'] and len(word)==21
    plan=json.loads((H200/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    group=group_actions();lookup={}
    for rid,(s,pal) in enumerate(reps):
        d=dict(zip(S[s],pal))
        for gi,(p,c) in enumerate(group):
            t=next(t for t in range(2) if p[S[t][0]] in d)
            k=(t,bytes(c[d[p[i]]] for i in S[t]))
            if k in lookup:assert lookup[k][0]==rid
            else:lookup[k]=(rid,gi)
    pred=defaultdict(list)
    for (s,pal),(rid,gi) in lookup.items():
        for m in range(16):
            before=act(pal,proj(moves[m^8],S[s]))
            pred[s,before].append((m,rid,gi))
    maps=[(inv(p),inv(c)) for p,c in group]
    baseline={}
    for name in ('global-checker-guard-slice-witnesses.tsv.gz',
                 '../center-fibers-audit/boundary1/subsequence-witnesses.tsv.gz'):
        path=H200/'results'/name
        if name.startswith('..'):path=HERE/'subsequence-witnesses.tsv.gz'
        with gzip.open(path,'rt') as f:
            for line in f:
                rid,x,w=line.split();key=int(rid),bytes.fromhex(x)
                baseline[key]=min(baseline.get(key,99),len(w))
    best={};visits=matches=0
    def visit(x,w,offset):
        nonlocal visits,matches
        visits+=1
        if len(w)<21:
            for s in range(2):
                for m,rid,gi in pred.get((s,bytes(x[i] for i in S[s])),()):
                    matches+=1
                    p,c=maps[gi]
                    y=transform(play(x,[m]),p,c)
                    assert bytes(y[i] for i in S[reps[rid][0]])==reps[rid][1]
                    key=rid,y
                    if key not in best or len(w)+1<len(best[key][0]):
                        best[key]=(w+(m,),gi)
        for j in range(offset,len(word)):
            m=word[j]
            visit(play(x,[m]),w+(m,),j+1)
    visit(frame,(),0)
    assert visits==2**21
    @lru_cache(None)
    def move_map(gi):return conjugate(maps[gi][0])
    hist=Counter();new=shorter=0;h=sha256()
    out=HERE/'subsequence-extended-witnesses.tsv.gz'
    with out.open('wb') as file,gzip.GzipFile(fileobj=file,mode='wb',mtime=0) as gz:
        for (rid,y),(w,gi) in sorted(best.items()):
            cost=len(w);old=baseline.get((rid,y),99)
            if cost>=old:continue
            if old==99:new+=1
            else:shorter+=1
            hist[cost]+=1
            cm=move_map(gi)
            solution=[cm[m] for m in undo(w)]
            check(y,solution,21)
            raw=f'{rid}\t{y.hex()}\t'+''.join(format(m,'x') for m in solution)+'\n'
            h.update(raw.encode());gz.write(raw.encode())
    return dict(subsequences=visits,matching_extensions=matches,distinct_named_states=len(best),
        baseline_states=len(baseline),new=new,shorter=shorter,improved_cost_histogram=dict(sorted(hist.items())),
        sha256=h.hexdigest(),scope='All subsequences of the boundary1 21-turn scramble followed '
        'by one move, transported to named slice representatives. Dual replay of improvements. '
        'Baseline is the guard-slice bank plus the unextended subsequence bank only.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
