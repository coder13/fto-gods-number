import Fto.BitLabels
import Fto.EdgePlanes
import Fto.StepPlanes

namespace Fto.Physical.ProductGraph.BitDownhill
open Projection

def failed (w : Network) (c : C) (m : Move) (f : Face) :=
  rejected (routed w EdgePlanes.all) (StepPlanes.moved EdgePlanes.all c m) f &&& (2^Width - 1)

theorem physical {w : Network} {c : C} {m : Move}
    (hw : BitRoute.valid w = true)
    (hp : BitRoute.route w (2^Width - 1) = 2^Width - 1)
    (ok : ∀ f : Face, failed w c m f = 0) : Verified c m w := by
  apply verified (p := EdgePlanes.all) (b := StepPlanes.moved EdgePlanes.all c m)
    hw hp EdgePlanes.read _ ok
  intro q hq j x _
  rw [← hq]
  exact StepPlanes.read EdgePlanes.all EdgePlanes.read q m j x

end Fto.Physical.ProductGraph.BitDownhill
