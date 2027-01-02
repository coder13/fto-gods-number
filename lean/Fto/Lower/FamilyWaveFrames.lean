import Fto.Lower.Batch
import Fto.Symmetry

/-! With edges free, one reverse replay represents all twelve solved frames.
With edges fixed, the replay must use the unique compatible frame, if any. -/
namespace Fto.Lower.FamilyWaveFrames

open Orbit

def labelAction (r : Fin 12) : Symmetry.Index :=
  ([(0,0),(10,34),(11,37),(2,2),(1,5),(5,16),(9,18),(4,24),
    (3,1),(7,25),(8,6),(6,9)] : List Symmetry.Index).getD r.val (0,0)

set_option maxHeartbeats 30000000
set_option maxRecDepth 10000

private theorem tables : ∀ (r : Fin 12) (i : Site),
    Symmetry.pos (labelAction r) i = i ∧
    Symmetry.col (labelAction r) (solved i) = frame r i := by decide +kernel

theorem replay (r : Fin 12) (w : List Move) :
    Symmetry.act (labelAction r) (run solved w) = run (frame r) w := by
  have comm (x : State) : Symmetry.act (labelAction r) (run x w) =
      run (Symmetry.act (labelAction r) x) w := by
    induction w generalizing x with
    | nil => rfl
    | cons m u ih =>
      have h : Symmetry.act (labelAction r) (step x m) =
          step (Symmetry.act (labelAction r) x) m := by
        funext i
        simp only [Symmetry.act, step, (tables r _).1]
      exact (ih (step x m)).trans (congrArg (fun y => run y u) h)
  have goalEq : Symmetry.act (labelAction r) solved = frame r := by
    funext i
    unfold Symmetry.act
    rw [(tables r i).1]
    exact (tables r i).2
  rw [comm, goalEq]

theorem allStarts (x : State) (w : List Move) :
    goal (run x w) ↔ ∃ r, x = Symmetry.act (labelAction r) (run solved (undo w)) := by
  change (∃ r, run x w = frame r) ↔ _
  apply exists_congr
  intro r
  rw [replay, run_eq]

theorem oneOrbit (r : Fin 12) (w : List Move) :
    From (· = run solved (undo w)) (run (frame r) (undo w)) := by
  rw [← replay]
  exact Symmetry.generated (Symmetry.legal_labels ⟨undo w,rfl⟩) _

private theorem distinguish : ∀ r s, frame r 24 = frame s 24 → r = s := by decide +kernel

theorem fixedBody {x y : State} {w : List Move} {r s : Fin 12}
    (h : body x = body y) (a : run x w = frame r) (b : run y w = frame s) :
    r = s ∧ x = y := by
  have k := congrArg (fun z => run z w) h
  change run (body x) w = run (body y) w at k
  rw [← body_run, ← body_run, a, b] at k
  have e := distinguish r s (congrFun k 24)
  subst s
  exact ⟨rfl, ((run_eq _ _ _).mp a).trans ((run_eq _ _ _).mp b).symm⟩

#print axioms allStarts
#print axioms oneOrbit
#print axioms fixedBody
end Fto.Lower.FamilyWaveFrames
