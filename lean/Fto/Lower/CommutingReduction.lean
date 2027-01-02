import Fto.Lower.NeighborPrefix

/-! A sound, executable prefix reduction for arbitrary solving scrambles.
An incoming turn can slide past commuting turns and combine with the first
turn on its face. This proves action equality on every state. -/
namespace Fto.CommutingReduction
open Fto.NeighborPrefix

def absorb (m : Move) : List Move → List Move
  | [] => [m]
  | a :: w =>
    if a = m then inverse m :: w
    else if a = inverse m then w
    else if commutes m a then a :: absorb m w
    else m :: a :: w

theorem absorb_run (m : Move) (w : List Move) (s : State) :
    run s (absorb m w) = run s (m :: w) := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih =>
    by_cases ha : a = m
    · subst a
      simp only [absorb, if_pos]
      change run s (inverse m :: w) = run (step (step s m) m) w
      rw [double_step] <;> rfl
    · by_cases hi : a = inverse m
      · subst a
        simp only [absorb, if_neg ha, if_pos]
        change run s w = run (step (step s m) (inverse m)) w
        rw [undo_step]
      · by_cases hc : commutes m a = true
        · simp only [absorb, if_neg ha, if_neg hi, hc, if_true]
          change run (step s a) (absorb m w) = run (step (step s m) a) w
          rw [ih]
          change run (step (step s a) m) w = run (step (step s m) a) w
          rw [commutes_step m a hc]
        · have hn : commutes m a = false := Bool.eq_false_iff.mpr hc
          simp only [absorb, if_neg ha, if_neg hi, hn, Bool.false_eq_true, if_false]

theorem absorb_length (m : Move) (w : List Move) :
    (absorb m w).length ≤ w.length + 1 := by
  induction w with
  | nil => simp [absorb]
  | cons a w ih =>
    by_cases ha : a = m
    · simp [absorb, ha]
    · by_cases hi : a = inverse m
      · simp only [absorb, if_neg ha, if_pos hi]; simp; omega
      · by_cases hc : commutes m a = true
        · simp only [absorb, if_neg ha, if_neg hi, hc, if_true,
            List.length_cons]
          omega
        · have hn : commutes m a = false := Bool.eq_false_iff.mpr hc
          simp [absorb, ha, hi, hn]

def reduce : List Move → List Move
  | [] => []
  | m :: w => absorb m (reduce w)

theorem reduce_run (w : List Move) (s : State) :
    run s (reduce w) = run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    rw [reduce, absorb_run]
    change run (step s m) (reduce w) = run (step s m) w
    exact ih _

theorem reduce_length (w : List Move) : (reduce w).length ≤ w.length := by
  induction w with
  | nil => simp [reduce]
  | cons m w ih =>
    have h := absorb_length m (reduce w)
    simp only [reduce, List.length_cons]
    omega

/-- Any computed short reduced scramble is a certificate for the original
state, independently of how the original scramble was obtained. -/
theorem bounded {s : State} (w : List Move) {n : Nat}
    (hl : (reduce w).length ≤ n) (hg : goal (run s w)) : within s n :=
  ⟨reduce w, hl, by rwa [reduce_run]⟩

private theorem inverse_twice : ∀ m : Move, inverse (inverse m) = m := by
  decide +kernel

/-- Two incoming turns can be discharged by a short computed trace reduction
of the prefixed solving scramble. -/
theorem splice_two {s : State} (a b : Move) (w : List Move)
    (hl : (reduce (a :: b :: w)).length ≤ 23)
    (hg : goal (run s w)) :
    within (run s [inverse b, inverse a]) 23 := by
  apply bounded (a :: b :: w) hl
  change goal (run (step (step (step (step s (inverse b)) (inverse a)) a) b) w)
  have ha := undo_step (step s (inverse b)) (inverse a)
  have hb := undo_step s (inverse b)
  rw [inverse_twice] at ha hb
  rw [ha, hb]
  exact hg

#print axioms absorb_run
#print axioms absorb_length
#print axioms reduce_run
#print axioms bounded
#print axioms splice_two
end Fto.CommutingReduction
