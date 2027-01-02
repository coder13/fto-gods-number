import GuardBoundaryControl

/-! A concrete 21-turn family inside one selected named slice.
    A short entrance is followed by existing body-fixed corner words. -/
namespace Fto.Construct23.GuardSelectedCornerFamily
open Fto Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardBoundaryControl
open Fto.Construct23.GuardPatternTransfer Fto.Construct23.TraceCapacity
set_option maxRecDepth 30000
set_option maxHeartbeats 100000000

def entrance : List Move := [8,9,8,1]

theorem goal_solved : goal solved := by
  refine ⟨0, ?_⟩
  funext i
  exact (by decide +kernel : ∀ j : Site,
    solved j = solved (Fin.ofNat 60 (readSite (frameRow 0) j))) i

theorem entrance_slice : sliceMatch selected (run solved entrance) := by
  intro i
  exact (by decide +kernel : ∀ j : Fin 12,
    run solved entrance (Fto.Construct23.GuardSideCodec.slot false j) = selected.colors j) i

/-- These short words are drawn from the existing universal corner bank. -/
def words : List (List Move) := [
  [],
  [12,13,3,4,11,5,3,12,2,7,3,15,11,10,4,11],
  [9,14,0,1,8,6,0,9,7,2,0,10,15,8,1,8],
  [11,5,14,11,1,3,6,11,9,11,14,0,3,8,11,6,13],
  [8,6,13,8,4,0,5,8,12,8,13,3,0,11,8,5,14],
  [12,2,13,3,4,11,5,3,12,7,3,15,11,10,4,11],
  [9,7,14,0,1,8,6,0,9,2,0,10,15,8,1,8],
  [12,10,13,3,4,11,5,3,12,10,7,3,15,11,10,4,11],
  [9,15,14,0,1,8,6,0,9,15,2,0,10,15,8,1,8],
  [10,6,11,9,3,14,11,1,6,3,14,2,3,4,11,12],
  [8,12,13,0,5,8,4,0,13,7,1,0,9,15,8,5],
  [11,9,14,3,6,11,1,3,14,2,4,3,12,11,10,6],
  [9,3,13,9,4,1,5,9,12,9,13,7,1,15,9,5,11],
  [9,14,3,6,11,1,3,14,2,4,3,12,11,10,6,11],
  [5,1,4,1,13,9,12,1,5,11,1,3,13,1,7,9,15],
  [5,8,12,0,13,8,4,5,0,13,7,0,1,8,9,15],
  [1,15,11,0,3,7,11,8,11,15,5,3,13,11,7,9,11],
  [15,11,0,3,7,11,8,11,15,5,3,13,11,7,9,11,1],
  [3,13,9,4,1,5,9,12,9,13,7,1,15,9,5,11,9],
  [1,4,1,13,9,12,1,5,11,1,3,13,1,7,9,15,5],
  [5,14,11,1,3,6,11,9,11,14,0,3,8,11,6,13,11],
  [1,5,8,12,0,13,8,4,15,5,0,13,7,0,1,8,1],
  [3,9,8,6,0,1,8,14,8,9,4,0,12,8,1,11,8],
  [13,6,12,1,5,9,4,1,13,2,1,10,14,9,5,9],
  [15,2,8,3,7,11,0,3,15,6,3,14,11,10,7,11],
  [11,12,13,3,4,11,5,3,12,2,7,3,15,11,10,4],
  [10,15,11,0,2,8,3,0,10,15,5,0,13,15,8,2,8],
  [14,13,9,4,6,12,1,4,14,13,7,4,15,13,12,6,12],
  [9,3,6,11,1,3,14,4,3,12,11,10,6,11,14,2],
  [12,9,14,4,6,12,1,4,14,5,7,4,15,13,12,6],
  [8,10,11,0,2,8,3,0,10,7,5,0,13,15,8,2],
  [5,9,12,1,13,9,4,5,1,13,1,6,2,9,10,14],
  [8,15,3,7,11,0,3,15,2,6,3,14,11,10,7,11],
  [12,13,1,5,9,4,1,13,6,2,1,10,14,9,5,9],
  [15,6,12,9,4,14,12,1,13,6,4,14,5,4,7,12],
  [14,2,9,3,6,11,1,3,14,4,3,12,11,10,6,11],
  [8,3,9,8,6,0,1,8,14,8,9,4,0,12,8,1,11],
  [9,12,13,1,5,9,4,1,13,6,2,1,10,14,9,5],
  [6,11,9,3,14,11,1,10,6,3,14,2,3,4,11,12],
  [7,6,12,9,4,14,12,1,13,6,4,14,5,4,7,12,7],
  [10,8,3,0,2,8,11,8,10,6,0,14,8,2,12,8,4],
  [4,10,8,3,0,2,8,11,8,10,6,0,14,8,2,12,8],
  [12,0,5,8,4,0,13,1,0,9,8,15,5,8,13,7],
  [14,10,9,3,6,11,1,3,14,10,4,3,12,11,10,6,11],
  [12,0,14,12,1,4,6,12,9,12,14,2,4,10,12,6,8],
  [12,13,0,5,8,4,0,13,7,1,0,9,15,8,5,8],
  [13,7,12,0,5,8,4,0,13,1,0,9,15,8,5,8],
  [8,4,10,8,3,0,2,8,11,8,10,6,0,14,8,2,12],
  [5,6,12,9,4,14,12,1,5,6,4,14,5,4,7,12,15],
  [0,12,11,5,3,4,11,13,11,12,1,3,9,11,4,8,11],
  [4,6,11,9,3,14,11,1,10,6,3,14,3,2,4,11,4],
  [11,8,15,3,7,11,0,3,15,2,6,3,14,11,10,7],
  [2,6,11,9,3,14,11,1,2,6,3,14,2,3,4,11,12],
  [14,12,1,4,6,12,9,12,14,2,4,10,12,6,8,12,0],
  [0,14,12,1,4,6,12,9,12,14,2,4,10,12,6,8,12],
  [2,8,11,0,10,8,3,2,0,10,0,7,5,8,13,15],
  [8,3,7,11,0,3,15,6,3,14,11,10,7,11,15,2],
  [14,5,9,4,6,12,1,4,14,7,4,15,13,12,6,12],
  [6,12,9,4,14,12,1,13,6,4,14,5,4,7,12,15],
  [10,7,11,0,2,8,3,0,10,5,0,13,15,8,2,8],
  [10,11,0,2,8,3,0,10,7,5,0,13,15,8,2,8],
  [8,9,14,0,1,8,6,0,9,7,2,0,10,15,8,1],
  [15,10,8,3,7,11,0,3,15,10,6,3,14,11,10,7,11],
  [9,14,4,6,12,1,4,14,5,7,4,15,13,12,6,12],
  [0,6,0,9,8,14,0,1,11,0,3,9,0,4,8,12,1],
  [13,14,12,1,5,9,4,1,13,14,2,1,10,14,9,5,9]
]

