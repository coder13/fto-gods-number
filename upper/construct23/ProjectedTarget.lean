import ProjectedPalette
import SymmetryInverse

/-! Target-side recognition for a priced B segment between a variable anchor
    and the common access word. The decoded target is a full physical state. -/
namespace Fto.Construct23.ProjectedTarget
open Fto Fto.Algebra Fto.Construct23.ProjectedHead
open Fto.Construct23.ProjectedPalette Fto.Construct23.BOrbitForest
open Fto.Construct23.ArrivalUnion Fto.Construct23.Guard221Symmetry
open Fto.Construct23.SymmetryInverse Fto.Construct23.SymmetryLegalTransfer
open Fto.Construct23.BOrbitKey Fto.Construct23.FullBPhysical
open Fto.Construct23.CheckerSideSwap
open Fto.Construct23.B03Predecessors

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

def encode (s : State) : State := Symmetry.act selector (run s (back headWord))

def decode (t : State) : State :=
  run (Symmetry.act (inverseIndex selector) t) headWord

private theorem selector_involution : inverseIndex (inverseIndex selector) = selector := by
  unfold selector
  decide +kernel

theorem decode_legal {t : State} (ht : legal t) : legal (decode t) :=
  legal_run (paired_transfer ht (inverseIndex selector) 0).1 _

theorem encode_legal {s : State} (hs : legal s) : legal (encode s) :=
  (paired_transfer (legal_run hs _) selector 0).1

theorem decode_encode {s : State} (hs : legal s) : decode (encode s) = s := by
  unfold decode encode
  rw [undo_action _ _ (Symmetry.legal_labels (legal_run hs _)), undo_right]

theorem encode_decode {t : State} (ht : legal t) : encode (decode t) = t := by
  unfold encode decode
  rw [ArrivalUnion.undo, ← selector_involution]
  exact undo_action _ _ (Symmetry.legal_labels ht)

theorem decode_point {s : State} (hs : legal s) (z : Shell.Index × Edge) :
    decode (pointFrom s z) = atKey s z :=
  decode_encode (show legal (atKey s z) from legal_run hs _)

/-- Exact target-side test for this route shape. The radius is charged before
    the common access word; no completeness assumption about a native bitset
    is required. -/
theorem recognizes {s t : State} (hs : legal s) (ht : legal t) (d : Nat) :
    (∃ z, shortKey d z ∧ pointFrom s z = t) ↔ radius s (decode t) d := by
  rw [radius_keys hs]
  constructor
  · rintro ⟨z,hz,he⟩
    exact ⟨z,hz,(decode_point hs z).symm.trans (congrArg decode he)⟩
  · rintro ⟨z,hz,he⟩
    refine ⟨z,hz,?_⟩
    change encode (atKey s z) = t
    rw [he, encode_decode ht]

/-- Exact union membership with a separately charged radius per anchor.
    This is a Boolean union of physical hits, so overlapping entrances do not
    create extra targets. No claim of exhaustive supply is implicit. -/
theorem union_recognizes {ι : Type} (f : ι → State) (hl : ∀ i, legal (f i))
    (d : ι → Nat) {t : State} (ht : legal t) :
    (∃ i z, shortKey (d i) z ∧ pointFrom (f i) z = t) ↔
      ∃ i, radius (f i) (decode t) (d i) := by
  constructor
  · rintro ⟨i,z,hz,he⟩
    exact ⟨i,(recognizes (hl i) ht (d i)).1 ⟨z,hz,he⟩⟩
  · rintro ⟨i,hi⟩
    obtain ⟨z,hz,he⟩ := (recognizes (hl i) ht (d i)).2 hi
    exact ⟨i,z,hz,he⟩

/-- The anchor may be selected separately for each target. Its actual
    certificate price and the target's B radius must fit the total budget. -/
theorem priced_target {s t : State} (hs : legal s) (ht : legal t)
    (ha : ∀ j, good j → s j = frame j) {n d : Nat}
    (hc : within s n) (hr : radius s (decode t) d)
    {k : Nat} (budget : 5 + d + n ≤ k) :
    sliceMatch (nativeSlices 12) t ∧ within t k := by
  obtain ⟨z,hz,he⟩ := (recognizes hs ht d).2 hr
  have hp := selected_from ha z
  have hbase : within (atKey s z) (d+n) := priced_bound hs z hz hc
  obtain ⟨v,hv,hg⟩ := hbase
  have hu : within (run (atKey s z) (back headWord)) k := by
    refine ⟨headWord ++ v, ?_, ?_⟩
    · rw [List.length_append]
      have hh : headWord.length = 5 := rfl
      omega
    · rw [run_append, undo_right]
      exact hg
  have hl := legal_run (show legal (atKey s z) from legal_run hs _) (back headWord)
  have hb := Symmetry.expand (Symmetry.legal_labels hl) hu selector
  exact ⟨he ▸ hp, he ▸ hb⟩

/-- The remaining supply gate for the entire named slice. Each target must
    admit an affordable anchor and a physical B path to its decoded state.
    This theorem does not establish that gate for any particular generator. -/
theorem slice_of_supply {ι : Type} (f : ι → State) (n : ι → Nat)
    (hl : ∀ i, legal (f i)) (hc : ∀ i, within (f i) (n i))
    (ha : ∀ i j, good j → f i j = frame j)
    (supply : ∀ t, legal t → sliceMatch (nativeSlices 12) t →
      ∃ i d, radius (f i) (decode t) d ∧ 5 + d + n i ≤ 21) :
    ∀ t, legal t → sliceMatch (nativeSlices 12) t → within t 21 := by
  intro t ht hm
  obtain ⟨i,d,hr,hb⟩ := supply t ht hm
  exact (priced_target (hl i) ht (ha i) (hc i) hr hb).2

/-- One physical control, with a nontrivial B move. It is already in the
    15-orbit certificate and contributes no additional coverage. -/
theorem control :
    sliceMatch (nativeSlices 12) (encode (step (source 1) (bmove 0))) ∧
      within (encode (step (source 1) (bmove 0))) 11 := by
  have hs := source_legal 1
  have ht : legal (encode (step (source 1) (bmove 0))) :=
    encode_legal (legal_run hs [bmove 0])
  apply priced_target hs ht (source_agrees 1) (source_cost 1) (d := 1)
  · rw [decode_encode (show legal (step (source 1) (bmove 0)) from legal_run hs [bmove 0])]
    exact ⟨[bmove 0], by simpa using bmove_onB 0, by decide, rfl⟩
  · decide

#print axioms recognizes
#print axioms union_recognizes
#print axioms priced_target
#print axioms slice_of_supply
#print axioms control
end Fto.Construct23.ProjectedTarget
