import Fto.Model

/-! Inserting a turn into a known solution gives a new positive witness.
The new starting state is obtained by reversing the augmented solution
from the same goal. This lemma does not assert that all neighbors arise this way.
-/
namespace Fto.InteriorNeighbor

def back (w : List Move) : List Move := w.reverse.map inverse

theorem inverse_inverse : ∀ m : Move, inverse (inverse m) = m := by
  decide +kernel

theorem cancel (s : State) (m : Move) : step (step s (inverse m)) m = s := by
  simpa only [inverse_inverse] using undo_step s (inverse m)

theorem run_back (s : State) (w : List Move) : run (run s (back w)) w = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    have hb : back (m :: w) = back w ++ [inverse m] := by
      simp [back]
    rw [hb, run_append]
    change run (step (run s (back w)) (inverse m)) (m :: w) = s
    change run (step (step (run s (back w)) (inverse m)) m) w = s
    rw [cancel]
    exact ih s

theorem inserted (g : State) (hg : goal g) (u v : List Move) (m : Move)
    (h : (u ++ m :: v).length ≤ 23) :
    within (run g (back (u ++ m :: v))) 23 := by
  exact ⟨u ++ m :: v, h, by rw [run_back]; exact hg⟩

#print axioms inserted
end Fto.InteriorNeighbor
