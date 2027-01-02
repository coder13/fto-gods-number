import Fto.Lower.LegalCoordinates
import Fto.Lower.PhysicalNormalization

/-! A complete conditional schedule for legal physical states.
The canonical representative is selected among legal fixed-frame states.
Native schedules may choose a different frame or rank and require an adapter. -/
namespace Fto.Lower.LegalSymmetrySchedule
open Fto Fto.Lower.LegalCoordinates

def bounded (x : Position) : PhysicalNormalization.Bounded :=
  ⟨x.val, Symmetry.legal_labels x.property⟩

def rank (x : Position) : Nat := PhysicalNormalization.rank (bounded x)

theorem rank_injective : Function.Injective rank := by
  intro x y h
  have he : bounded x = bounded y := PhysicalNormalization.rank_injective h
  exact Subtype.ext (congrArg (fun t : PhysicalNormalization.Bounded => t.val) he)

def Related (x y : Position) : Prop := ∃ a, Symmetry.act a x.val = y.val

theorem refl (x : Position) : Related x x := PhysicalNormalization.refl (bounded x)

theorem symm {x y : Position} (h : Related x y) : Related y x :=
  PhysicalOrbit.symmetry (bounded x).property h

theorem trans {x y z : Position} (h : Related x y) (j : Related y z) : Related x z :=
  PhysicalOrbit.transitivity (bounded x).property h j

noncomputable def normal := TargetPartition.normal Related rank refl

theorem related (x : Position) : Related x (normal x) :=
  TargetPartition.related Related rank refl x

theorem normal_idem (x : Position) : normal (normal x) = normal x :=
  (TargetPartition.same Related rank refl @symm @trans rank_injective (related x)).symm

/-- Occupied canonical coordinates are disjoint and include an image of
every legal state. No certificate is needed for unused coordinates. -/
def CanonicalCoordinate (k : Coordinate) : Prop :=
  ∃ x : Position, coordinates x = k ∧ normal x = x

theorem coordinate_exists (x : Position) : CanonicalCoordinate (coordinates (normal x)) :=
  ⟨normal x, rfl, normal_idem x⟩

theorem coordinate_unique {x y : Position}
    (hx : normal x = x) (hy : normal y = y) (h : Related x y) : x = y := by
  have he := TargetPartition.same Related rank refl @symm @trans rank_injective h
  change normal x = normal y at he
  rwa [hx, hy] at he

/-- Checking the occupied canonical coordinates suffices for all legal
positions. The theorem does not assert that these checks have been done. -/
theorem upper_of_canonical_coordinates
    (checked : ∀ k : Coordinate, CanonicalCoordinate k →
      within (representative k) 23) : upper 23 := by
  intro s hs
  let x : Position := ⟨s,hs⟩
  have hw := checked (coordinates (normal x)) (coordinate_exists x)
  rw [representative_coordinates] at hw
  obtain ⟨a, ha⟩ := symm (related x)
  change within x.val 23
  rw [← ha]
  exact Symmetry.expand (bounded (normal x)).property hw a

theorem within_transport {x y : Position} {n : Nat} (h : Related x y) :
    within x.val n ↔ within y.val n := by
  constructor
  · intro hx
    obtain ⟨a, ha⟩ := h
    rw [← ha]
    exact Symmetry.expand (bounded x).property hx a
  · intro hy
    obtain ⟨a, ha⟩ := symm h
    rw [← ha]
    exact Symmetry.expand (bounded y).property hy a

/-- Exact equivalence with the occupied canonical-coordinate obligations.
This identifies the remaining proof obligation without asserting it. -/
theorem upper_iff_canonical_coordinates :
    upper 23 ↔ ∀ k : Coordinate, CanonicalCoordinate k → within (representative k) 23 := by
  constructor
  · intro h k hk
    obtain ⟨x, hx, _⟩ := hk
    rw [← hx, representative_coordinates]
    exact h x.val x.property
  · exact upper_of_canonical_coordinates

#print axioms coordinate_exists
#print axioms coordinate_unique
#print axioms upper_of_canonical_coordinates
end Fto.Lower.LegalSymmetrySchedule
#print axioms Fto.Lower.LegalSymmetrySchedule.upper_iff_canonical_coordinates
