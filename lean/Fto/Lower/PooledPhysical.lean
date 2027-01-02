import Fto.Lower.PooledTrace
import Fto.Lower.TargetPhysicalSchedule

/-! A pooled trace is sufficient evidence for each owned canonical target.
The physical upper bound still requires exhaustive target coverage and a
sound normalizer. -/
namespace Fto.Lower.PooledPhysical
open Fto Fto.Lower.TargetSchedule

theorem upper23
    (seed : State → List Move → Prop)
    (sound : ∀ s w, seed s w → w.length ≤ 23 ∧ goal (run s w))
    (normal : State → Nat) (rep : Nat → State) (canonical : Nat → Bool)
    (bound : ∀ s, legal s → normal s < rawCount)
    (canon : ∀ s, legal s → canonical (normal s) = true)
    (transport : ∀ s, legal s → ∃ a : Symmetry.Index, s = Symmetry.act a (rep (normal s)))
    {count : Nat} (owner : Nat → Fin count)
    (checked : ∀ j i, i ∈ (owned rawCount count owner j).filter canonical →
      ∃ w, PooledTrace.Trace seed (rep i) w) : upper 23 := by
  apply TargetPhysicalSchedule.upper23 normal rep canonical bound canon transport owner
  intro j i hi
  obtain ⟨w,hw⟩ := checked j i hi
  exact PooledTrace.within23 sound hw

#print axioms upper23
end Fto.Lower.PooledPhysical
