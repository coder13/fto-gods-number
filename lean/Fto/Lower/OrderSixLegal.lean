import Fto.Frames
import Fto.Lower.Batch
import Fto.Lower.OrderSixOrbit

/-! A verified solution also certifies reachability. The frame witness
is used only for legality and adds no moves to the solution bound. -/
namespace Fto.Lower

theorem legal_of_within {s : State} {n : Nat} (h : within s n) : legal s := by
  obtain ⟨w,_,r,e⟩ := h
  rw [(run_eq s (Orbit.frame r) w).mp e]
  exact legal_run (Physical.Frames.reachable r) (undo w)

namespace OrderSixOrbit

theorem covered_legal (s : State) (hs : Orbit.From supplied s) : legal s :=
  legal_of_within (covered s hs)

end OrderSixOrbit
end Fto.Lower
