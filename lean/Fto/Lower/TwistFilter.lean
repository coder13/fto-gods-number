import Fto.Lower.TwistBall
import Fto.Lower.TwistKey

/-! A reusable certificate boundary for the six-corner twist. A checked
cover can contain duplicates and extra states. Fingerprints may collide.
The concrete radius-11 rows and separation checks are still required. -/
namespace Fto.Lower.Twist
open Orbit

private theorem liftTurn {x y : State} (h : Related x y) (m : Move) :
    ∃ n, Related (step x m) (step y n) := by
  unfold Related at h
  induction h with
  | start e => subst_vars; exact ⟨m,.start rfl⟩
  | change k _ ih =>
    obtain ⟨n,hn⟩ := ih
    exact ⟨mv k n,by rw [← show act k (step _ n) = step (act k _) (mv k n) from equiv k _ [n]]
                     exact .change k hn⟩

/-- L d includes the representatives of *all* layers up to d. -/
structure Layers (L : Nat → State → Prop) : Prop where
  roots : ∀ r, ∃ x, L 0 x ∧ Related (frame r) x
  grow : ∀ d, d < 11 → ∀ x, L d x → L (d+1) x
  children : ∀ d, d < 11 → ∀ x, L d x → ∀ m, ∃ y, L (d+1) y ∧ Related (step x m) y

theorem Layers.cover {L} (cert : Layers L) (s : State) (h : within s 11) :
    ∃ y, L 11 y ∧ Related s y := by
  obtain ⟨w,l,r,g⟩ := h
  rw [(run_eq s (frame r) w).mp g]
  suffices ∀ (v : List Move) (d : Nat) (x y : State), v.length + d ≤ 11 →
      L d y → Related x y → ∃ z, L 11 z ∧ Related (run x v) z by
    obtain ⟨y,hy,rel⟩ := cert.roots r
    exact this (undo w) 0 _ _ (by rw [undo_length]; omega) hy rel
  intro v
  induction v with
  | nil =>
    intro d x y hlen hy rel
    have lift : ∀ k, d ≤ k → k ≤ 11 → L k y := by
      intro k
      induction k with
      | zero => intro h _; rw [show d = 0 by omega] at hy; exact hy
      | succ k ih =>
        intro h le
        by_cases e : d = k+1
        · exact e ▸ hy
        exact cert.grow k (by omega) y (ih (by omega) (by omega))
    exact ⟨y,lift 11 (by omega) (by decide),rel⟩
  | cons m v ih =>
    intro d x y len hy rel
    simp only [List.length_cons] at len
    obtain ⟨n,hn⟩ := liftTurn rel m
    obtain ⟨z,hz,hrel⟩ := cert.children d (by omega) y hy n
    exact ih (d+1) _ _ (by omega) hz (connect hn hrel)

/-- A positive filter result on a query must be recorded as an exception.
A stored ball key must pass the filter and avoid every such exception. -/
theorem filter_exclusion {Key : Type} (L : Nat → State → Prop) (cert : Layers L)
    (key : State → Key) (invariant : ∀ k x, key (act k x) = key x)
    (hit exceptions : Key → Prop)
    (stored : ∀ y, L 11 y → hit (key y) ∧ ¬ exceptions (key y))
    (zero : ∀ y, L 11 y → hit (key (flip y)) → exceptions (key (flip y)))
    (one : ∀ y, L 11 y → ¬ L 10 y → ∀ m, TwistKey.keep y m → hit (key (step (flip y) m)) →
       exceptions (key (step (flip y) m))) : ¬ upper 23 := by
  apply excludeOriented (B := fun x => hit (key x) ∧ ¬ exceptions (key x))
    TwistKey.exchange TwistKey.invariant cert.cover
  · intro x hx
    obtain ⟨y,hy,rel⟩ := cert.cover x hx
    have eq : key y = key x := by
      clear hy
      unfold Related at rel
      induction rel with
      | start e => exact congrArg key e
      | change k _ ih => exact (invariant k _).trans ih
    rw [← eq]
    exact stored y hy
  · rintro y hy (⟨h,no⟩|⟨m,keep,h,no⟩)
    · exact no (zero y hy h)
    · by_cases inner : L 10 y
      · obtain ⟨z,hz,rel⟩ := cert.children 10 (by decide) y inner m
        have eq : key (flip z) = key (step (flip y) m) := by
          clear hz
          unfold Related at rel
          induction rel with
          | start e => rw [e,central]
          | change k _ ih => rw [← commuteFlip,invariant,ih]
        rw [← eq] at h no
        exact no (zero z hz h)
      exact no (one y hy inner m keep h)

#print axioms Layers.cover
#print axioms filter_exclusion
end Fto.Lower.Twist
