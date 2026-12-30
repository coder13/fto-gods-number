import Fto.SingleSideCore
import Fto.AllShapes

namespace Fto.Physical.SingleSide
open Projection

/-- Interface to the uniform and refined slot tests. A coordinate decoder
may return a legal start in a different frame, provided it exhibits the
orbit change from that start to the actual normalized state. -/
theorem ofStarts {u : State} {t : Uniform.Table} {state : Refinement.Start}
    (decode : ∀ e : Algebra.Edge, ∀ v, oriented v → sameCentre false u v →
      sameEdges (OneSide.shift u e) v →
      ∃ x c i, let s := state x (t.cornerInv c) i
               legal s ∧ Orbit.From (· = s) v)
    (test : ∀ x c i, legal (state x (t.cornerInv c) i) →
      within (state x (t.cornerInv c) i) 32) : Fibre32 u := by
  intro e v hv hc he
  obtain ⟨x,c,i,hs,ho⟩ := decode e v hv hc he
  exact Orbit.expand (fun _ h => h.symm ▸ test x c i hs) _ ho

end Fto.Physical.SingleSide
