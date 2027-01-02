import Fto.Examples.SolvedRows
import Fto.Lower.Twist
import Fto.DiameterCertificate

namespace Fto.Examples.TwistCase
open Lower.Twist DiameterCertificate
set_option maxHeartbeats 50000000
set_option maxRecDepth 30000

/-- A symmetric midpoint search supplied this word. Only its replay matters. -/
theorem incumbent : within target 24 :=
  within_by_word target [0,5,7,9,14,3,8,13,9,12,15,9,4,2,1,4,6,3,8,5,4,10,14,11]
    0 24 (by decide +kernel) (by decide +kernel)

/-- Recovered from a ten-turn crossing. No trust in the search is needed. -/
theorem twenty : within target 20 :=
  within_by_word target [2,9,5,14,15,4,13,1,10,13,1,2,13,1,12,7,1,6,10,13]
    0 20 (by decide +kernel) (by decide +kernel)

theorem solved_body_23 (s : State) (hs : legal s) (hb : Fibre.sameBase s solved) :
    within s 23 := SolvedRows.complete_if (weaken twenty (by decide)) hs hb

def shortBranch : Prop :=
  ∃ n ∈ ([1,3,7,9,11,15] : List Move), within (step (step target 0) n) 21

theorem solved_body_iff :
    (∀ s, legal s → Fibre.sameBase s solved → within s 23) ↔ shortBranch := by
  unfold shortBranch
  rw [← six 21]
  constructor
  · intro h
    exact h target reachable (by unfold Fibre.sameBase; decide +kernel)
  · intro h s hs hb
    exact SolvedRows.complete_if h hs hb

private theorem corner_index {s : State} (hs : legal s) :
    ∃ i, Fibre.sameCorners s (Fibre.corner i) := by
  obtain ⟨w,rfl⟩ := hs
  suffices ∀ v : List Move, ∀ t : State, (∃ i, Fibre.sameCorners t (Fibre.corner i)) →
      ∃ j, Fibre.sameCorners (run t v) (Fibre.corner j) by
    obtain ⟨_,⟨i,rfl⟩,e⟩ := Fibre.table.frame 0
    rw [show Orbit.frame 0 = solved from funext
        (by decide +kernel : ∀ i, Orbit.frame 0 i = solved i)] at e
    exact this w solved ⟨i,e⟩
  intro v
  induction v with
  | nil => exact fun _ h => h
  | cons m v ih =>
    rintro t ⟨i,h⟩
    obtain ⟨_,⟨j,rfl⟩,e⟩ := Fibre.table.closed _ ⟨i,rfl⟩ m
    apply ih (step t m)
    refine ⟨j,fun p hp => ?_⟩
    have block : ∀ m : Move, ∀ p : Site, p.val < 24 → (src m p).val < 24 := by decide +kernel
    exact (h _ (block m p hp)).trans (e p hp)

/-- Identify the unique possible exception as a state, without assuming
a particular row numbering on caller inputs. -/
theorem solved_body_except (s : State) (hs : legal s) (hb : Fibre.sameBase s solved)
    (hne : s ≠ target) : within s 23 := by
  obtain ⟨i,h⟩ := corner_index hs
  have eq : s = Fibre.join solved (Fibre.corner i) := by
    funext p
    unfold Fibre.join
    split
    · exact h p (by assumption)
    · exact hb p (by omega)
  rw [eq]
  apply SolvedRows.checked
  intro hi
  rw [show i = 7664 from Fin.ext hi,SolvedRows.remaining] at eq
  exact hne eq

theorem solved_body_24 (s : State) (hs : legal s) (hb : Fibre.sameBase s solved) :
    within s 24 := by
  by_cases e : s = target
  · exact e.symm ▸ incumbent
  exact weaken (solved_body_except s hs hb e) (by decide)

theorem branch_found : shortBranch :=
  solved_body_iff.mp solved_body_23

#print axioms twenty
#print axioms solved_body_23
#print axioms branch_found
#print axioms incumbent
#print axioms solved_body_iff
#print axioms solved_body_except
#print axioms solved_body_24
end Fto.Examples.TwistCase
