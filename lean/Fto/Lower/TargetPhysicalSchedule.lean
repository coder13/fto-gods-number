import Fto.Lower.TargetSchedule
import Fto.Lower.TargetSlackSym

/-! Conditional bridge from the finite schedule to the physical FTO diameter.
The normalizer and all scheduled certificates are explicit inputs. -/
namespace Fto.Lower.TargetPhysicalSchedule
open Fto
open Fto.Lower.TargetSchedule

/-- Once every canonical scheduled state has a 23-turn certificate and
every legal state is an image of its representative under a proved
move-preserving symmetry, the physical upper bound follows. -/
theorem upper23
    (normal : State → Nat) (rep : Nat → State) (canonical : Nat → Bool)
    (bound : ∀ s, legal s → normal s < rawCount)
    (canon : ∀ s, legal s → canonical (normal s) = true)
    (transport : ∀ s, legal s → ∃ a : Symmetry.Index, s = Symmetry.act a (rep (normal s)))
    {count : Nat} (owner : Nat → Fin count)
    (checked : ∀ j i, i ∈ (owned rawCount count owner j).filter canonical →
      within (rep i) 23) : upper 23 := by
  intro s hs
  have h : within (rep (normal s)) 23 :=
    scheduled_coverage owner canonical (fun i => within (rep i) 23)
      checked (bound s hs) (canon s hs)
  obtain ⟨a, ha⟩ := transport s hs
  rw [ha]
  exact Symmetry.expand (TargetSlack.withinBounded h) h a

end Fto.Lower.TargetPhysicalSchedule
#print axioms Fto.Lower.TargetPhysicalSchedule.upper23
