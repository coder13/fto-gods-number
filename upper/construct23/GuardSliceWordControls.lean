import GuardSliceWords

/-! Mixed-center controls from the pinned corner-tail bank. -/
namespace Fto.Construct23.GuardSliceWordControls
open Fto Fto.Construct23.GuardSliceWords
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardSideCodec
open Fto.Construct23.GuardPatternTransfer

def u0 : List Move := [3, 8, 9, 8, 1]
def v0 : List Move := [3, 15, 6, 7, 5, 1, 12, 6, 4, 14, 9, 13, 14, 11]
def p0 : Slice := ⟨false, fun i => run solved u0 (slot false i)⟩
theorem side0 : sliceMatch p0 (run solved u0) := by
  intro i
  rfl
theorem guard0 : keepsSide p0 u0 v0 := by
  unfold keepsSide p0 u0 v0
  decide +kernel
theorem changed0 : ∃ i : Site, 36 ≤ i.val ∧
    run solved (u0 ++ v0) i ≠ run solved u0 i := by
  decide +kernel
theorem bound0 : legal (run solved (u0 ++ v0)) ∧
    sliceMatch p0 (run solved (u0 ++ v0)) ∧
    within (run solved (u0 ++ v0)) 19 :=
  certificate p0 u0 v0 19 side0 guard0 (by decide)

def u1 : List Move := [3, 8, 9, 8, 1]
def v1 : List Move := [1, 13, 7, 4, 6, 15, 14, 13, 6, 7, 14, 12, 15, 13, 9]
def p1 : Slice := ⟨false, fun i => run solved u1 (slot false i)⟩
theorem side1 : sliceMatch p1 (run solved u1) := by
  intro i
  rfl
theorem guard1 : keepsSide p1 u1 v1 := by
  unfold keepsSide p1 u1 v1
  decide +kernel
theorem changed1 : ∃ i : Site, 36 ≤ i.val ∧
    run solved (u1 ++ v1) i ≠ run solved u1 i := by
  decide +kernel
theorem bound1 : legal (run solved (u1 ++ v1)) ∧
    sliceMatch p1 (run solved (u1 ++ v1)) ∧
    within (run solved (u1 ++ v1)) 20 :=
  certificate p1 u1 v1 20 side1 guard1 (by decide)

#print axioms bound0
#print axioms bound1
end Fto.Construct23.GuardSliceWordControls
