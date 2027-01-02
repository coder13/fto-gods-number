import PricedTripleRoute
import ProjectedMultiTarget

namespace Fto.Construct23.PricedTripleControl
open Fto Fto.Construct23.B03TargetSupply Fto.Construct23.B03SupplyOutside
open Fto.Construct23.ProjectedTarget
open Fto.Construct23.B03SegmentSupply
open Fto.Construct23.MultiRunRecognition
open Fto.Construct23.Guard221Symmetry
open Fto.Construct23.PricedTripleRoute
open Fto.Construct23.B03Predecessors
open Fto.Construct23.SymmetryLegalTransfer
open Fto.Construct23.ProjectedPalette Fto.Construct23.ProjectedMultiTarget

set_option maxRecDepth 100000
set_option maxHeartbeats 800000

private theorem apart : ∀ i : Fin 15,
    ¬ (signature (source i)).Perm (signature (decode (chosenTarget 16))) := by
  decide +kernel

theorem outside_palette : chosenTarget 16 ∉ all := by
  intro h
  obtain ⟨i,hi⟩ := (palette_membership (chosen_supply 16).1).1 h
  exact signature_apart (apart i) hi

/-- A selected-slice target with a replayable twelve-run route, outside
    the fifteen-source palette. This is a control, not a new search result. -/
theorem control_schedule :
    ∃ q : List Segment, proper q ∧ 12 ≤ q.length ∧
      (flatten q).length = 21 ∧ goal (run (chosenTarget 16) (flatten q)) := by
  let r := receipt 16
  let b := r.base
  have h₁ := Symmetry.generated (Symmetry.legal_labels (base_bound b).1) r.sym
  have h₃ := Symmetry.generated
    (Symmetry.legal_labels (paired_transfer (base_bound b).1 r.sym 21).1) r.selectSym
  change Orbit.From (· = Symmetry.act r.sym (baseState b))
    (Symmetry.act r.selectSym (Symmetry.act r.sym (baseState b))) at h₃
  obtain ⟨q, hq, hl, hw, hg⟩ := schedule_transport h₁ (baseSchedule b)
    (base_schedule b).1 (base_goal b)
  obtain ⟨u, hu, hul, huw, hug⟩ := schedule_transport h₃ q hq hg
  refine ⟨u, hu, ?_, ?_, ?_⟩
  · rw [hul, hl]
    change 12 ≤ (baseSchedule (1 : Fin 5)).length
    decide +kernel
  · rw [huw, hw]; exact (base_schedule b).2.2.1
  · change goal (run (Symmetry.act r.selectSym (run root r.headWord)) (flatten u))
    rw [receipt_replay]
    exact hug

theorem control_triple :
    ∃ pre a b c post, ∃ q : List Segment,
      q = pre ++ a :: b :: c :: post ∧
      goal (run (chosenTarget 16) (flatten q)) ∧
      b.2.length ≤ 2 ∧ a.2.length + c.2.length ≤ 5 ∧
      (flatten pre).length + (a.2 ++ b.2 ++ c.2).length +
        (flatten post).length ≤ 23 ∧
      (a.2,b.2,c.2) ∈ bank a.1 b.1 c.1 ∧
      keys [a.1,b.1,c.1] (run (chosenTarget 16) (flatten pre))
        (run (run (chosenTarget 16) (flatten pre)) (a.2 ++ b.2 ++ c.2))
        (a.2.length + b.2.length + c.2.length) := by
  obtain ⟨q,hq,hn,hw,hg⟩ := control_schedule
  obtain ⟨pre,a,b,c,post,he,hb,hac,hcost,hm,hk⟩ :=
    forced_keys (chosen_supply 16).1 q hq hn (by omega)
  exact ⟨pre,a,b,c,post,q,he,hg,hb,hac,hcost,hm,hk⟩

/-- Selection is checked in the same frame as the palette list. -/
theorem control_selected : sliceMatch (nativeSlices 12) (chosenTarget 16) := by
  unfold sliceMatch
  decide +kernel

-- The increment follows from outside_palette, all_nodup and all_length;
-- constructing the million-element union is unnecessary.

#print axioms outside_palette
#print axioms control_triple
end Fto.Construct23.PricedTripleControl
