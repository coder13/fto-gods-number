import GuardColoredTransport

/-! Concrete controls for the colored-body tail guard. -/
namespace Fto.Construct23.GuardColoredControls
open Fto Fto.Construct23.GuardColoredTransport
open Fto.Construct23.GuardPatternTransfer Fto.Construct23.GuardCostedTransport

def u0 : List Move := [8, 9, 8, 1]
def v0 : List Move := [12, 9, 14, 15, 14, 7, 11, 14, 3, 1, 4]
theorem guard0 : preserves u0 v0 := by
  unfold preserves u0 v0
  decide +kernel
theorem nonlabelled0 : ∃ i : Site, 24 ≤ i.val ∧ pull v0 i ≠ i := by
  decide +kernel
theorem bound0 : legal (run solved (u0 ++ v0)) ∧
    within (run solved (u0 ++ v0)) 15 :=
  solve_colored _ _ _ _ guard0 (generated_fits_colored _ _ guard0) (by decide)

def u1 : List Move := [9, 0, 1, 0]
def v1 : List Move := [12, 9, 14, 15, 14, 7, 11, 14, 3, 1, 4]
theorem guard1 : preserves u1 v1 := by
  unfold preserves u1 v1
  decide +kernel
theorem nonlabelled1 : ∃ i : Site, 24 ≤ i.val ∧ pull v1 i ≠ i := by
  decide +kernel
theorem bound1 : legal (run solved (u1 ++ v1)) ∧
    within (run solved (u1 ++ v1)) 15 :=
  solve_colored _ _ _ _ guard1 (generated_fits_colored _ _ guard1) (by decide)

def u2 : List Move := [8, 9, 8, 1]
def v2 : List Move := [3, 4, 5, 6, 4, 14, 7, 4, 15, 13, 11]
theorem guard2 : preserves u2 v2 := by
  unfold preserves u2 v2
  decide +kernel
theorem nonlabelled2 : ∃ i : Site, 24 ≤ i.val ∧ pull v2 i ≠ i := by
  decide +kernel
theorem bound2 : legal (run solved (u2 ++ v2)) ∧
    within (run solved (u2 ++ v2)) 15 :=
  solve_colored _ _ _ _ guard2 (generated_fits_colored _ _ guard2) (by decide)

#print axioms bound0
#print axioms bound1
#print axioms bound2
end Fto.Construct23.GuardColoredControls
