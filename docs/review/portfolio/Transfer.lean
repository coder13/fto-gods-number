import Fto.Model

namespace Fto.Review
abbrev Region := State → Prop
abbrev Path := List Move

def entrance (K : Region) (s : State) (p : Path) : Prop :=
  p.length ≤ 2 ∧ K (run s p)

/-- Exact residual of a particular catalogue of witnesses with budget 21. -/
def stalled (K H : Region) (s : State) : Prop :=
  ∀ p, entrance K s p → H (run s p)

/-- H may be any overestimate of the gaps in the short catalogue. -/
theorem exactResidual (K H : Region)
    (short : ∀ s, legal s → K s → ¬ H s → within s 21)
    (direct : ∀ s, legal s → stalled K H s → within s 23) : upper 23 := by
  intro s hs
  by_cases h : stalled K H s
  · exact direct s hs h
  · unfold stalled at h
    simp only [Classical.not_forall] at h
    obtain ⟨p, ⟨hp,ht⟩, hmiss⟩ := h
    exact prepend (short _ (legal_run hs p) ht hmiss) (by omega)

/-- Every legal state has a short transfer to K or is in the direct remainder. -/
theorem mixed (K R : Region)
    (routes : ∀ s, legal s → R s ∨ ∃ p, entrance K s p)
    (short : ∀ s, legal s → K s → within s 21)
    (direct : ∀ s, legal s → R s → within s 23) : upper 23 := by
  intro s hs
  rcases routes s hs with hr | ⟨p,hp,ht⟩
  · exact direct s hs hr
  · exact prepend (short _ (legal_run hs p) ht) (by omega)

/-- Proof obligation for selected pairs of entrances. A simultaneous miss is
    allowed if it has an independent direct solution. -/
theorem twoChoices (K H R : Region) (pair : State → Path → Path → Prop)
    (routes : ∀ s, legal s → R s ∨ ∃ p q, entrance K s p ∧ entrance K s q ∧ pair s p q)
    (short : ∀ s, legal s → K s → ¬ H s → within s 21)
    (direct : ∀ s, legal s → R s → within s 23)
    (repair : ∀ s p q, legal s → pair s p q → H (run s p) → H (run s q) → within s 23) :
    upper 23 := by
  apply exactResidual K H short
  intro s hs h
  rcases routes s hs with hr | ⟨p,q,hp,hq,hpair⟩
  · exact direct s hs hr
  · exact repair s p q hs hpair (h p hp) (h q hq)

/-- With a forced predecessor for every target, picking entrances using all
    coordinates cannot waive the 21-turn requirement. -/
theorem forced (K : Region)
    (source : ∀ t, legal t → K t → ∃ s, legal s ∧
      ∀ p, entrance K s p → p.length = 2 ∧ run s p = t)
    (route : ∀ s, legal s → ∃ p, entrance K s p ∧ within (run s p) (23 - p.length)) :
    ∀ t, legal t → K t → within t 21 := by
  intro t ht hK
  obtain ⟨s,hs,h⟩ := source t ht hK
  obtain ⟨p,hp,hsol⟩ := route s hs
  obtain ⟨e,r⟩ := h p hp
  rw [e,r] at hsol
  exact hsol

#print axioms mixed
#print axioms twoChoices
#print axioms forced
end Fto.Review
