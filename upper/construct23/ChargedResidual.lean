import FixedBodyCriterion
import MixedRoute

/-! Exact residual obligations after combining an earlier mask with
    independently charged mixed routes. -/
namespace Fto.Construct23.ChargedResidual
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion

structure Route where
  start : State
  head : List Move
  tail : List Move

def Route.dest (r : Route) : State := run (run r.start r.head) r.tail
def Route.valid (r : Route) : Prop :=
  goal r.start ∧ r.head.length + r.tail.length ≤ 23

theorem Route.covered (r : Route) (h : r.valid) : within r.dest 23 :=
  MixedRoute.covered r.start r.dest r.head r.tail h.1 rfl h.2

def hit (routes : List Route) (s : State) : Prop :=
  ∃ r ∈ routes, r.dest = s

theorem hitCovered {routes : List Route} (valid : ∀ r ∈ routes, r.valid)
    {s : State} (h : hit routes s) : within s 23 := by
  obtain ⟨r,hr,he⟩ := h
  rw [← he]
  exact r.covered (valid r hr)

/-- The exact complement of the union in the physical corner catalogue.
    Multiple routes may reach the same state. -/
def missing (body : State) (prior : Nat) (routes : List Route)
    (i : Fin 11520) : Prop :=
  prior.testBit i.val = false ∧ ¬ hit routes (join body (corner i))

/-- Prior bits have first ownership. A new route earns credit only outside
    those bits. The remaining obligations are exactly the intersection of
    the two complements. -/
theorem criterion (body : State) (prior : Nat) (routes : List Route)
    (old : ∀ i, prior.testBit i.val = true →
      legal (join body (corner i)) → within (join body (corner i)) 23)
    (valid : ∀ r ∈ routes, r.valid) :
    (∀ i, missing body prior routes i →
      legal (join body (corner i)) → within (join body (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body → within s 23 := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body 23).1
    intro i hi
    cases h : prior.testBit i.val with
    | true => exact old i h hi
    | false =>
      by_cases hh : hit routes (join body (corner i))
      · exact hitCovered valid hh
      · exact rest i ⟨h,hh⟩ hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold join
    have hn : ¬ p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- Explicit owner tags partition indexed obligations even if many routes
    overlap. This is bookkeeping for a fixed physical frame. -/
noncomputable def owner (body : State) (prior : Nat) (routes : List Route)
    (i : Fin 11520) : Nat := by
  classical
  exact if prior.testBit i.val then 0
    else if hit routes (join body (corner i)) then 1 else 2

theorem owner_missing (body : State) (prior : Nat) (routes : List Route)
    (i : Fin 11520) : owner body prior routes i = 2 ↔ missing body prior routes i := by
  classical
  unfold owner missing
  cases h : prior.testBit i.val <;>
    by_cases hr : hit routes (join body (corner i)) <;> simp [hr]

theorem newCovered {body : State} {prior : Nat} {routes : List Route}
    (valid : ∀ r ∈ routes, r.valid) (i : Fin 11520)
    (h : owner body prior routes i = 1) : within (join body (corner i)) 23 := by
  classical
  unfold owner at h
  split at h
  · contradiction
  · split at h
    · rename_i _ hh
      exact hitCovered valid hh
    · contradiction

/-- Combine a prior mask, aligned packed batches and charged alternatives.
    This is the exact remaining indexed complement of all three. -/
def rankMissing (body : State) (prior : Nat) (bs : List (RankBatch body 23))
    (routes : List Route) (i : Fin 11520) : Prop :=
  prior.testBit i.val = false ∧ ¬ rankHit bs i ∧
    ¬ hit routes (join body (corner i))

theorem rankCriterion (body : State) (prior : Nat)
    (bs : List (RankBatch body 23)) (routes : List Route)
    (old : ∀ i, prior.testBit i.val = true →
      legal (join body (corner i)) → within (join body (corner i)) 23)
    (valid : ∀ r ∈ routes, r.valid) :
    (∀ i, rankMissing body prior bs routes i →
      legal (join body (corner i)) → within (join body (corner i)) 23) ↔
    ∀ s, legal s → sameBase s body → within s 23 := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body 23).1
    intro i hi
    cases h : prior.testBit i.val with
    | true => exact old i h hi
    | false =>
      by_cases hb : rankHit bs i
      · exact rankCovered hb
      · by_cases hr : hit routes (join body (corner i))
        · exact hitCovered valid hr
        · exact rest i ⟨h,hb,hr⟩ hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

#print axioms Route.covered
#print axioms criterion
#print axioms owner_missing
#print axioms newCovered
#print axioms rankCriterion
end Fto.Construct23.ChargedResidual
