"""Select one cheapest literal head per native block with cost <=12."""
from collections import defaultdict
from pathlib import Path
import gzip
d=Path(__file__).resolve().parent
groups=defaultdict(list)
for line in gzip.decompress((d/'prefix1053-heads.tsv.gz').read_bytes()).decode().splitlines():
    cut,key,r,w=line.split()
    groups[int(cut),int(key)].append((int(r),w))
selected=[]
for (cut,key),hs in sorted(groups.items()):
    r,w=min(hs,key=lambda v:(len(v[1]),v[0],v[1]))
    if len(w)<=12:
        # The native verifier defines its block root as the first input head.
        # Do not silently substitute an aligned but different arrival.
        assert (r,w)==hs[0]
        selected.append((cut,key,r,w))
assert len(groups)==1053 and len(selected)==136
(d/'short1053.tsv').write_text(''.join(f'{c}\t{k}\t{r}\t{w}\n' for c,k,r,w in selected))
def moves(w): return '['+','.join(str(int(x,16)) for x in w)+']'
rows=',\n  '.join(f'⟨{c},{k},{r},{moves(w)}⟩' for c,k,r,w in selected)
(d.parent/'Prefix1053Short.lean').write_text('''import ElevenBlocks
namespace Fto.Construct23.Prefix1053Short
open Fto Fto.Construct23.CheckerSideSwap Fto.Construct23.ElevenBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

structure Seed where
  cut : Nat
  key : Nat
  frameId : Fin 12
  head : List Move
  deriving DecidableEq

def seeds : List Seed := [
  '''+rows+'''
]

theorem seed_count : seeds.length = 136 := by decide +kernel
theorem costs : ∀ p ∈ seeds, p.head.length ≤ 12 := by decide +kernel
theorem labels_unique : (seeds.map fun p => (p.cut,p.key)).Nodup := by decide +kernel

/-- Each selected physical head covers every B-only continuation.
    Native block labels are metadata, not a Lean disjointness proof. -/
theorem covered (p : Seed) (hp : p ∈ seeds)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (frame p.frameId) p.head) w) 23 := by
  apply tail_covered _ (frame_goal _) (frame_bounded _) _ _ hw
  have h := costs p hp
  omega

#print axioms covered
end Fto.Construct23.Prefix1053Short
''')
