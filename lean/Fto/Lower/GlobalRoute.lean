import Fto.Model

/-! A one-turn projection can reduce the initial search. The complement
has a smaller search space only if the selected searches were exhaustive. -/
namespace Fto.Lower.GlobalRoute

def nearby (s : State) (t : State) : Prop := t = s ∨ ∃ m : Move, t = step s m

def reaches (bank : State → Prop) (s : State) : Prop :=
  ∃ t, nearby s t ∧ bank t

theorem exact (s : State) (n : Nat) :
    within s (n+1) ↔ reaches (fun t => within t n) s := by
  constructor
  · rintro ⟨w,hw,h⟩
    cases w with
    | nil => exact ⟨s, .inl rfl, [], Nat.zero_le n, h⟩
    | cons m w =>
      simp only [List.length_cons] at hw
      exact ⟨step s m, .inr ⟨m,rfl⟩, w, Nat.le_of_succ_le_succ hw, h⟩
  · rintro ⟨t,rfl|⟨m,rfl⟩,h⟩
    · exact weaken h (Nat.le_succ _)
    · exact prepend (u := [m]) h (by simp; omega)

theorem legal_near {s t : State} (hs : legal s) (h : nearby s t) : legal t := by
  rcases h with rfl|⟨m,rfl⟩
  · exact hs
  · exact legal_run hs [m]

theorem reuse {bank : State → Prop} (checked : ∀ t, bank t → within t 22)
    {s : State} (h : reaches bank s) : within s 23 := by
  obtain ⟨t,e,p⟩ := h
  exact (exact s 22).mpr ⟨t,e,checked t p⟩

theorem cascade {bank : State → Prop} (checked : ∀ t, bank t → within t 22) :
    (∀ s, legal s → within s 23) ↔
    (∀ s, legal s → ¬ reaches bank s → within s 23) := by
  constructor
  · exact fun all s hs _ => all s hs
  intro rest s hs
  by_cases h : reaches bank s
  · exact reuse checked h
  · exact rest s hs h

-- An exact negative result for a selected edge class can remove
-- corresponding first turns. A timed-out positive search cannot.
theorem residual {bank chosen : State → Prop}
    (complete : ∀ t, legal t → chosen t → within t 22 → bank t)
    {s : State} (hs : legal s) (miss : ¬ reaches bank s) :
    within s 23 ↔ reaches (fun t => ¬ chosen t ∧ within t 22) s := by
  constructor
  · intro h
    obtain ⟨t,e,p⟩ := (exact s 22).mp h
    exact ⟨t,e,fun q => miss ⟨t,e,complete t (legal_near hs e) q p⟩,p⟩
  · rintro ⟨t,e,_,p⟩
    exact (exact s 22).mpr ⟨t,e,p⟩

theorem sufficient {chosen : State → Prop}
    (dom : ∀ s, legal s → reaches chosen s)
    (finish : ∀ t, legal t → chosen t → within t 22) :
    ∀ s, legal s → within s 23 := by
  intro s hs
  obtain ⟨t,e,p⟩ := dom s hs
  exact (exact s 22).mpr ⟨t,e,finish t (legal_near hs e) p⟩

#print axioms cascade
#print axioms residual
#print axioms sufficient
end Fto.Lower.GlobalRoute
