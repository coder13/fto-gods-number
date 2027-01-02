import ProjectedTarget
import MultiRunMeet

/-! Target-owned alternating searches into the projected access frame. -/
namespace Fto.Construct23.ProjectedMultiTarget
open Fto Fto.Algebra Fto.Construct23.ProjectedTarget Fto.Construct23.ProjectedHead
open Fto.Construct23.ProjectedPalette Fto.Construct23.MultiRunRecognition
open Fto.Construct23.MultiRunMeet Fto.Construct23.Guard221Symmetry
open Fto.Construct23.B03Predecessors Fto.Construct23.ArrivalUnion
open Fto.Construct23.CheckerSideSwap Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.GuardSideCodec Fto.Construct23.SymmetryLegalTransfer
open Fto.Construct23.BOrbitForest Fto.Construct23.FullBPhysical

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

/-- The search can start at the target. The inverse access and every
    intermediate join use the complete physical state. -/
theorem target_iff (bs : List Bool) {s t : State} (hs : legal s) (ht : legal t)
    (d : Nat) : keys bs (decode t) s d ↔ keys bs.reverse s (decode t) d := by
  constructor
  · exact keys_reverse bs (decode_legal ht)
  · intro h
    have hr := keys_reverse bs.reverse hs h
    simpa only [List.reverse_reverse] using hr

/-- A target-side search meets an independently certified anchor. Each
    board run is charged inside `d`, and the common access word costs five. -/
theorem priced_multi (bs : List Bool) {s t : State} (hs : legal s) (ht : legal t)
    {n d k : Nat} (hc : within s n) (hit : keys bs (decode t) s d)
    (budget : 5 + d + n ≤ k) : within t k := by
  have h := keys_bound bs.reverse hs ((target_iff bs hs ht d).1 hit) hc
  obtain ⟨v,hv,hg⟩ := h
  have hu : within (run (decode t) (back headWord)) k := by
    refine ⟨headWord ++ v, ?_, ?_⟩
    · rw [List.length_append]
      have hh : headWord.length = 5 := rfl
      omega
    · rw [run_append, undo_right]
      exact hg
  have hl := legal_run (decode_legal ht) (back headWord)
  have hb := Symmetry.expand (Symmetry.legal_labels hl) hu selector
  change within (encode (decode t)) k at hb
  rw [encode_decode ht] at hb
  exact hb

theorem slice_gate {ι : Type} (f : ι → State) (n : ι → Nat)
    (hl : ∀ i, legal (f i)) (hc : ∀ i, within (f i) (n i))
    (supply : ∀ t, legal t → sliceMatch (nativeSlices 12) t →
      ∃ i bs d, keys bs (decode t) (f i) d ∧ 5 + d + n i ≤ 21) :
    ∀ t, legal t → sliceMatch (nativeSlices 12) t → within t 21 := by
  intro t ht hm
  obtain ⟨i,bs,d,hb,hk⟩ := supply t ht hm
  exact priced_multi bs (hl i) ht (hc i) hb hk

/-- Exact collision check with the previously certified 15-orbit union.
    A new multi-run hit is additional only if all these tests fail. -/
theorem palette_membership {t : State} (ht : legal t) :
    t ∈ ProjectedPalette.all ↔ ∃ i : Fin 15, Reaches (source i) (decode t) := by
  constructor
  · intro h
    obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp h
    obtain ⟨j,_,hj⟩ := List.mem_map.mp hi
    refine ⟨i,?_⟩
    have he : pointFrom (source i) (index j) = t := hj
    have hd := (decode_point (source_legal i) (index j)).symm.trans (congrArg decode he)
    exact hd ▸ atKey_reaches (source i) (index j)
  · rintro ⟨i,hi⟩
    obtain ⟨z,hz⟩ := (reaches_atKey (source_legal i)).1 hi
    obtain ⟨j,hj⟩ := index_surj z
    apply List.mem_flatMap.mpr
    refine ⟨i,List.mem_finRange _,List.mem_map.mpr ⟨j,List.mem_finRange _,?_⟩⟩
    change pointFrom (source i) (index j) = t
    change encode (atKey (source i) (index j)) = t
    rw [hj,hz,encode_decode ht]

private theorem control_forward :
    keys [false,true,false] frame (source 1) 5 := by
  apply (keys_iff _ (goal_legal ⟨3,rfl⟩) _).2
  change words [false,true,false] frame (source 1) 5
  refine ⟨[10],1,4,?_,by decide,by decide,?_⟩
  · intro m hm
    simp at hm
    subst m
    change ∃ i : Shift, move i = 10
    decide +kernel
  refine ⟨[12,3,4],3,1,?_,by decide,by decide,?_⟩
  · intro m hm
    simp at hm
    rcases hm with rfl | rfl | rfl <;> change onB _ <;> decide +kernel
  refine ⟨[2],1,0,?_,by decide,by decide,?_⟩
  · intro m hm
    simp at hm
    subst m
    change ∃ i : Shift, move i = 2
    decide +kernel
  rfl

/-- A real three-run control. It is already in the palette certificate, so
    this validates transport and charging without adding coverage. -/
theorem control : within (encode (source 1)) 10 := by
  have ht := encode_legal (source_legal 1)
  have hr := keys_reverse [false,true,false] (goal_legal ⟨3,rfl⟩) control_forward
  change keys [false,true,false] (source 1) frame 5 at hr
  have hd : keys [false,true,false] (decode (encode (source 1))) frame 5 := by
    rw [decode_encode (source_legal 1)]
    simpa only [List.reverse_cons, List.reverse_nil, List.nil_append,
      List.cons_append] using hr
  exact priced_multi [false,true,false] (goal_legal ⟨3,rfl⟩) ht
    (show within frame 0 from ⟨[],by decide,⟨3,rfl⟩⟩) hd (by decide)

theorem control_already_covered : encode (source 1) ∈ ProjectedPalette.all := by
  apply (palette_membership (encode_legal (source_legal 1))).2
  refine ⟨1,?_⟩
  rw [decode_encode (source_legal 1)]
  exact ⟨[],by simp,rfl⟩

#print axioms target_iff
#print axioms priced_multi
#print axioms slice_gate
#print axioms palette_membership
#print axioms control
end Fto.Construct23.ProjectedMultiTarget
