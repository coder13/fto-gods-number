import ArrivalUnion

/-! Charge every stage of a mixed route. A normalized destination receives
    credit only after the normalizer is included in the physical replay. -/
namespace Fto.Construct23.MixedRoute
open Fto Fto.Construct23.ArrivalUnion

theorem covered (start dest : State) (head tail : List Move)
    (initial : goal start) (replay : run (run start head) tail = dest)
    (budget : head.length + tail.length ≤ 23) : within dest 23 := by
  refine ⟨back (head ++ tail), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using budget
  · have e : run dest (back (head ++ tail)) = start := by
      have e : run start (head ++ tail) = dest := (run_append start head tail).trans replay
      rw [← e]
      exact undo start (head ++ tail)
    rw [e]
    exact initial

/-- A transfer is only valid in the destination frame when its complete
    endpoint is checked and both portions are priced. -/
theorem checked (start dest : State) (head tail : List Move)
    (initial : goal start) (endpoint : run start (head ++ tail) = dest)
    (budget : (head ++ tail).length ≤ 23) : within dest 23 := by
  apply covered start dest head tail initial
  · rwa [run_append] at endpoint
  · simpa only [List.length_append] using budget

#print axioms covered
#print axioms checked
end Fto.Construct23.MixedRoute
