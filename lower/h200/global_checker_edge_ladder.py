"""Build stabilizer transversals by conjugating a single edge cycle."""
from model import ROOT, identity, play, undo
paths = {}
queue = [[0]]
for w in queue:
    p = play(identity,w)[24:36]
    key = tuple(i-24 for i in p)
    if key in paths:
        continue
    paths[key] = w
    queue.extend([m]+w+list(undo([m])) for m in range(16))
assert len(paths)==440
paths[tuple(range(12))]=[]
script = """import Fto.Lower.EdgeLadder
namespace Fto.Lower.EdgeLadder
set_option maxHeartbeats 6000000
set_option maxRecDepth 4096
"""
fixed=list(reversed(range(10)))
script+=f'theorem stage10 : Bank 1 {fixed} := one _\n'
n=1
for k in reversed(range(10)):
    fixed.pop(0)
    rows={}
    for p,w in paths.items():
        if all(p[i]==i for i in fixed):
            rows.setdefault(p[k],w)
    m=len(rows)
    assert m==12-k
    n*=m
    script+=f"""
def paths{k} (i : Fin {m}) : List Move := (#{list(rows.values())} : Array (List Move))[i.val]!
def target{k} (i : Fin {m}) : Fin 12 := (#{list(rows)} : Array (Fin 12))[i.val]!
theorem stage{k} : Bank {n} {fixed} := by
  exact extend (probe:={k}) paths{k} target{k} (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage{k+1}
"""
script+="""
#print axioms stage0
end Fto.Lower.EdgeLadder
"""
(ROOT/'lean/Fto/Lower/EdgeLadderData.lean').write_text(script)
