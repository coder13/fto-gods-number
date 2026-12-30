import Fto.Templates
import Fto.Stabilizers

namespace Fto.Physical
open Projection Algebra

abbrev relevant (i : Site) := edge i ∨ centre false i

theorem template_iff (j e s) :
    matchesTemplate j e s ↔ ∀ i, relevant i → variantState j e i = s i := by
  have h : sameCentre false (seed j) (variantState j e) := (variation _ _ _).1
  constructor
  · rintro ⟨hc,he⟩ i (hi|hi)
    · exact he i hi
    · exact (h i hi).symm.trans (hc i hi)
  · exact fun g => ⟨fun i hi => (h i hi).trans (g i (.inr hi)), fun i hi => g i (.inl hi)⟩

set_option maxHeartbeats 30000000
set_option maxRecDepth 12000

/-- The reduction must never read from a free centre or a corner. -/
def CorrectAt (j : Label) : Prop := ∀ e, let d := representative j e
    representative j d = d ∧ (d ≠ e → ∀ i, relevant i →
      relevant (Symmetry.pos (toRepresentative j e) i) ∧
      Symmetry.act (toRepresentative j e) (variantState j e) i = variantState j d i)

private theorem row0 : CorrectAt 0 := by unfold CorrectAt; decide +kernel
private theorem row1 : CorrectAt 1 := by unfold CorrectAt; decide +kernel
private theorem row2 : CorrectAt 2 := by unfold CorrectAt; decide +kernel
private theorem row3 : CorrectAt 3 := by unfold CorrectAt; decide +kernel
private theorem row4 : CorrectAt 4 := by unfold CorrectAt; decide +kernel
private theorem row5 : CorrectAt 5 := by unfold CorrectAt; decide +kernel
private theorem row6 : CorrectAt 6 := by unfold CorrectAt; decide +kernel
private theorem row7 : CorrectAt 7 := by unfold CorrectAt; decide +kernel
private theorem row8 : CorrectAt 8 := by unfold CorrectAt; decide +kernel
private theorem row9 : CorrectAt 9 := by unfold CorrectAt; decide +kernel
private theorem row10 : CorrectAt 10 := by unfold CorrectAt; decide +kernel
private theorem row11 : CorrectAt 11 := by unfold CorrectAt; decide +kernel
private theorem row12 : CorrectAt 12 := by unfold CorrectAt; decide +kernel
private theorem row13 : CorrectAt 13 := by unfold CorrectAt; decide +kernel
private theorem row14 : CorrectAt 14 := by unfold CorrectAt; decide +kernel
private theorem row15 : CorrectAt 15 := by unfold CorrectAt; decide +kernel
private theorem row16 : CorrectAt 16 := by unfold CorrectAt; decide +kernel
private theorem row17 : CorrectAt 17 := by unfold CorrectAt; decide +kernel
private theorem row18 : CorrectAt 18 := by unfold CorrectAt; decide +kernel
private theorem row19 : CorrectAt 19 := by unfold CorrectAt; decide +kernel
private theorem row20 : CorrectAt 20 := by unfold CorrectAt; decide +kernel
private theorem row21 : CorrectAt 21 := by unfold CorrectAt; decide +kernel
private theorem row22 : CorrectAt 22 := by unfold CorrectAt; decide +kernel
private theorem row23 : CorrectAt 23 := by unfold CorrectAt; decide +kernel
private theorem row24 : CorrectAt 24 := by unfold CorrectAt; decide +kernel
private theorem row25 : CorrectAt 25 := by unfold CorrectAt; decide +kernel
private theorem row26 : CorrectAt 26 := by unfold CorrectAt; decide +kernel

theorem verified : ∀ j, CorrectAt j := by
  intro j
  have cases : ∀ j : Label, j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 ∨ j = 5 ∨ j = 6 ∨ j = 7 ∨ j = 8 ∨ j = 9 ∨ j = 10 ∨ j = 11 ∨ j = 12 ∨ j = 13 ∨ j = 14 ∨ j = 15 ∨ j = 16 ∨ j = 17 ∨ j = 18 ∨ j = 19 ∨ j = 20 ∨ j = 21 ∨ j = 22 ∨ j = 23 ∨ j = 24 ∨ j = 25 ∨ j = 26 := by decide +kernel
  rcases cases j with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · exact row0
  · exact row1
  · exact row2
  · exact row3
  · exact row4
  · exact row5
  · exact row6
  · exact row7
  · exact row8
  · exact row9
  · exact row10
  · exact row11
  · exact row12
  · exact row13
  · exact row14
  · exact row15
  · exact row16
  · exact row17
  · exact row18
  · exact row19
  · exact row20
  · exact row21
  · exact row22
  · exact row23
  · exact row24
  · exact row25
  · exact row26

def countFor (n : Nat) := ((List.finRange 27).map fun j =>
  if budget j = n then ((List.finRange 81).filter (fun e => representative j e == e)).length
  else 0).sum

theorem counts : countFor 10 = 531 ∧ countFor 9 = 1080 := by decide +kernel

theorem compose {s t u : State} (h : Orbit.From (· = s) t) (g : Orbit.From (· = t) u) :
    Orbit.From (· = s) u := by
  induction g with
  | start hv => exact hv.symm ▸ h
  | change k _ ih => exact .change k ih

def Representatives := ∀ j e, representative j e = e → ∀ t,
  oriented t → matchesTemplate j e t → within t (32 - budget j)

theorem reduceTemplates (f : Representatives) : Templates := by
  rintro j e t ⟨s,hs,ho⟩ ht
  by_cases hd : representative j e = e
  · exact f j e hd t ⟨s,hs,ho⟩ ht
  have small := (OneSide.normalizeFor (fun _ => False) hs (fun ⟨_,h⟩ => h) ho).1
  have moved := compose ho (Symmetry.generated small (toRepresentative j e))
  have h := verified j e
  apply Orbit.expand (P := (· = s)) _ t ho
  intro v hv
  subst v
  apply RawOrbit.undo hs moved
  apply f _ _ h.1 _ ⟨s,hs,moved⟩
  apply (template_iff ..).mpr
  intro i hi
  obtain ⟨hp,hq⟩ := h.2 hd i hi
  rw [← hq]
  exact congrArg _ ((template_iff ..).mp ht _ hp)

theorem representative32 (h : Entrances) (f : Representatives) : upper 32 :=
  raw32 h (reduceTemplates f)

end Fto.Physical