theorem words_ok : ∀ w ∈ words, w.length ≤ 17 ∧
    ∀ i : Site, 24 ≤ i.val → pull w i = i := by
  decide +kernel

theorem word_preserves_slice (s : State) (w : List Move) (hw : w ∈ words)
    (hs : sliceMatch selected s) : sliceMatch selected (run s w) := by
  intro i
  rw [read_pull]
  have hi : 24 ≤ (Fto.Construct23.GuardSideCodec.slot false i).val := by
    exact (by decide +kernel : ∀ j : Fin 12, 24 ≤ (Fto.Construct23.GuardSideCodec.slot false j).val) i
  change s (pull w (Fto.Construct23.GuardSideCodec.slot false i)) = _
  rw [(words_ok w hw).2 _ hi]
  exact hs i

def state (w : List Move) : State := run solved (entrance ++ w)

theorem state_slice (w : List Move) (hw : w ∈ words) :
    sliceMatch selected (state w) := by
  unfold state
  rw [run_append]
  exact word_preserves_slice _ w hw entrance_slice

theorem state_legal (w : List Move) : legal (state w) := ⟨_,rfl⟩

theorem state_solved (w : List Move) (hw : w ∈ words) : within (state w) 21 := by
  refine ⟨back (entrance ++ w), ?_, ?_⟩
  · rw [back_length, List.length_append]
    have := (words_ok w hw).1
    have : entrance.length = 4 := rfl
    omega
  · unfold state
    rw [run_back]
    exact goal_solved

def signature (s : State) : List Nat :=
  (List.finRange 24).map fun i => s ⟨i.val, by omega⟩

theorem nodup_of_map {α β : Type} (f : α → β) (xs : List α)
    (h : (xs.map f).Nodup) : xs.Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx,ht⟩ := List.nodup_cons.mp h
    apply List.nodup_cons.mpr
    refine ⟨?_,ih ht⟩
    intro hm
    exact hx (List.mem_map.mpr ⟨x,hm,rfl⟩)

/-- Distinctness is checked on actual corner values after the entrance. -/
theorem signatures_distinct : ((words.map state).map signature).Nodup := by
  decide +kernel

theorem states_distinct : (words.map state).Nodup :=
  nodup_of_map signature _ signatures_distinct

theorem family_count : (words.map state).length = 66 := by
  rw [List.length_map]
  decide +kernel

theorem family_covered :
    ∀ s ∈ words.map state, legal s ∧ sliceMatch selected s ∧ within s 21 := by
  intro s hs
  obtain ⟨w,hw,rfl⟩ := List.mem_map.mp hs
  exact ⟨state_legal w, state_slice w hw, state_solved w hw⟩

#print axioms words_ok
#print axioms states_distinct
#print axioms family_count
#print axioms family_covered
end Fto.Construct23.GuardSelectedCornerFamily
