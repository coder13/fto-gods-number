import Fto.Lower.NeighborPrefix
import Fto.Orbit

/-! Soundness of an acyclic pool of explicit solving scrambles.
A trace retains the actual scramble, since successful prefix rerouting
depends on its order as well as its length. -/
namespace Fto.Lower.PooledTrace
open Fto

inductive Trace (seed : State → List Move → Prop) : State → List Move → Prop
  | base {s w} : seed s w → Trace seed s w
  | transfer {s w v} (m : Move) : Trace seed s w →
      NeighborPrefix.transfer m w = some v → Trace seed (step s m) v
  | symmetry {s w} (k : Orbit.Generator) : Trace seed s w →
      Trace seed (Orbit.act k s) (w.map (Orbit.mv k))

theorem symmetryGoal {s : State} (w : List Move) (k : Orbit.Generator)
    (h : goal (run s w)) : goal (run (Orbit.act k s) (w.map (Orbit.mv k))) := by
  obtain ⟨r, hr⟩ := h
  refine ⟨Orbit.rot k r, ?_⟩
  change run (Orbit.act k s) (w.map (Orbit.mv k)) = Orbit.frame (Orbit.rot k r)
  rw [← Orbit.equiv, hr]
  exact funext (Orbit.correct k r)

theorem valid {seed : State → List Move → Prop}
    (sound : ∀ s w, seed s w → w.length ≤ 23 ∧ goal (run s w))
    {s : State} {w : List Move} (h : Trace seed s w) :
    w.length ≤ 23 ∧ goal (run s w) := by
  induction h with
  | base hs => exact sound _ _ hs
  | @transfer s w v m _ ht ih =>
    constructor
    · by_cases hl : w.length ≤ 22
      · simp [NeighborPrefix.transfer, hl] at ht
        subst v
        simp only [List.length_cons]
        omega
      · exact Nat.le_trans
          (NeighborPrefix.reroute_length m w
            (by simpa [NeighborPrefix.transfer, hl] using ht)) ih.1
    · rw [NeighborPrefix.transfer_run m w ht]
      exact ih.2
  | symmetry k _ ih =>
    exact ⟨by simpa using ih.1, symmetryGoal _ k ih.2⟩

theorem within23 {seed : State → List Move → Prop}
    (sound : ∀ s w, seed s w → w.length ≤ 23 ∧ goal (run s w))
    {s : State} {w : List Move} (h : Trace seed s w) : within s 23 :=
  ⟨w, (valid sound h).1, (valid sound h).2⟩

#print axioms symmetryGoal
#print axioms valid
#print axioms within23
end Fto.Lower.PooledTrace
