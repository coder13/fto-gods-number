import Fto.Lower.RegionMass

namespace Fto.Lower.RegionMass
open LegalCoordinates LegalSymmetrySchedule RotationPopulation PinnedSymmetry

/-- Raw arrival lists may overlap, repeat or contain symmetric solutions. -/
def ledger (xs : List Position) : Region := fun x => x ∈ xs.flatMap keys
def credit (xs : List Position) := (distinct (xs.flatMap keys)).length

theorem ledgerMass (xs : List Position) : HasMass (ledger xs) (credit xs) :=
  ⟨_,nodup _,rfl,fun _ => mem_distinct _ _⟩

theorem ledgerSound {xs : List Position} {k} (w : ∀ s ∈ xs, within s.val k) :
    Sound (ledger xs) k := by
  intro n h
  obtain ⟨s,hs,e⟩ := List.mem_flatMap.mp h
  exact imageSound (w s hs) n e

theorem ledgerEq (xs : List Position) (i : RotationPopulation.Index) :
    ledger xs (rank (rep i)) ↔ ∃ s ∈ xs, key s = key (rep i) := by
  have id : normalize (rep i) = rep i := by
    have z : rotate 0 (rep i) = rep i := by
      apply Subtype.ext
      funext j
      exact congrArg (rep i).val ((by decide +kernel : ∀ x, NativeRotation.rot 0 x = x) j)
    exact (congrArg normalize z.symm).trans (normalize_rotate _ (pin i) 0)
  constructor
  · intro h
    obtain ⟨s,hs,e⟩ := List.mem_flatMap.mp h
    obtain ⟨t,ht,eq⟩ := (memKeys s _).mp e
    have u := trans ht (pinRelated t)
    rw [rank_injective eq] at u
    exact ⟨s,hs,(key_iff _ _).mpr u⟩
  · rintro ⟨s,hs,e⟩
    exact List.mem_flatMap.mpr ⟨s,hs,(memKeys s _).mpr
      ⟨rep i,(key_iff _ _).mp e,congrArg rank id⟩⟩

theorem remaining {xs : List Position} {k} (w : ∀ s ∈ xs, within s.val k) :
    HasMass (fun x => domain x ∧ ¬ledger xs x) (total - credit xs) ∧
    (upper k ↔ ∀ i, (∀ s ∈ xs, key s ≠ key (rep i)) → within (rep i).val k) := by
  obtain ⟨a,b⟩ := residual (ledgerMass xs) (ledgerSound w)
  exact ⟨a,by simpa only [ledgerEq,not_exists,not_and,ne_eq] using b⟩

theorem merge (xs ys : List Position) :
    credit (xs ++ ys) = credit xs +
      (distinct ((ys.flatMap keys).filter (fun x => !(xs.flatMap keys).contains x))).length := by
  let f := fun x => !(xs.flatMap keys).contains x
  let l := distinct ((ys.flatMap keys).filter f)
  have mem (x) : x ∈ l ↔ ledger ys x ∧ ¬ledger xs x := by
    simp [l,mem_distinct,f,ledger]
  have add := disjoint (ledgerMass xs)
    (show HasMass (fun x => ledger ys x ∧ ¬ledger xs x) l.length from ⟨l,nodup _,rfl,mem⟩)
    (fun _ h g => g.2 h)
  have eq (x) : ledger (xs ++ ys) x ↔ ledger xs x ∨ (ledger ys x ∧ ¬ledger xs x) := by
    have step : ledger (xs ++ ys) x ↔ ledger xs x ∨ ledger ys x := by simp [ledger]
    rw [step]
    by_cases h : ledger xs x <;> simp [h]
  exact Nat.le_antisymm (monotone (ledgerMass _) add (fun x => (eq x).mp))
    (monotone add (ledgerMass _) (fun x => (eq x).mpr))

#print axioms remaining
#print axioms merge
end Fto.Lower.RegionMass
