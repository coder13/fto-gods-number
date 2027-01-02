import ShortRunGenerator

/-! A four-run control for the finite generator. The native census is separate. -/
namespace Fto.Construct23.ShortRunPilot
open Fto Fto.Algebra Fto.Construct23.MultiRunRecognition
open Fto.Construct23.MultiRunMeet Fto.Construct23.ShortRunGenerator
open Fto.Construct23.ArrivalUnion Fto.Construct23.CheckerSideSwap
open Fto.Construct23.AlternatingRecognition

def target : State := run solved [0,3,0,3]

-- Link the control to the exact byte order used by short_run_pilot.py.
theorem target_native : List.ofFn target =
    [2,6,0,4,5,7,1,3,4,1,7,2,6,5,3,0,5,6,2,7,1,4,0,3,
     24,35,26,29,28,25,30,27,32,33,34,31,41,37,37,41,37,36,38,38,
     38,40,42,40,42,40,39,36,36,41,39,39,42,43,43,43] := by decide +kernel

theorem side_a_native : ∀ m : Move, onSide false m ↔
    m = 0 ∨ m = 1 ∨ m = 2 ∨ m = 5 ∨ m = 8 ∨ m = 9 ∨ m = 10 ∨ m = 13 := by
  unfold onSide onA
  decide +kernel

private theorem a0 : onSide false 0 := ⟨0,rfl⟩
private theorem b3 : onSide true 3 := by
  change onB 3
  decide +kernel

theorem control : keys [false,true,false,true] solved target 4 := by
  apply (keys_iff _ ⟨[],rfl⟩ 4).2
  refine ⟨[0],1,3,?_,by decide,by decide,?_⟩
  · simp only [List.mem_singleton, forall_eq]; exact a0
  refine ⟨[3],1,2,?_,by decide,by decide,?_⟩
  · simp only [List.mem_singleton, forall_eq]; exact b3
  refine ⟨[0],1,1,?_,by decide,by decide,?_⟩
  · simp only [List.mem_singleton, forall_eq]; exact a0
  refine ⟨[3],1,0,?_,by decide,by decide,?_⟩
  · simp only [List.mem_singleton, forall_eq]; exact b3
  rfl

theorem generated : ∃ w ∈ generate [false,true,false,true] 4,
    run solved w = target :=
  (generate_iff _ ⟨[],rfl⟩ 4).2 control

theorem bound : legal target ∧ within target 4 := by
  refine ⟨⟨[0,3,0,3],rfl⟩,?_⟩
  exact keys_bound _ ⟨[],rfl⟩ control ⟨[],by decide,solved_goal⟩

#print axioms control
#print axioms generated
#print axioms bound
end Fto.Construct23.ShortRunPilot
