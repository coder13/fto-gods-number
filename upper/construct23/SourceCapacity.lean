import Std

/-! Capacity obstruction for a finite family of constructive sources.
    No disjointness assumption is needed for the upper bound. -/
namespace Fto.Construct23.SourceCapacity
variable {I X : Type}

theorem flat_bound (ids : List I) (images : I → List X) (cap : Nat)
    (bound : ∀ i ∈ ids, (images i).length ≤ cap) :
    (ids.flatMap images).length ≤ ids.length * cap := by
  induction ids with
  | nil => simp
  | cons i ids ih =>
    have hi := bound i (by simp)
    have ht := ih (fun j hj => bound j (by simp [hj]))
    rw [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul]
    omega

theorem cover_bound (targets : List X) (nd : targets.Nodup)
    (ids : List I) (images : I → List X) (cap : Nat)
    (bound : ∀ i ∈ ids, (images i).length ≤ cap)
    (cover : ∀ x ∈ targets, ∃ i ∈ ids, x ∈ images i) :
    targets.length ≤ ids.length * cap := by
  apply Nat.le_trans (nd.length_le_of_subset ?_) (flat_bound ids images cap bound)
  intro x hx
  exact List.mem_flatMap.mpr (cover x hx)

-- Fixed physical edge: two centre colourings and one corner configuration.
-- The product count and per-source factor bound are external hypotheses.
def edgeVolume : Nat := 369600 * 369600 * 11520
def twoRunCap : Nat := 11520 * 11520

theorem source_floor (sources : Nat) (cover : edgeVolume ≤ sources * twoRunCap) :
    11858000 ≤ sources := by
  unfold edgeVolume twoRunCap at cover
  omega

-- Credit the measured union first. Each further source may contribute at
-- most twoRunCap fresh states, even if its images overlap earlier ones.
theorem additional_floor (extra : Nat)
    (cover : edgeVolume ≤ 55578216960 + extra * twoRunCap) :
    11857582 ≤ extra := by
  unfold edgeVolume twoRunCap at cover
  omega

theorem measured_bound : 55578216960 ≤ 423 * twoRunCap := by decide +kernel
theorem measured_insufficient : 55578216960 < edgeVolume := by decide +kernel

#print axioms cover_bound
#print axioms source_floor
#print axioms additional_floor
end Fto.Construct23.SourceCapacity
