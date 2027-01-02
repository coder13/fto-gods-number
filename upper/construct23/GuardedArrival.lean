import MultiArrivalCover

/-! A sparse producer may certify only the arrivals selected by its guards.
    Alignment and price are required for the selected arrival in the same
    physical frame. No disjointness assumption is needed for soundness. -/
namespace Fto.Construct23.MultiArrivalCover
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

theorem covered_guarded (a : State) (ha : bounded a)
    (pick : Shell.Index → Edge → Arrival)
    (align : ∀ c e, aligned a (pick c e))
    (price : ∀ c e, affordable (pick c e))
    (fit : ∀ c e, Fits (pick c e) c e)
    (u : List Shift) : within (run a (u.map bmove)) 23 := by
  obtain ⟨c,hc⟩ := Shell.represented HA.valid u
  obtain ⟨c',e',hit,hc',he'⟩ := fit c (eWord u)
  obtain ⟨hd,hcost⟩ := price c (eWord u)
  obtain ⟨v,hv,hcv,hev⟩ := Shell.witness HA.valid (pick c (eWord u)).radius hd c' e' hit
  have hc'' : cWord ((pick c (eWord u)).bridge ++ v) = cWord u := by
    rw [c_append, hcv, ← hc]
    funext i
    exact hc' i
  have he'' : eWord ((pick c (eWord u)).bridge ++ v) = eWord u := by
    rw [eWord_append, hev, he']
  have eq := same_run hc'' he'' a ha
  apply forward (frame_goal (pick c (eWord u)).frameId)
    ((pick c (eWord u)).head ++ v.map bmove)
  · rw [List.length_append, List.length_map]
    omega
  · rw [run_append, ← align c (eWord u), ← run_append, ← List.map_append, eq]

theorem covered_guarded_native (a : State) (ha : bounded a)
    (pick : Shell.Index → Edge → Arrival)
    (align : ∀ c e, aligned a (pick c e))
    (price : ∀ c e, affordable (pick c e))
    (fit : ∀ c e, Fits (pick c e) c e)
    (w : List Move) (hw : ∀ m ∈ w, onB m) : within (run a w) 23 := by
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu]
  exact covered_guarded a ha pick align price fit u

#print axioms covered_guarded_native
end Fto.Construct23.MultiArrivalCover
