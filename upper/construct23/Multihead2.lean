import MultiheadBlocks
namespace Fto.Construct23.Multihead2
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000000
def a : State := run (frame 8) [3,13,10,3,14,0,3,13,3,7,0,6,13]
def b : State := run (frame 8) [3,13,10,3,14,0,3,13,3,15,0,6,15,13]
def table : List (List Shift × List Shift) := [
  ([5,0,7,2,1,4,5,3,0,3,0],[2,0,2,4,3,6,0,5,0]),
  ([6,0,5,3,2,4,6,1,0,1,0],[1,6,1,4,3,1,4,1,0]),
  ([6,5,2,3,4,1,6,1,0,1,0],[3,6,0,5,2,0,6,4]),
  ([1,7,4,3,2,5,0,7,0,1,0],[0,3,6,5,3,0,5,6]),
  ([1,7,1,4,2,3,5,7,0,1,0],[2,0,3,2,0,6,5,3,4]),
  ([7,5,7,5,0,5,3,6,4,1,0],[3,5,0,3,1,6,4,1,0]),
  ([7,0,5,0,6,0,1,2,3,1,0],[1,2,1,4,2,5,2,4]),
  ([6,3,6,0,6,3,2,3,6,1,0],[6,3,5,2,3,1,3,4,1]),
  ([6,3,2,3,6,1,6,3,6,1,0],[1,3,6,1,4,7,0,2,0]),
  ([6,4,1,6,0,5,6,1,0,1,0],[7,1,6,7,1,0,7,2,0]),
  ([6,4,1,2,3,1,2,7,0,1,0],[7,1,7,1,7,2,1,0]),
  ([6,7,5,6,7,2,7,6,0,1,0],[1,2,5,7,1,0,3,5,0]),
  ([1,6,7,1,3,0,1,6,0,1,0],[0,5,6,5,0,5,0,6,1]),
  ([5,0,1,6,7,6,1,0,3,1,0],[6,4,6,7,1,0,3,1]),
  ([7,0,1,2,7,2,4,1,7,1,0],[5,2,4,5,2,0,5,0]),
  ([1,6,5,7,2,5,3,6,0,1,0],[6,7,4,1,7,1,7,1]),
  ([7,0,5,2,7,2,0,1,7,1,0],[0,3,2,4,1,7,2]),
  ([1,6,3,4,2,7,4,6,0,1,0],[4,7,5,4,5,3,6,4,1]),
  ([7,6,0,2,1,0,7,1,0,1,0],[7,2,0,5,3,2,3,1,2]),
  ([7,6,3,6,7,5,6,7,0,1,0],[7,5,6,7,1,0,2,0]),
  ([7,1,0,2,1,6,7,1,0,1,0],[1,7,2,5,2,7,1,2]),
  ([3,4,2,4,2,4,1,2,4,1,0],[3,5,6,0,7,0,2,3,0]),
  ([2,5,3,0,3,6,7,0,2,1,0],[3,5,7,4,5,2,3,5,0]),
  ([6,7,5,4,3,6,3,1,0,1,0],[2,1,0,7,4,7,0]),
  ([5,2,5,0,5,2,3,5,0,1,0],[0,1,7,6,0,1,7,1,0]),
  ([5,2,5,2,5,3,2,5,3,1,0],[4,1,7,2,4,5,6]),
  ([7,2,5,3,6,5,7,1,0,1,0],[1,3,4,2,5,6,4,3,0]),
  ([3,4,2,3,4,2,4,2,4,1,0],[3,6,1,0,7,0,7,2,0]),
  ([7,4,6,3,4,2,7,1,0,1,0],[4,7,1,4,3,4,1,7]),
  ([5,2,3,5,0,5,3,5,0,1,0],[7,2,5,7,5,4,3,5,0]),
  ([6,4,5,2,4,1,6,3,0,3,0],[2,4,3,4,2,7,4,7]),
  ([6,3,4,7,5,7,0,5,0,1,0],[2,3,4,7,5,7,2])
]
theorem table_size : table.length = 32 := by decide +kernel
theorem bridge : run a [12,11,6,3,14,4] = b := by
  funext p
  exact (by decide +kernel : ∀ j : Site, run a [12,11,6,3,14,4] j = b j) p
theorem bridge_B : ∀ m ∈ [12,11,6,3,14,4], onB m := by decide +kernel
theorem checked : ∀ i : Fin 32,
      let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
      let xy := table[i.val]'(by rw [table_size]; exact i.isLt)
      (∀ j : Tip, cWord xy.1 j = Shell.perm p.1 j) ∧ eWord xy.1 = p.2 ∧
      xy.2.length + ([3,13,10,3,14,0,3,13,3,15,0,6,15,13] : List Move).length ≤ 23 ∧
      (∀ j : Site, run a (xy.1.map bmove) j = run b (xy.2.map bmove) j) := by
  decide +kernel
theorem repairs_checked : repairs a b ([3,13,10,3,14,0,3,13,3,15,0,6,15,13] : List Move).length :=
  repairs_of_table a b _ table table_size (fun i =>
    ⟨funext (checked i).1, (checked i).2.1, (checked i).2.2.1,
      funext (checked i).2.2.2⟩)
theorem full_orbit (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run a w) 23 :=
  covered 8 [3,13,10,3,14,0,3,13,3,7,0,6,13] 8 [3,13,10,3,14,0,3,13,3,15,0,6,15,13] (by decide) repairs_checked w hw
#print axioms full_orbit
end Fto.Construct23.Multihead2
