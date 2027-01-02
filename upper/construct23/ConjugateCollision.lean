import Fto.Model

/-! Collision tests for aligned corner actions. Functions use ordinary
    composition order, so `X (g (p x))` applies the tail first to a site. -/
namespace Fto.Construct23.ConjugateCollision
variable {α : Type}

/-- Equal output maps imply that the relative corner action is conjugate
    to the relative tail action. Only the indicated inverse laws are needed. -/
theorem relative_eq (X Y Yi g gi p pi q : α → α)
    (hy : ∀ x, Yi (Y x) = x) (hg : ∀ x, g (gi x) = x)
    (hp : ∀ x, p (pi x) = x)
    (same : ∀ x, X (g (p x)) = Y (g (q x))) :
    ∀ x, Yi (X x) = g (q (pi (gi x))) := by
  intro x
  have e := same (pi (gi x))
  rw [hp, hg] at e
  rw [e, hy]

/-- Iterate a map a specified number of times. -/
def power (f : α → α) : Nat → α → α
  | 0, x => x
  | n+1, x => f (power f n x)

theorem power_intertwines (a b g : α → α)
    (h : ∀ x, a (g x) = g (b x)) (n : Nat) (x : α) :
    power a n (g x) = g (power b n x) := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [power, ih, h]

theorem fixed_power_iff (a b g gi : α → α)
    (hg : ∀ x, gi (g x) = x) (h : ∀ x, a (g x) = g (b x))
    (n : Nat) (x : α) : power a n (g x) = g x ↔ power b n x = x := by
  rw [power_intertwines a b g h n x]
  constructor
  · intro e
    have z := congrArg gi e
    simpa only [hg] using z
  · intro e; rw [e]

theorem fixed_power_count (a b g gi : α → α)
    (hg : ∀ x, gi (g x) = x) (h : ∀ x, a (g x) = g (b x))
    (n : Nat) (sites : List α) [DecidableEq α] :
    ((sites.map g).filter (fun x => decide (power a n x = x))).length =
      (sites.filter (fun x => decide (power b n x = x))).length := by
  induction sites with
  | nil => rfl
  | cons x xs ih =>
    by_cases e : power b n x = x
    · have e' := (fixed_power_iff a b g gi hg h n x).mpr e
      simpa only [List.map_cons, List.filter_cons, e, e', decide_true,
        Bool.true_eq, ↓reduceIte, List.length_cons] using congrArg Nat.succ ih
    · have e' := mt (fixed_power_iff a b g gi hg h n x).mp e
      simpa only [List.map_cons, List.filter_cons, e, e', decide_false,
        Bool.false_eq_true, ↓reduceIte] using ih

theorem fixed_count_perm (a b g gi : α → α)
    (hg : ∀ x, gi (g x) = x) (h : ∀ x, a (g x) = g (b x))
    (n : Nat) (sites : List α) [DecidableEq α] (perm : (sites.map g).Perm sites) :
    (sites.filter (fun x => decide (power a n x = x))).length =
      (sites.filter (fun x => decide (power b n x = x))).length := by
  calc
    _ = ((sites.map g).filter (fun x => decide (power a n x = x))).length :=
      (perm.filter _).length_eq.symm
    _ = _ := fixed_power_count a b g gi hg h n sites

/-- Reject a collision using one power with unequal fixed-site counts.
    The site enumeration must be preserved by the common transporter. -/
theorem exclude_count (X Y Yi g gi p pi q : α → α)
    (hy : ∀ x, Yi (Y x) = x) (hg : ∀ x, g (gi x) = x)
    (hgi : ∀ x, gi (g x) = x) (hp : ∀ x, p (pi x) = x)
    [DecidableEq α] (sites : List α) (perm : (sites.map g).Perm sites) (n : Nat)
    (different : (sites.filter (fun x => decide (power (fun z => Yi (X z)) n x = x))).length ≠
      (sites.filter (fun x => decide (power (fun z => q (pi z)) n x = x))).length) :
    ¬ (∀ z, X (g (p z)) = Y (g (q z))) := by
  intro same
  apply different
  apply fixed_count_perm _ _ g gi hgi _ n sites perm
  intro z
  have e := relative_eq X Y Yi g gi p pi q hy hg hp same (g z)
  simpa only [hgi] using e

/-! A fixed transporter turns the complete set of conjugators into a
    translate of one centralizer. This is the completeness condition for
    enumerating centralizer elements instead of scanning all transporters. -/
