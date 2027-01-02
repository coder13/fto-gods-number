import GuardSelectedCornerFamily

/-! A second distinct base entrance into the same selected slice. -/
namespace Fto.Construct23.GuardSecondCornerFamily
open Fto Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardBoundaryControl
open Fto.Construct23.GuardSelectedCornerFamily Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.TraceCapacity
set_option maxRecDepth 30000
set_option maxHeartbeats 100000000

def entrance2 : List Move := [9,0,1,0]

theorem entrance2_slice : sliceMatch selected (run solved entrance2) := by
  intro i
  exact (by decide +kernel : ∀ j : Fin 12,
    run solved entrance2 (Fto.Construct23.GuardSideCodec.slot false j) = selected.colors j) i

def state2 (w : List Move) : State := run solved (entrance2 ++ w)

theorem state2_slice (w : List Move) (hw : w ∈ words) :
    sliceMatch selected (state2 w) := by
  unfold state2
  rw [run_append]
  exact word_preserves_slice _ w hw entrance2_slice

theorem state2_solved (w : List Move) (hw : w ∈ words) : within (state2 w) 21 := by
  refine ⟨back (entrance2 ++ w), ?_, ?_⟩
  · rw [back_length, List.length_append]
    have := (words_ok w hw).1
    have : entrance2.length = 4 := rfl
    omega
  · unfold state2
    rw [run_back]
    exact goal_solved

theorem second_distinct : (words.map state2).Nodup := by
  apply nodup_of_map signature
  decide +kernel

private theorem first_edge (w : List Move) (h : w ∈ words) : state w 25 = 27 := by
  unfold state
  rw [run_append, read_pull]
  rw [(words_ok w h).2 25 (by decide)]
  decide +kernel

private theorem second_edge (w : List Move) (h : w ∈ words) : state2 w 25 = 35 := by
  unfold state2
  rw [run_append, read_pull]
  rw [(words_ok w h).2 25 (by decide)]
  decide +kernel

def family : List State := words.map state ++ words.map state2

theorem family_distinct : family.Nodup := by
  apply List.nodup_append.mpr
  refine ⟨states_distinct,second_distinct,?_⟩
  intro a ha b hb eq
  obtain ⟨u,hu,rfl⟩ := List.mem_map.mp ha
  obtain ⟨v,hv,rfl⟩ := List.mem_map.mp hb
  have h := congrArg (fun s : State => s 25) eq
  rw [first_edge u hu, second_edge v hv] at h
  contradiction

theorem family_length : family.length = 132 := by
  unfold family
  rw [List.length_append, List.length_map, List.length_map]
  have h : words.length = 66 := by simpa using family_count
  omega

theorem family_sound : ∀ s ∈ family,
    legal s ∧ sliceMatch selected s ∧ within s 21 := by
  intro s hs
  rcases List.mem_append.mp hs with h | h
  · exact family_covered s h
  · obtain ⟨w,hw,rfl⟩ := List.mem_map.mp h
    exact ⟨⟨_,rfl⟩,state2_slice w hw,state2_solved w hw⟩

#print axioms family_distinct
#print axioms family_length
#print axioms family_sound
end Fto.Construct23.GuardSecondCornerFamily
