import CornerInterleaved
namespace Fto.Construct23.CornerInterleavedControl
open Fto Fto.Algebra Fto.Construct23.CornerInterleaved
open Fto.Construct23.CheckerSideSwap
set_option maxHeartbeats 0
def samples : List (List Move × Nat) := [
  (raw ⟨⟨[2,5], by decide⟩, 2, 6, 3⟩, 5645640791963760495)
  ,(raw ⟨⟨[2,5], by decide⟩, 2, 2, 3⟩, 5645648458480449390)
  ,(raw ⟨⟨[1,6], by decide⟩, 7, 6, 2⟩, 5646212495060268150)
  ,(raw ⟨⟨[6,7], by decide⟩, 3, 0, 4⟩, 5647335092171338350)
  ,(raw ⟨⟨[1,3], by decide⟩, 3, 2, 2⟩, 5719387205881000560)
  ,(raw ⟨⟨[2,3,5], by decide⟩, 3, 2, 2⟩, 5862946015303398000)
  ,(raw ⟨⟨[1,4,6,7], by decide⟩, 2, 1, 4⟩, 6007899035450505330)
  ,(raw ⟨⟨[3,6], by decide⟩, 2, 4, 1⟩, 6152303352252036210)
  ,(raw ⟨⟨[2,4,5], by decide⟩, 2, 6, 3⟩, 6366205737226762095)
  ,(raw ⟨⟨[2,4,5,7], by decide⟩, 1, 4, 3⟩, 6509779879749644655)
  ,(raw ⟨⟨[0,5], by decide⟩, 6, 3, 7⟩, 6727068674788782450)
  ,(raw ⟨⟨[3,5], by decide⟩, 4, 3, 6⟩, 7376140066855548270)
]
theorem replay : ∀ x ∈ samples, Fto.Construct23.VariableCheckerScores8.code (run solved x.1) = x.2 := by
  decide +kernel
#print axioms replay
end Fto.Construct23.CornerInterleavedControl
