import Fto.Lower.TwistBall

/-! Exact shells suffice when searching the twist in increasing order.
The proofs here do not certify the particular C++ enumeration. -/
namespace Fto.Lower.Twist
open Orbit

def Shell (d : Nat) (x : State) :=
  within x d ∧ ∀ k, k < d → ¬within x k

private theorem before {x : State} {m : Move} {n : Nat}
    (h : within (step x m) n) : within x (n+1) :=
  prepend (u := [m]) (n := n) h (by simp; omega)

/-- A step from the exact d-shell can only reach the previous, current
or next shell. This is why older layers need not be stored for growth. -/
theorem layerStep {d : Nat} {x : State} (h : Shell d x) (m : Move) :
    within (step x m) (d+1) ∧ ∀ k, k+1 < d → ¬within (step x m) k := by
  constructor
  · apply before (m := inverse m)
    rw [undo_step]
    exact h.1
  · exact fun k lt hk => h.2 _ lt (before hk)

theorem exactEven (d : Nat) (prior : ∀ k, k < d+d → ¬within target k) :
    within target (d+d) ↔ ∃ x, Shell d x ∧ Shell d (flip x) := by
  rw [split]
  constructor
  · rintro ⟨x,hx,hy⟩
    exact ⟨x,⟨hx,fun k lt hk => prior (k+d) (by omega) ((split k d).mpr ⟨x,hk,hy⟩)⟩,
      ⟨hy,fun k lt hk => prior (d+k) (by omega) ((split d k).mpr ⟨x,hx,hk⟩)⟩⟩
  · rintro ⟨x,hx,hy⟩
    exact ⟨x,hx.1,hy.1⟩

def toward (rank : State → Nat) (x : State) (m : Move) :=
  rank x ≤ rank (step (flip x) m)

theorem towardStable (rank : State → Nat) (stable : ∀ k s, rank (act k s) = rank s)
    (k : Generator) (x : State) (m : Move) (h : toward rank x m) :
    toward rank (act k x) (mv k m) := by
  unfold toward
  rw [← commuteFlip,← show act k (step _ m) = step (act k _) (mv k m) from equiv k _ [m],
    stable,stable]
  exact h

theorem exactOdd (rank : State → Nat) (d : Nat) (prior : ¬within target (d+d)) :
    within target (d+d+1) ↔
      ∃ x, Shell d x ∧ ∃ m, toward rank x m ∧ Shell d (step (flip x) m) := by
  have both : ∀ x m, toward rank x m ∨ toward rank (step (flip x) m) (inverse m) := by
    intro x m
    unfold toward
    rw [central,twice,undo_step]
    exact Nat.le_total _ _
  rw [oriented _ both]
  constructor
  · rintro ⟨x,hx,h|⟨m,hm,hy⟩⟩
    · exact (prior ((split d d).mpr ⟨x,hx,h⟩)).elim
    refine ⟨x,⟨hx,?_⟩,m,hm,hy,?_⟩
    · intro k lt hk
      exact prior (weaken ((split k (d+1)).mpr ⟨x,hk,before hy⟩) (by omega))
    · intro k lt hk
      exact prior (weaken ((split d (k+1)).mpr ⟨x,hx,before hk⟩) (by omega))
  · rintro ⟨x,hx,m,hm,hy⟩
    exact ⟨x,hx.1,.inr ⟨m,hm,hy.1⟩⟩

#print axioms layerStep
#print axioms exactEven
#print axioms towardStable
#print axioms exactOdd
end Fto.Lower.Twist
