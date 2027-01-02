import Fto.Lower.Batch

/-!
Checkerboard entries on one fixed edge. The bucket index records just
the missing actions. The cost table, native replay, count of prefixes
and admissibility of the group coordinates are external hypotheses.
-/
namespace Fto.Lower.FamilyWaveSlice

variable {G T : Type}
structure Action (G : Type) where
  mul : G → G → G
  inv : G → G
  undo : ∀ x y, mul (mul x y) (inv y) = x
  restore : ∀ x y, mul (mul x (inv y)) y = x

variable (g : Action G) (cost : G → T → Nat)

/-- Both entry points have the same edge permutation. The relative
action therefore changes the corner factor while leaving t alone. -/
def bucket (d : G) (r s : Nat) (x : G) (t : T) : Prop :=
  r < cost x t ∧ ∃ y, s < cost y t ∧ d = g.mul y (g.inv x)

theorem lookup (d : G) (r s : Nat) (x : G) (t : T) :
    bucket g cost d r s x t ↔ r < cost x t ∧ s < cost (g.mul d x) t := by
  constructor
  · rintro ⟨hx, y, hy, rfl⟩
    rw [g.restore]
    exact ⟨hx, hy⟩
  · rintro ⟨hx, hy⟩
    exact ⟨hx, g.mul d x, hy, (g.undo d x).symm⟩

/-- Only the shared misses need any subsequent coverage check. -/
theorem finish (d : G) (r s : Nat) (target : G → T → State)
    (left : ∀ x t, cost x t ≤ r → within (target x t) 23)
    (right : ∀ x t, cost (g.mul d x) t ≤ s → within (target x t) 23)
    (rest : ∀ x t, bucket g cost d r s x t → within (target x t) 23) :
    ∀ x t, within (target x t) 23 := by
  intro x t
  by_cases a : cost x t ≤ r
  · exact left x t a
  by_cases b : cost (g.mul d x) t ≤ s
  · exact right x t b
  exact rest x t ((lookup g cost d r s x t).mpr ⟨by omega, by omega⟩)

theorem fromEntry {entry : State} (suffix : List Move) (n : Nat)
    (cert : within entry n) (budget : suffix.length + n ≤ 23) :
    within (run entry suffix) 23 := by
  apply prepend (u := undo suffix) (n := n)
  · rw [run_undo]
    exact cert
  · rw [undo_length]
    exact budget

/-- Per final class, in a scheme granting credit for complete blocks
only. Apply the four-unit charge of GlobalCheckerBlocks to the subset
of completed blocks. Each class can be counted independently. -/
theorem through14 (a b : Nat)
    (ha : 4*a ≤ 2280010783670985 + 13641450767049 + 176359447872201 + 2280010783670985)
    (hb : 4*b ≤ 2280010783670985 + 13641450767049 + 176359447872201 + 2280010783670985) :
    a+b ≤ 2375011232990610 ∧ 10000*(a+b) < 706*33659265024000000 := by omega

theorem through15 (a b : Nat)
    (ha : 4*a ≤ 29476442778518217 + 13641450767049 + 176359447872201 + 2280010783670985)
    (hb : 4*b ≤ 29476442778518217 + 13641450767049 + 176359447872201 + 2280010783670985) :
    a+b ≤ 15973227230414226 ∧ 10000*(a+b) < 4746*33659265024000000 := by omega

/-- At a fixed corner action x the common miss mask consists of those
trits t missed by every entry. Different entries may pay for each t. -/
theorem jointMasks {α : Type} (entries : List α) (miss : α → G → T → Bool)
    (target : G → T → State)
    (sound : ∀ e ∈ entries, ∀ x t, miss e x t = false → within (target x t) 23)
    (empty : ∀ x t, entries.all (fun e => miss e x t) = false) :
    ∀ x t, within (target x t) 23 := by
  intro x t
  apply Classical.byContradiction
  intro gap
  have h : entries.all (fun e => miss e x t) = true := by
    apply List.all_eq_true.mpr
    intro e he
    cases eq : miss e x t with
    | true => rfl
    | false => exact False.elim (gap (sound e he x t eq))
  rw [empty] at h
  contradiction

/-- A fixed edge meets each of its incident blocks in 11,520 positions.
Allow either side and even ignore overlaps. The charge inequalities
are for the lists of complete blocks on the two incident edge classes. -/
theorem edgeLimit (a b ca cb covered : Nat)
    (ha : 4*a ≤ ca) (hb : 4*b ≤ cb)
    (volume : covered ≤ (a+b)*11520)
    (population : covered ≤ 136604160000*11520) :
    covered ≤ min 136604160000 (ca/4+cb/4) * 11520 := by
  have h : a+b ≤ ca/4+cb/4 := by omega
  by_cases k : 136604160000 ≤ ca/4+cb/4
  · rw [Nat.min_eq_left k]
    exact population
  · rw [Nat.min_eq_right (Nat.le_of_not_ge k)]
    exact Nat.le_trans volume (Nat.mul_le_mul_right _ h)

theorem selectedEdge (a b covered : Nat)
    (ha : 4*a ≤ 98693852160) (hb : 4*b ≤ 98693852160)
    (volume : covered ≤ (a+b)*11520) :
    10000*covered < 3613*(136604160000*11520) := by omega

/-- These external counts credit a full block, or one ball per open
block. Every open block also has at least one missed position. -/
theorem partialLimits (full n10 n9 n8 hits : Nat)
    (lo : full*933120 + n10*933088 + n9*930631 + n8*764355 ≤ hits)
    (hi : hits + n10 + n9 + n8 ≤ (full+n10+n9+n8)*933120) :
    (full+n10+n9+n8)*764355 ≤ hits ∧
    hits ≤ full*933120 + (n10+n9+n8)*933119 := by omega

end Fto.Lower.FamilyWaveSlice
