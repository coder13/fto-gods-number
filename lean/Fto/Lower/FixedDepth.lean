import Fto.Lower.Neighbor

/-! Padding is valid for unrestricted continuations only. A filter that
rejects adjacent turns on one face would invalidate this use. -/
namespace Fto.Lower.FixedDepth

private theorem grow {w : List Move} (hw : 0 < w.length) :
    ∃ v : List Move, v.length = w.length + 1 ∧ ∀ x, run x v = run x w := by
  cases w with
  | nil => simp at hw
  | cons m w =>
    refine ⟨inverse m :: inverse m :: w, by simp, ?_⟩
    intro x
    change run (step (step x (inverse m)) (inverse m)) w = run (step x m) w
    have inv : ∀ j, inverse (inverse j) = j := by decide +kernel
    rw [double_step,inv]

theorem pad (w : List Move) (n : Nat) (lo : 2 ≤ n) (le : w.length ≤ n) :
    ∃ v : List Move, v.length = n ∧ ∀ x, run x v = run x w := by
  induction n with
  | zero => omega
  | succ k ih =>
    by_cases eq : w.length = k + 1
    · exact ⟨w,eq,fun _ => rfl⟩
    by_cases small : k < 2
    · by_cases empty : w = []
      · subst w
        exact ⟨[0,inverse 0],by simp; omega,fun x => undo_step x 0⟩
      have pos := List.length_pos_iff.mpr empty
      obtain ⟨v,lv,ev⟩ := grow pos
      exact ⟨v,by omega,ev⟩
    obtain ⟨u,lu,eu⟩ := ih (by omega) (by omega)
    obtain ⟨v,lv,ev⟩ := grow (w := u) (by omega)
    exact ⟨v,by omega,fun x => (ev x).trans (eu x)⟩

#print axioms pad
end Fto.Lower.FixedDepth
