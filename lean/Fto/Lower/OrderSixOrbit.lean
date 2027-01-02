import Fto.Orbit
import Fto.Examples.OrderSix

/-! Extend the checked starts to every image under the six certified
symmetry generators. Enumeration and class sizes are separate claims. -/
namespace Fto.Lower.OrderSixOrbit
open Fto.Examples.OrderSix

def supplied (s : State) : Prop :=
  ∃ i : Fin batch.count, s = Sliced.lane starts i.val

theorem covered (s : State) (hs : Orbit.From supplied s) : within s 23 := by
  refine Orbit.expand (P := supplied) ?_ s hs
  rintro _ ⟨i,rfl⟩
  exact checked i

#print axioms covered
end Fto.Lower.OrderSixOrbit