theorem centralizer_factor (D R h hi g : α → α)
    (left : ∀ x, hi (h x) = x) (right : ∀ x, h (hi x) = x)
    (transport : ∀ x, D (h x) = h (R x))
    (match_ : ∀ x, D (g x) = g (R x)) :
    ∃ z : α → α, (∀ x, R (z x) = z (R x)) ∧ (∀ x, h (z x) = g x) ∧
      (∀ z' : α → α, (∀ x, h (z' x) = g x) → z' = z) := by
  let z := fun x => hi (g x)
  have hz : ∀ x, h (z x) = g x := fun x => right _
  have hinj : Function.Injective h := by
    intro x y e
    simpa only [left] using congrArg hi e
  refine ⟨z, ?_, hz, ?_⟩
  · intro x
    apply hinj
    calc
      h (R (z x)) = D (h (z x)) := (transport _).symm
      _ = D (g x) := congrArg D (hz x)
      _ = g (R x) := match_ x
      _ = h (z (R x)) := (hz _).symm
  · intro z' hz'
    funext x
    exact hinj ((hz' x).trans (hz x).symm)

theorem centralizer_construct (D R h z : α → α)
    (transport : ∀ x, D (h x) = h (R x))
    (commutes : ∀ x, R (z x) = z (R x)) :
    ∀ x, D (h (z x)) = h (z (R x)) := by
  intro x
  rw [transport, commutes]

theorem centralizer_factor_perm (h hi g gi : α → α)
    (hl : ∀ x, hi (h x) = x) (hr : ∀ x, h (hi x) = x)
    (gl : ∀ x, gi (g x) = x) (gr : ∀ x, g (gi x) = x) :
    (∀ x, gi (h (hi (g x))) = x) ∧ (∀ x, hi (g (gi (h x))) = x) := by
  constructor
  · intro x; rw [hr, gl]
  · intro x; rw [gr, hl]

/-- Two transports from a common representative supply the reference
    conjugator used by `centralizer_factor`. -/
theorem common_representative (D R C td tr tri : α → α)
    (hd : ∀ x, D (td x) = td (C x)) (hr : ∀ x, R (tr x) = tr (C x))
    (right : ∀ x, tr (tri x) = x) (left : ∀ x, tri (tr x) = x) :
    ∀ x, D (td (tri x)) = td (tri (R x)) := by
  intro x
  have e := hr (tri x)
  rw [right] at e
  have e' := congrArg tri e
  rw [left] at e'
  rw [hd, e']

/-- A differing fixed-point predicate at a transported site rules out a
    collision. Counts of fixed sites can be used when the transporter is
    unknown, provided its bijection on the enumerated sites is certified. -/
theorem exclude (X Y Yi g gi p pi q : α → α)
    (hy : ∀ x, Yi (Y x) = x) (hg : ∀ x, g (gi x) = x)
    (hgi : ∀ x, gi (g x) = x) (hp : ∀ x, p (pi x) = x)
    (n : Nat) (x : α)
    (different : (power (fun z => Yi (X z)) n (g x) = g x) ≠
      (power (fun z => q (pi z)) n x = x)) :
    ¬ (∀ z, X (g (p z)) = Y (g (q z))) := by
  intro same
  apply different
  apply propext
  apply fixed_power_iff (fun z => Yi (X z)) (fun z => q (pi z)) g gi hgi
  intro z
  have e := relative_eq X Y Yi g gi p pi q hy hg hp same (g z)
  simpa only [hgi] using e

/-! Physical single-turn corner restriction. Longer native actions require
    the corresponding composition and corner restriction checks. -/
def corner (m : Fto.Move) (i : Fin 24) : Fin 24 :=
  Fin.ofNat 24 (Fto.src m (Fin.castLE (by decide : 24 ≤ 60) i)).val

theorem corner_closed : ∀ (m : Fto.Move) (i : Fin 24),
    Fin.castLE (by decide : 24 ≤ 60) (corner m i) =
      Fto.src m (Fin.castLE (by decide : 24 ≤ 60) i) := by
  decide +kernel

theorem corner_inverse : ∀ (m : Fto.Move) (i : Fin 24),
    corner (Fto.inverse m) (corner m i) = i := by decide +kernel

theorem physical_control (g gi : Fin 24 → Fin 24)
    (hg : ∀ x, g (gi x) = x) (hgi : ∀ x, gi (g x) = x)
    (perm : ((List.finRange 24).map g).Perm (List.finRange 24)) :
    ¬ (∀ x, id (g (id x)) = corner 0 (g (id x))) := by
  have hy : ∀ x, corner 8 (corner 0 x) = x := corner_inverse 0
  have different :
      ((List.finRange 24).filter (fun x => decide (power (fun z => corner 8 (id z)) 1 x = x))).length ≠
      ((List.finRange 24).filter (fun x => decide (power (fun z => id (id z)) 1 x = x))).length := by
    decide +kernel
  exact exclude_count id (corner 0) (corner 8) g gi id id id hy hg hgi
    (fun _ => rfl) (List.finRange 24) perm 1 different

#print axioms relative_eq
#print axioms fixed_power_iff
#print axioms fixed_power_count
#print axioms exclude_count
#print axioms centralizer_factor
#print axioms centralizer_construct
#print axioms centralizer_factor_perm
#print axioms common_representative
#print axioms exclude
#print axioms physical_control
end Fto.Construct23.ConjugateCollision
