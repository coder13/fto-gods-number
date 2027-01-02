import Deep4Panel
import ChargedResidual

/-! Physical union with the twelve checked depth-four destinations. -/
namespace Fto.Construct23.Deep4Union
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion

def hit (s : State) : Prop :=
  ∃ i : Fin 12, Sliced.lane Deep4Panel.cells i.val = s

theorem covered {s : State} (h : hit s) : within s 23 := by
  obtain ⟨i,hi⟩ := h
  rw [← hi]
  exact Deep4Panel.covered i

def missing (body : State) (prior : Nat) (bs : List (RankBatch body 23))
    (i : Fin 11520) : Prop :=
  prior.testBit i.val = false ∧ ¬ rankHit bs i ∧
    ¬ hit (join body (corner i))

/-- A packed or prior receipt may overlap the depth-four panel. Exact
    physical equality prevents an unrelated normalized key receiving credit. -/
theorem criterion (body : State) (prior : Nat) (bs : List (RankBatch body 23))
    (old : ∀ i, prior.testBit i.val = true →
      legal (join body (corner i)) → within (join body (corner i)) 23) :
    (∀ i, missing body prior bs i → legal (join body (corner i)) →
      within (join body (corner i)) 23) ↔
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
      · by_cases hd : hit (join body (corner i))
        · exact covered hd
        · exact rest i ⟨h,hb,hd⟩ hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold join
    have hn : ¬p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

#print axioms covered
#print axioms criterion
end Fto.Construct23.Deep4Union
