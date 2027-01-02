import Fto.Lower.LegalOrbitSchedule
import Fto.Lower.TargetSchedule

/-! Adapter from a compressed edge catalogue to physical stripe coverage.
The catalogue's orbit-cover theorem is an explicit input. The native audit
checks the corresponding finite enumeration computationally. -/
namespace Fto.Lower.CatalogueStripeUpper
open Fto Fto.Lower.LegalCoordinates Fto.Lower.TargetSchedule

abbrev EdgeRank := Fin (PermutationIndex.factorial 12)
abbrev Catalogue := Fin edgeCount → EdgeRank

def edgeOf (x : Position) : EdgeRank := edgeRank x.val x.property

/-- Each legal state has an image whose edge rank occurs in the catalogue. -/
def Covers (catalogue : Catalogue) : Prop :=
  ∀ x : Position, ∃ a : Symmetry.Index, ∃ e : Fin edgeCount,
    edgeOf ⟨Symmetry.act a x.val, LegalOrbitSchedule.image_legal x.property a⟩ = catalogue e

noncomputable def slot (e : Fin edgeCount) (x : Position) : Nat :=
  index e (coordinates x).2.1 (coordinates x).2.2.1 (coordinates x).2.2.2

theorem slot_bound (e : Fin edgeCount) (x : Position) :
    slot e x < rawCount := index_lt _ _ _ _

theorem slot_body (e : Fin edgeCount) (x : Position) :
    slot e x / cornerCount =
      pack e ⟨pack (coordinates x).2.1 (coordinates x).2.2.1, pack_lt _ _⟩ := by
  exact pack_div _ _

def owner {n : Nat} (hn : 0 < n) (i : Nat) : Fin n :=
  ⟨i / cornerCount % n, Nat.mod_lt _ hn⟩

/-- A complete catalogue orbit-cover theorem plus a certificate in each
owned compressed stripe implies the physical upper bound. No assumption
about distances outside the catalogue is needed. -/
theorem upper_of_catalogue {n : Nat} (hn : 0 < n) (catalogue : Catalogue)
    (cover : Covers catalogue)
    (checked : ∀ (j : Fin n) (e : Fin edgeCount) (x : Position),
      edgeOf x = catalogue e → owner hn (slot e x) = j → within x.val 23) :
    upper 23 := by
  intro s hs
  let x : Position := ⟨s,hs⟩
  obtain ⟨a,e,he⟩ := cover x
  let y : Position := ⟨Symmetry.act a x.val, LegalOrbitSchedule.image_legal x.property a⟩
  have hw : within y.val 23 := checked (owner hn (slot e y)) e y he rfl
  have hr : LegalSymmetrySchedule.Related x y := ⟨a,rfl⟩
  exact (LegalSymmetrySchedule.within_transport hr).mpr hw

#print axioms upper_of_catalogue
end Fto.Lower.CatalogueStripeUpper
