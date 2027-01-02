import B03SegmentSupply
namespace Fto.Construct23.B03SelectedMultiplicity
open Fto Fto.Construct23.B03TargetSupply Fto.Construct23.B03SupplyOutside
set_option maxRecDepth 100000
set_option maxHeartbeats 0

def representative (j : Fin 5) : Fin 80 :=
  (#[0,16,32,48,64] : Array (Fin 80)).getD j.val 0
def index (j : Fin 80) : Fin 5 :=
  (#[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4] : Array (Fin 5)).getD j.val 0

theorem selected_replay (j : Fin 80) :
    chosenTarget j = chosenTarget (representative (index j)) := by
  funext i
  exact (by decide +kernel : ∀ j : Fin 80, ∀ i : Site,
    chosenTarget j i = chosenTarget (representative (index j)) i) j i

def tag (s : State) := s 0 + 64 * s 24

theorem tag_replay : ∀ j : Fin 5,
    tag (chosenTarget (representative j)) =
      (#[1921,1922,1538,1537,1541] : Array Nat).getD j.val 0 := by
  decide +kernel

theorem representatives_distinct :
    Function.Injective (fun j : Fin 5 => chosenTarget (representative j)) := by
  intro i j h
  have he : (#[1921,1922,1538,1537,1541] : Array Nat).getD i.val 0 =
      (#[1921,1922,1538,1537,1541] : Array Nat).getD j.val 0 :=
    (tag_replay i).symm.trans ((congrArg tag h).trans (tag_replay j))
  exact (by decide +kernel : ∀ i j : Fin 5,
    (#[1921,1922,1538,1537,1541] : Array Nat).getD i.val 0 =
      (#[1921,1922,1538,1537,1541] : Array Nat).getD j.val 0 → i = j) i j he

theorem index_representative (j : Fin 5) : index (representative j) = j := by
  exact (by decide +kernel : ∀ j : Fin 5, index (representative j) = j) j

theorem multiplicity : ∀ j : Fin 5,
    ((List.finRange 80).filter (fun i => index i == j)).length = 16 := by
  decide +kernel

/-- Exactly the five representatives occur in the selected frame. -/
theorem selected_range (s : State) :
    (∃ i : Fin 80, chosenTarget i = s) ↔
      ∃ j : Fin 5, chosenTarget (representative j) = s := by
  constructor
  · rintro ⟨i, hi⟩
    exact ⟨index i, (selected_replay i).symm.trans hi⟩
  · rintro ⟨j, hj⟩
    exact ⟨representative j, hj⟩

#print axioms selected_replay
#print axioms representatives_distinct
end Fto.Construct23.B03SelectedMultiplicity
