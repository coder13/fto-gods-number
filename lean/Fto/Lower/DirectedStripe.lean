import Fto.Lower.BlockFingerprint
namespace Fto.Lower.DirectedStripe
open GlobalCheckerOrbit GlobalCheckerBBridge LegalEdges
set_option maxHeartbeats 2000000

-- Simultaneously turn each B face once, read only on edges.
def cycle (i : Site) := src 3 (src 4 (src 7 (src 6 i)))
def arc (s : State) (a b : Nat) :=
  ∃ i : Fin 12, s (site i) = a ∧ s (cycle (site i)) = b

def action (m : Fin 20) : Site → Site :=
  if h : m.val < 8 then src (bMove ⟨m.val,h⟩) else rot (Fin.ofNat 12 (m.val-8))

theorem commute : ∀ m i, action m (cycle (site i)) = cycle (action m (site i)) :=
  by decide +kernel

theorem bij : ∀ m, (∀ i, ∃ j, action m (site i) = site j) ∧
    (∀ j, ∃ i, action m (site i) = site j) := by decide +kernel

theorem stable (s : State) (m : Fin 20) : arc (s ∘ action m) = arc s := by
  funext a b
  apply propext
  simp only [arc,Function.comp_apply,commute]
  constructor
  · rintro ⟨i,h⟩
    obtain ⟨j,e⟩ := (bij m).1 i
    exact ⟨j,by rwa [e] at h⟩
  · rintro ⟨j,h⟩
    obtain ⟨i,e⟩ := (bij m).2 j
    exact ⟨i,by rwa [e]⟩

theorem preserved {s t : State} (h : block s t) : arc t = arc s := by
  obtain ⟨w,r,rfl⟩ := h
  have frame (u : State) : arc (rotate r u) = arc u := by
    have a := stable u ⟨r.val+8,by omega⟩
    have e : Fin.ofNat 12 (r.val+8-8) = r := by
      apply Fin.ext
      simp [Fin.ofNat,Nat.mod_eq_of_lt r.isLt]
    simp [action,show ¬r.val+8 < 8 by omega,e] at a
    exact a
  rw [frame]
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change arc (run (step s (bMove m)) (w.map bMove)) = _
    rw [ih]
    have a := stable s ⟨m.val,by omega⟩
    simp [action,m.isLt] at a
    exact a

theorem sameRow {s t : State} (h : row s = row t) : arc s = arc t := by
  have e : ∀ i, s (site i) = t (site i) := fun i => congrFun h i
  have cov : ∀ i, ∃ j, cycle (site i) = site j := by decide +kernel
  have f : ∀ i, s (cycle (site i)) = t (cycle (site i)) := by
    intro i
    obtain ⟨j,hj⟩ := cov i
    rw [hj,e]
  funext a b
  simp only [arc,e,f]
#print axioms preserved
#print axioms sameRow
end Fto.Lower.DirectedStripe
