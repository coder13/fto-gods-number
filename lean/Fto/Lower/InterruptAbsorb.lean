import Fto.Model

/-! Absorb the first setup turn into the one-interruption suffix. -/
namespace Fto.Lower.InterruptAbsorb
open Fto

set_option maxHeartbeats 8000000 in
theorem double_src : ∀ (m : Move) (i : Site),
    src m (src m i) = src (inverse m) i := by decide +kernel

theorem double_step (s : State) (m : Move) :
    step (step s m) m = step s (inverse m) := by
  funext i
  exact congrArg s (double_src m i)

theorem absorb_same (s : State) (h : List Move) (a : Move) :
    run s ((h ++ [a]) ++ [a]) = run s (h ++ [inverse a]) := by
  simp only [run_append]
  change step (step (run s h) a) a = step (run s h) (inverse a)
  exact double_step _ _

theorem absorb_inverse (s : State) (h : List Move) (a : Move) :
    run s ((h ++ [inverse a]) ++ [a]) = run s h := by
  simp only [run_append]
  change step (step (run s h) (inverse a)) a = run s h
  have invinv : inverse (inverse a) = a :=
    (show ∀ m : Move, inverse (inverse m) = m by decide +kernel) a
  have hstep := undo_step (run s h) (inverse a)
  rw [invinv] at hstep
  exact hstep

#print axioms absorb_same
#print axioms absorb_inverse
end Fto.Lower.InterruptAbsorb
