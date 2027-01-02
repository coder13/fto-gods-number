"""Emit a full edge audit; optionally regenerate Lean row validation."""
from global_checker_swap_stripes import rows,btrits,trits,identity,play,solved,rotations,ROOT,EXCLUDED
from model import require,group_actions
from pathlib import Path
import sys
path=Path(__file__).with_name('results')/'global-fresh-stripes.tsv'
data=[tuple(int(x,0) for x in line.split()) for line in path.read_text().splitlines()]
require(len(data)==206,'row count')
def send(x):
    sys.stdout.buffer.write(bytes(i-24 for i in x[24:36]))
def emit():
    for r in rotations:send(r)
    for i in range(81):send(play(identity,btrits(i)))
    for p,c in group_actions():send(p);send(c)
    for x,_,_ in rows():send(x)
    for i,j,k,a,d,bits in data:
        require(0<bits<2**81,'trit mask')
        send(play(solved,[i,j,k]+trits(a)))
        sys.stdout.buffer.write(bytes(1+int(t in EXCLUDED) if bits>>t&1 else 0 for t in range(81)))
def lean():
    print('''import Fto.Lower.NearReverse
namespace Fto.Lower.FreshStripes
open NearRectangle
set_option maxRecDepth 8000
set_option maxHeartbeats 4000000
def selected : List (Input × Bool) := [''')
    print(',\n'.join(f'  (⟨{i},{j},{k},{a}⟩,{str(bool(d)).lower()})' for i,j,k,a,d,_ in data))
    print(''']
def ok (r : Input × Bool) : Bool :=
  if r.2 then decide (valid r.1) else NearReverse.check r.1
theorem verified : selected.all ok = true := by decide +kernel
theorem covered (r : Input × Bool) (h : r ∈ selected) :
    RegionMass.HasMass (piece r.1) (11519*933088) ∧ RegionMass.Sound (piece r.1) 23 := by
  have a := List.all_eq_true.mp verified r h
  unfold ok at a
  split at a
  · have b := single r.1 (of_decide_eq_true a)
    exact ⟨b.1,b.2.1⟩
  · have b := bySeparation r.1 (NearReverse.accepted r.1 a)
    exact ⟨b.1,b.2.1⟩
#print axioms covered
end Fto.Lower.FreshStripes''')
if __name__=='__main__':
    if sys.argv[1:]==['lean']:lean()
    else:emit()
