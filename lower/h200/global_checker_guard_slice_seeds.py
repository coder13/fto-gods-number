"""Find replayable <=21 witnesses in the frozen selected side slices.

This checks individual states from prefixes of existing witnesses. It does
not solve a slice or search new full states. The slice manifest is a frozen
copy of the coordinator's ext12-color.json.
"""
from pathlib import Path
import json,hashlib
from model import moves,frames,solved,group_actions,step,play,undo

ROOT=Path(__file__).resolve().parent
B={3,4,6,7}
S=[sorted(i for f in fs for i in range(36+3*f,39+3*f))
   for fs in (B,set(range(8))-B)]
def inv(p):return bytes(p.index(i) for i in range(60))
def transform(t,p,c):return bytes(c[t[p[i]]] for i in range(60))
def key(t,s):return s,bytes(t[i] for i in S[s])

def main():
    manifest=ROOT/'results/global-checker-guard-selected-slices.json'
    plan=json.loads(manifest.read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    assert len(reps)==24 and len(set(reps))==24
    group=group_actions();lookup={}
    for rid,(s,colors) in enumerate(reps):
        d=dict(zip(S[s],colors));assert len(d)==12
        for gi,(p,c) in enumerate(group):
            t=next(t for t in range(2) if p[S[t][0]] in d)
            k=(t,bytes(c[d[p[i]]] for i in S[t]))
            if k in lookup:assert lookup[k][0]==rid
            else:lookup[k]=(rid,gi)
    sources=[]
    for name in ('single-target','single-target-peaks'):
        for line in (ROOT/f'results/{name}/answers.tsv').read_text().splitlines():
            id,state,word=line.split()
            t=bytes.fromhex(state);w=[int(c,16) for c in word]
            goal=play(t,w);assert goal in frames
            sources.append((name+'/'+id,goal,undo(w)))
    a=json.loads((ROOT/'results/single-target/A23.json').read_text())['result']
    w=[int(c,16) for c in a['scramble']]
    assert play(solved,w)==bytes.fromhex((ROOT/'results/single-target/A.tsv').read_text().split()[1])
    sources.append(('single-target/A',solved,w))
    hits={};tested=0;unique=set()
    def consider(source,goal,w):
        nonlocal tested
        assert len(w)<=21
        t=play(goal,w);tested+=1
        if t in unique:return
        unique.add(t)
        for s in range(2):
            hit=lookup.get(key(t,s))
            if hit is None:continue
            rid,gi=hit;p,c=group[gi];pi,ci=inv(p),inv(c)
            u=transform(t,pi,ci)
            assert key(u,reps[rid][0])==reps[rid]
            # Transport the entire solving word, including its goal frame.
            cm=[moves.index(step(inv(pi),step(m,pi))) for m in moves]
            sol=[cm[m] for m in undo(w)]
            assert len(sol)<=21 and play(u,sol) in frames
            row=dict(slice=rid,source=source,state=u.hex(),
                     solution=''.join(format(m,'x') for m in sol),
                     goal_frame=frames.index(play(u,sol)))
            if rid not in hits or (len(sol),row['state']) < (len(hits[rid]['solution']),hits[rid]['state']):
                hits[rid]=row
    for source,goal,w in sources:
        for n in range(min(21,len(w))+1):consider(source,goal,w[:n])
    # Also try every pair of commuting-to-the-end moves in the A witness.
    source,goal,w=sources[-1]
    for i in range(len(w)):
        for j in range(i+1,len(w)):
            commute=lambda a,b:step(moves[a],moves[b])==step(moves[b],moves[a])
            if not all(commute(w[i],w[k]) for k in range(i+1,len(w)) if k!=j):continue
            if not all(commute(w[j],w[k]) for k in range(j+1,len(w))):continue
            v=[w[k] for k in range(len(w)) if k not in (i,j)]+[w[i],w[j]]
            assert play(goal,v)==play(goal,w)
            if len(v)-2<=21:consider(source+'/commuted',goal,v[:-2])
    return dict(manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),
        source_witnesses=len(sources),tested_prefixes=tested,distinct_states=len(unique),
        selected_named_slice_representatives=len(reps),slices_with_positive_seed=len(hits),
        missing_slices=sorted(set(range(len(reps)))-hits.keys()),
        hits=[hits[i] for i in sorted(hits)],
        scope="Individual <=21 states only; no whole-slice coverage or exclusions.")
if __name__=='__main__':print(json.dumps(main(),indent=2))
