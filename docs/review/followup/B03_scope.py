"""Check the literal selected slices and forced predecessors of B03 without distance assumptions."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'portfolio'))
from check import moves,goals,G,which,select,act,sites,chosen
name,word,scr=(here/'B03.tsv').read_text().split()
def dec(s):return [int(i,16) for i in s]
def play(state,w):
    for i in dec(w):state=act(state,moves[i])
    return state
def inv(p):return bytes(p.index(i) for i in range(len(p)))
y=bytes.fromhex(word)
assert play(goals[0],scr)==y
x0=bytes.fromhex(json.loads((here/'B-selected-controls.json').read_text())[0]['target'])
def apply(x,p,c):return act(c,act(x,p))
assert y in {apply(x0,p,c) for p,c in G}
# Explicitly enumerate 273 spellings, with duplicates merged by full permutation.
identity=bytes(range(60));actions={'':identity}
for j in range(16):actions[format(j,'x')]=moves[j]
for i in range(16):
    for j in range(16):actions[format(i,'x')+format(j,'x')]=act(moves[i],moves[j])
assert len(actions)==273 and len(set(actions.values()))==225
entries={}
for p,c in G:
    t=apply(y,p,c);z=act(t,sites[0])
    if z in chosen:entries.setdefault(t,(p,c,chosen.index(z)))
print('native target orbit',which(y),'named slices',sorted(set(r[2] for r in entries.values())))
assert entries
# Work directly in a named slice frame, with unique literal palette names on both sides.
palette=[set(),set()]
for p,c in G:
    side=int(p[sites[1][0]] in sites[0])
    assert set(p[i] for i in sites[side])==set(sites[0])
    for z in chosen:
        palette[side].add(bytes(c[z[sites[0].index(p[i])]] for i in sites[side]))
assert [len(s) for s in palette]==[6912,6912]
def inT(x,s):return act(x,sites[s]) in palette[s]
def hits(x,s):
    return {p:w for w,p in reversed(list(actions.items())) if inT(act(x,p),s)}
def sig(x):return min(apply(x,p,c) for p,c in G)
rep=sig(y)
out=[]
for i in sorted(set(v[2] for v in entries.values())):
    z,(p,c,j)=next((u,v) for u,v in entries.items() if v[2]==i)
    assert inT(z,0)
    fixed=[]
    for g,w in {p:w for w,p in reversed(list(actions.items()))}.items():
        if len(w)!=2:continue
        x=act(z,inv(g));left=hits(x,0)
        if len(left)>1:continue
        assert left=={g:w} and play(x,w)==z
        right=hits(x,1)
        assert right
        fixed.append(dict(start=x.hex(),only_action=w,all_spellings=[a for a,b in actions.items() if b==g],
                     other_side_count=len(right),escapes=[v for k,v in right.items() if sig(act(x,k))!=rep]))
    assert fixed
    out.append(dict(slice=i,destination=z.hex(),site=p.hex(),color=c.hex(),forced=fixed))
    print('slice',i,'forced predecessors',[(r['only_action'],r['other_side_count'],len(r['escapes'])) for r in fixed])
print('All',len(out),'named representatives checked. No distance inference.')
(here/'B03-forced.json').write_text(json.dumps(out,indent=2)+'\n')
