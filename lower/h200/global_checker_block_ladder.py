"""Generate small transversals for the B-face edge stabilizer."""
from model import play,identity,ROOT
faces = [3,4,7,6]
gens = [(a,b,a+8,b+8) for a in faces for b in faces if a!=b]
actions=[play(identity,w) for w in gens]
assert all(p[24:36]==identity[24:36] for p in actions)
paths={identity[:24]:[]}
queue=list(paths)
for p in queue:
    for k,q in enumerate(actions):
        x=q[:24].translate(p+bytes(232))
        if x not in paths:paths[x]=paths[p]+[k];queue.append(x)
assert len(paths)==11520
tips=[0,2,4,6,9,11,13,15,16,18,20,22]
fixed=[]
script='''import Fto.Lower.BlockLadder
namespace Fto.Lower.BlockLadder
set_option maxHeartbeats 6000000
set_option maxRecDepth 4096
'''
stages=[]
for k,n in zip([0,2,4,6,8],[12,10,8,6,2]):
    rows={}
    for p,w in paths.items():rows.setdefault(tips.index(p[tips[k]]),w)
    assert len(rows)==n
    script+=f'''
def paths{k} (i : Fin {n}) : List (Fin 12) := (#{list(rows.values())} : Array (List (Fin 12)))[i.val]!
def target{k} (i : Fin {n}) : Fin 12 := (#{list(rows)} : Array (Fin 12))[i.val]!
'''
    stages.append((k,n,fixed))
    paths={p:w for p,w in paths.items() if p[tips[k]]==tips[k]}
    fixed=[k]+fixed
script+=f'theorem stageEnd : Bank 1 {fixed} := one _\n'
prev='End'
total=1
for k,n,fs in reversed(stages):
    total*=n
    script+=f'''
theorem stage{k} : Bank {total} {fs} := by
  exact extend (probe:={k}) (paths{k}) (target{k}) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage{prev}
'''
    prev=k
script+='''
#print axioms stage0
end Fto.Lower.BlockLadder
'''
(ROOT/'lean/Fto/Lower/BlockLadderData.lean').write_text(script)
