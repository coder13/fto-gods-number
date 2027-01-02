import GuardSecondCornerFamily

/-! Lift the two explicit 21-turn families through physical paired actions. -/
namespace Fto.Construct23.GuardFamilySymmetry
open Fto Fto.Construct23.SymmetryLegalTransfer Fto.Construct23.GuardSecondCornerFamily

private theorem forward {s t : State} (hs : legal s)
    (h : Orbit.From (· = s) t) (n : Nat) :
    legal t ∧ (within s n → within t n) := by
  induction h with
  | start he => subst_vars; exact ⟨hs,id⟩
  | change k _ ih =>
    exact ⟨generator_legal k ih.1, fun hw => Orbit.preserves k (ih.2 hw)⟩

theorem within_act {s : State} (hs : legal s) (a : Symmetry.Index) (n : Nat) :
    legal (Symmetry.act a s) ∧ (within s n → within (Symmetry.act a s) n) :=
  forward hs (Symmetry.generated (Symmetry.legal_labels hs) a) n

/-- Every paired image of either concrete family retains its 21-turn bound.
    This predicate includes overlaps. Counting distinct images is separate. -/
theorem orbit_solved (s : State)
    (h : ∃ t ∈ family, ∃ a : Symmetry.Index, s = Symmetry.act a t) :
    legal s ∧ within s 21 := by
  obtain ⟨t,ht,a,rfl⟩ := h
  obtain ⟨hl,_,hw⟩ := family_sound t ht
  have ha := within_act hl a 21
  exact ⟨ha.1,ha.2 hw⟩

#print axioms within_act
#print axioms orbit_solved
end Fto.Construct23.GuardFamilySymmetry
