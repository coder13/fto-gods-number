import Fto.Lower.Orbit

/-! A ball rooted at the larger relabeling subgroup H can test distance
to the target orbit L. For cases 31 and 32, H is shared and L varies.
The concrete group tables and quotient keys are separate obligations. -/
namespace Fto.Lower.CosetMeet
open Orbit

/-- Outward paths from any representative of the root orbit. -/
def Ball (H : State → Prop) (d : Nat) (x : State) :=
  ∃ h, H h ∧ ∃ w : List Move, w.length ≤ d ∧ run h w = x

/-- For each h use its inverse relabeling. Its action is only needed
on L and descendants of h, so invalid sticker arrays are immaterial. -/
structure Roots (H L : State → Prop) (t : State) : Prop where
  frames : ∀ r, H (frame r)
  target : L t
  orbit : ∀ l, L l → Related l t
  pull : ∀ h, H h → ∃ f : State → State,
    (∀ l, L l → L (f l)) ∧ ∀ w, f (run h w) = run solved w

private theorem zero : solved = frame 0 := by
  funext i
  exact (by decide +kernel : ∀ j, solved j = frame 0 j) i

variable {H L : State → Prop} {t : State}

/-- Equality of the two distance cutoffs. No individual member of H
other than the solved frames is assumed to have distance zero. -/
theorem distance (R : Roots H L t) (n : Nat) :
    within t n ↔ ∃ l, L l ∧ Ball H n l := by
  constructor
  · rintro ⟨w,len,r,e⟩
    exact ⟨t,R.target,frame r,R.frames r,undo w,by rwa [undo_length],
      ((run_eq t (frame r) w).mp e).symm⟩
  · rintro ⟨_,hl,h,hh,w,len,rfl⟩
    obtain ⟨f,stable,pull⟩ := R.pull h hh
    have rel := R.orbit _ (stable _ hl)
    rw [pull] at rel
    have back : within (run solved w) n :=
      ⟨undo w,by rwa [undo_length],0,(run_undo solved w).trans zero⟩
    exact Orbit.expand (fun _ he => he.symm ▸ back) _ rel

/-- T is the target relabeling. Only TH ⊆ L and commutation along
paths from H are required. T need not be an involution on states. -/
theorem meet (R : Roots H L t) (T : State → State)
    (start : T solved = t) (send : ∀ h, H h → L (T h))
    (lift : ∀ h, H h → ∀ w, T (run h w) = run (T h) w)
    (a b : Nat) :
    within t (a+b) ↔ ∃ x, Ball H a x ∧ Ball H b (T x) := by
  have root : H solved := zero.symm ▸ R.frames 0
  constructor
  · rintro ⟨w,len,r,e⟩
    refine ⟨run solved (w.take a),⟨solved,root,w.take a,by rw [List.length_take]; omega,rfl⟩,
      frame r,R.frames r,undo (w.drop a),?_,?_⟩
    · rw [undo_length,List.length_drop]; omega
    · symm
      apply (run_eq _ _ (w.drop a)).mp
      rw [lift solved root,start,← run_append,List.take_append_drop]
      exact e
  · rintro ⟨_,⟨h,hh,u,lu,rfl⟩,k,hk,v,lv,e⟩
    rw [lift h hh] at e
    apply (distance R _).mpr
    refine ⟨T h,send _ hh,k,hk,v ++ undo u,?_,?_⟩
    · rw [List.length_append,undo_length]; omega
    · rw [run_append,e,run_undo]

/-- It suffices to store one left row per key and query a right index
once per stored row. The index need only be correct on translated
left-ball points. The key can be a canonical row or an exact rank. -/
theorem lookup {α : Type} (key : State → α) (T : State → State)
    (rows : State → Prop) (hit : α → Prop) (a b : Nat)
    (sound : ∀ y, rows y → Ball H a y)
    (cover : ∀ x, Ball H a x → ∃ y, rows y ∧ key x = key y)
    (descend : ∀ x y, Ball H a x → rows y → key x = key y → key (T x) = key (T y))
    (index : ∀ x, Ball H a x → (hit (key (T x)) ↔ Ball H b (T x))) :
    (∃ x, Ball H a x ∧ Ball H b (T x)) ↔ ∃ y, rows y ∧ hit (key (T y)) := by
  constructor
  · rintro ⟨x,hx,h⟩
    obtain ⟨y,hy,e⟩ := cover x hx
    exact ⟨y,hy,descend x y hx hy e ▸ (index x hx).mpr h⟩
  · rintro ⟨y,hy,h⟩
    exact ⟨y,sound y hy,(index y (sound y hy)).mp h⟩

end Fto.Lower.CosetMeet
