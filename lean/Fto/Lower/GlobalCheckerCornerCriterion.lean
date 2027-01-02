import Fto.HA

/-! Two aligned checkerboard entries with different nonexceptional corner
actions cover an entire orbit with ten turns remaining. -/
namespace Fto.Lower.GlobalCheckerCornerCriterion
open Fto.Algebra

def exceptional (f : Tip → Tip) := f = id ∨ f = Fto.Algebra.flip

theorem square {f : Tip → Tip} (h : exceptional f) : ∀ i, f (f i) = i := by
  rcases h with h|h <;> subst f
  · intro i; rfl
  · exact flip_flip

theorem compose {f g : Tip → Tip} (hf : exceptional f) (hg : exceptional g) :
    exceptional (f ∘ g) := by
  rcases hf with hf|hf <;> rcases hg with hg|hg <;> subst_vars
  · exact Or.inl rfl
  · exact Or.inr rfl
  · exact Or.inr rfl
  · exact Or.inl (funext flip_flip)

theorem peel {f g : Tip → Tip} (hg : exceptional g) (h : exceptional (f ∘ g)) :
    exceptional f := by
  have e : (f ∘ g) ∘ g = f := by
    funext i
    exact congrArg f (square hg i)
  exact e ▸ compose h hg

private theorem backLength (w : List Shift) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back,ih]

theorem shorten (s : State) (w : List Shift) {n : Nat} (hs : within s n)
    (hw : ¬ exceptional (cWord w)) : within (run s (w.map move)) (n+10) := by
  have hi : cWord w ≠ id := fun h => hw (Or.inl h)
  have hf : cWord w ≠ Fto.Algebra.flip := fun h => hw (Or.inr h)
  obtain ⟨v,hv,hc,he⟩ := Fto.HA.short w hi hf
  have eq := sameRun hc he s
  rw [← eq]
  apply prepend (u := (back v).map move) (n := n)
  · rw [run_back]
    exact hs
  · rw [List.length_map,backLength]
    omega

theorem twoEntry (s : State) (d w : List Shift) {n : Nat}
    (hs : within s n) (ht : within (run s (d.map move)) n)
    (hd : ¬ exceptional (cWord d)) :
    within (run s (w.map move)) (n+10) := by
  classical
  by_cases hw : exceptional (cWord w)
  · have hn : ¬ exceptional (cWord (back d ++ w)) := by
      intro h
      have hb : exceptional (cWord (back d)) := by
        apply peel hw
        rwa [← c_append]
      apply hd
      apply peel hb
      exact Or.inl (funext (c_back d))
    have h := shorten (run s (d.map move)) (back d ++ w) ht hn
    rw [List.map_append,run_append,run_back] at h
    exact h
  · exact shorten s w hs hw

end Fto.Lower.GlobalCheckerCornerCriterion
