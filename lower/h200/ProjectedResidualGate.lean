import ProjectedTarget
import B03Classification

/-! Exact target-owned residual gate for the pinned 15-source inventory.
    The global access theorem remains a separate premise. -/
namespace Fto.Construct23.ProjectedResidualGate
open Fto Fto.Construct23.ProjectedPalette Fto.Construct23.ProjectedTarget
open Fto.Construct23.BOrbitForest Fto.Construct23.FullBPhysical
open Fto.Construct23.BOrbitKey Fto.Construct23.CheckerSideSwap
open Fto.Construct23.B03Classification Fto.Construct23.B03Puncture
open Fto.Construct23.Guard221Symmetry Fto.Construct23.B03Predecessors

/-- Membership of the decoded physical state in one of the 15 B orbits. -/
def covered (t : State) : Prop := ∃ i : Fin 15, Reaches (source i) (decode t)

theorem reaches_radius {s t : State} (hs : legal s) :
    Reaches s t ↔ radius s t 11 := by
  constructor
  · rintro ⟨w,hw,he⟩
    obtain ⟨v,hv,hn,hf⟩ := eleven_native w hw
    exact ⟨v,hv,hn,(hf s (bounded_legal hs)).trans he⟩
  · rintro ⟨w,hw,_,he⟩
    exact ⟨w,hw,he⟩

/-- A target belongs to the pinned inventory precisely when it has
    a B route within the charged 21-turn budget. -/
theorem covered_iff_priced (t : State) :
    covered t ↔ ∃ i : Fin 15, ∃ d, radius (source i) (decode t) d ∧
      5 + 5 + d ≤ 21 := by
  constructor
  · rintro ⟨i,hi⟩
    exact ⟨i,11,(reaches_radius (source_legal i)).1 hi,by decide⟩
  · rintro ⟨i,d,⟨w,hw,hn,he⟩,_⟩
    exact ⟨i,w,hw,he⟩

/-- The target-owned orbit predicate is exactly membership in the
    previously certified finite inventory. -/
theorem covered_iff {t : State} (ht : legal t) : covered t ↔ t ∈ all := by
  constructor
  · rintro ⟨i,hi⟩
    obtain ⟨z,hz⟩ := (reaches_atKey (source_legal i)).1 hi
    obtain ⟨k,hk⟩ := index_surj z
    apply List.mem_flatMap.mpr
    refine ⟨i,List.mem_finRange _,?_⟩
    apply List.mem_map.mpr
    refine ⟨k,List.mem_finRange _,?_⟩
    change pointFrom (source i) (index k) = t
    rw [hk]
    change encode (atKey (source i) z) = t
    rw [hz, encode_decode ht]
  · intro h
    obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp h
    obtain ⟨k,_,hk⟩ := List.mem_map.mp hi
    refine ⟨i,?_⟩
    change pointFrom (source i) (index k) = t at hk
    rw [← hk, decode_point (source_legal i)]
    exact atKey_reaches _ _

/-- Every legal covered target has a charged 21-turn certificate. -/
theorem covered_bound {t : State} (ht : legal t) (h : covered t) : within t 21 :=
  (all_spec t ((covered_iff ht).1 h)).2.2

/-- The outstanding supply obligation is restricted to targets outside
    both the certified inventory and the B03 orbit. -/
theorem upper_of_residual
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected nativeSlices t)
    (residual : ∀ s, legal s → selected nativeSlices s →
      ¬ orbit03 s → ¬ covered s → within s 21) : upper 23 := by
  apply upper_B03_checked access
  intro s hs hsel ho
  classical
  by_cases hc : covered s
  · exact covered_bound hs hc
  · exact residual s hs hsel ho hc

#print axioms covered_iff
#print axioms covered_iff_priced
#print axioms covered_bound
#print axioms upper_of_residual
end Fto.Construct23.ProjectedResidualGate
