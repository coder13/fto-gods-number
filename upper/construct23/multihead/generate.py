"""Generate finite Lean certificates. Lean checks every action and full endpoint."""
from pathlib import Path
import ast
root=Path(__file__).resolve().parent
bridges=[line.split() for line in (root/'bridges.tsv').read_text().splitlines()]
shell=[line.split() for line in (root/'shell.tsv').read_text().splitlines()]
# Index of each shell row in Fto.Shell.tails, computed by ProbeMulti.lean.
indices=[23,4,3,9,10,17,15,12,31,29,24,20,18,26,28,19,1,2,11,22,6,21,14,13,16,5,7,8,27,25,0,30]
shift=dict(zip('3476bcfe',range(8)))
def moves(s): return '['+','.join(str(int(c,16)) for c in s)+']'
def shifts(s): return '['+','.join(str(shift[c]) for c in s)+']'
for n,(_,key,r,h,t,k,delta) in enumerate(bridges):
    pairs=[(x,y) for tag,x,y in shell if tag==key]
    assert len(pairs)==len(indices)==32 and sorted(indices)==list(range(32))
    byidx=dict(zip(indices,pairs))
    table='[\n  '+',\n  '.join('('+shifts(byidx[i][0])+','+shifts(byidx[i][1])+')' for i in range(32))+'\n]'
    out=f'''import MultiheadBlocks
namespace Fto.Construct23.Multihead{n}
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000
def a : State := run (frame {r}) {moves(h)}
def b : State := run (frame {t}) {moves(k)}
def table : List (List Shift × List Shift) := {table}
theorem table_size : table.length = 32 := by decide +kernel
theorem bridge : run a {moves(delta)} = b := by
  funext p
  exact (by decide +kernel : ∀ j : Site, run a {moves(delta)} j = b j) p
theorem bridge_B : ∀ m ∈ {moves(delta)}, onB m := by decide +kernel
theorem checked : ∀ i : Fin 32,
      let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
      let xy := table[i.val]'(by rw [table_size]; exact i.isLt)
      (∀ j : Tip, cWord xy.1 j = Shell.perm p.1 j) ∧ eWord xy.1 = p.2 ∧
      xy.2.length + ({moves(k)} : List Move).length ≤ 23 ∧
      (∀ j : Site, run a (xy.1.map bmove) j = run b (xy.2.map bmove) j) := by
  decide +kernel
theorem repairs_checked : repairs a b ({moves(k)} : List Move).length :=
  repairs_of_table a b _ table table_size (fun i =>
    ⟨funext (checked i).1, (checked i).2.1, (checked i).2.2.1,
      funext (checked i).2.2.2⟩)
theorem full_orbit (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a w) 23 :=
  covered {r} {moves(h)} {t} {moves(k)} (by decide) repairs_checked w hw
#print axioms full_orbit
end Fto.Construct23.Multihead{n}
'''
    (root.parent/f'Multihead{n}.lean').write_text(out)
