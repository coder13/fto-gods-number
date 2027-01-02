import MixedPricedPortfolio
import SymmetryInverse

/-! Physical uniqueness for charged access to the translated catalogue,
    and a raw-word capacity calculation. No shortest-word assumption. -/
namespace Fto.Construct23.MixedAccessCapacity
open Fto Fto.Fibre Fto.Algebra
open Fto.Construct23.MixedSliceTranslations Fto.Construct23.WeakSliceFiber
open Fto.Construct23.ArrivalUnion

private theorem legal_bounded {s : State} (hs : legal s) : ∀ i, s i < 60 := by
  obtain ⟨w,hw⟩ := hs
  rw [← hw]
  suffices ∀ w : List Move, ∀ t : State, (∀ i, t i < 60) →
      ∀ i, run t w i < 60 from this w solved
        (by decide +kernel : ∀ i : Site, solved i < 60)
  intro v
  induction v with
  | nil => exact fun t ht => ht
  | cons m v ih => exact fun t ht => ih (step t m) (fun i => ht (src m i))

/-- Each fixed frame, access word and destination identifies at most one
    legal source. This is the injectivity needed for a capacity bound. -/
theorem source_unique (a : Symmetry.Index) (w : List Move)
    {s t : State} (hs : legal s) (ht : legal t)
    (h : Symmetry.act a (run s w) = Symmetry.act a (run t w)) : s = t :=
  Fto.Construct23.ArrivalUnion.TailImages.run_injective w (Fto.Construct23.SymmetryInverse.act_injective a _ _
    (legal_bounded (legal_run hs w)) (legal_bounded (legal_run ht w)) h)

/-- Number of raw words over the sixteen turns, including the empty word. -/
def words : Nat → Nat
  | 0 => 1
  | n+1 => 1 + 16 * words n

/-- Sum of raw access-word slots with the suffix's actual price charged.
    This overcounts physical sources, since different routes may meet. -/
def slots : Nat :=
  ((List.finRange 81).map (fun a => words (7 - (suffix a).length))).sum

theorem slots_value : slots = 286522849 := by decide +kernel

/-- Each slot has 576 frames and 11,520 possible core indices. -/
theorem capacity_value : slots * 576 * 11520 = 1901228094996480 := by
  rw [slots_value]

theorem below_one_slice : slots * 576 * 11520 <
    369600 * 239500800 * 11520 := by
  rw [capacity_value]
  decide +kernel

#print axioms source_unique
#print axioms slots_value
#print axioms below_one_slice
end Fto.Construct23.MixedAccessCapacity
