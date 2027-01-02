import Fto.Lower.PooledTrace

/-! A small ordered verifier for pooled certificates. Parent indices refer
only to previously accepted rows, stored newest first. -/
namespace Fto.Lower.PooledCertificate
open Fto

abbrev Row := State × List Move

inductive Entry where
  | seed (s : State) (w : List Move)
  | transfer (parent : Nat) (move : Move)
  | symmetry (parent : Nat) (generator : Orbit.Generator)

def eval (check : State → List Move → Bool) (known : List Row) : Entry → Option Row
  | .seed s w => if check s w then some (s,w) else none
  | .transfer i m => do
    let (s,w) ← known[i]?
    let v ← NeighborPrefix.transfer m w
    pure (step s m,v)
  | .symmetry i k => do
    let (s,w) ← known[i]?
    pure (Orbit.act k s,w.map (Orbit.mv k))

def Good (r : Row) : Prop := r.2.length ≤ 23 ∧ goal (run r.1 r.2)

/-- Concrete kernel-checkable seed verifier using all twelve goal frames. -/
def seedCheck (s : State) (w : List Move) : Bool :=
  decide (w.length ≤ 23 ∧ ∃ r : Fin 12, ∀ i : Site, run s w i = Orbit.frame r i)

theorem seedCheck_sound (s : State) (w : List Move)
    (h : seedCheck s w = true) : Good (s,w) := by
  have hh := of_decide_eq_true (show decide (w.length ≤ 23 ∧ ∃ r : Fin 12,
    ∀ i : Site, run s w i = Orbit.frame r i) = true from h)
  obtain ⟨hl,r,hr⟩ := hh
  exact ⟨hl,r,funext hr⟩

theorem eval_sound (check : State → List Move → Bool)
    (sound : ∀ s w, check s w = true → Good (s,w))
    (known : List Row) (hk : ∀ r ∈ known, Good r)
    (e : Entry) {r : Row} (h : eval check known e = some r) : Good r := by
  cases e with
  | seed s w =>
    by_cases hc : check s w = true
    · simp [eval, hc] at h
      subst r
      exact sound s w hc
    · simp [eval, hc] at h
  | transfer i m =>
    cases hi : known[i]? with
    | none => simp [eval, hi] at h
    | some row =>
      obtain ⟨s,w⟩ := row
      cases ht : NeighborPrefix.transfer m w with
      | none => simp [eval, hi, ht] at h
      | some v =>
        simp [eval, hi, ht] at h
        subst r
        have hw : Good (s,w) := hk _ (List.mem_of_getElem? hi)
        refine ⟨?_, ?_⟩
        · by_cases hl : w.length ≤ 22
          · simp [NeighborPrefix.transfer, hl] at ht
            subst v
            simp only [List.length_cons]
            omega
          · exact Nat.le_trans (NeighborPrefix.reroute_length m w
              (by simpa [NeighborPrefix.transfer, hl] using ht)) hw.1
        · rw [NeighborPrefix.transfer_run m w ht]
          exact hw.2
  | symmetry i k =>
    cases hi : known[i]? with
    | none => simp [eval, hi] at h
    | some row =>
      obtain ⟨s,w⟩ := row
      simp [eval, hi] at h
      subst r
      have hw : Good (s,w) := hk _ (List.mem_of_getElem? hi)
      exact ⟨by simpa using hw.1, PooledTrace.symmetryGoal w k hw.2⟩

def runEntries (check : State → List Move → Bool) : List Entry → List Row → Option (List Row)
  | [], known => some known
  | e :: es, known => do
    let r ← eval check known e
    runEntries check es (r :: known)

theorem runEntries_sound (check : State → List Move → Bool)
    (sound : ∀ s w, check s w = true → Good (s,w))
    (es : List Entry) (known out : List Row)
    (hk : ∀ r ∈ known, Good r) (h : runEntries check es known = some out) :
    ∀ r ∈ out, Good r := by
  induction es generalizing known with
  | nil =>
    simp [runEntries] at h
    subst out
    exact hk
  | cons e es ih =>
    cases he : eval check known e with
    | none => simp [runEntries, he] at h
    | some v =>
      have hv := eval_sound check sound known hk e he
      have hk' : ∀ r ∈ v :: known, Good r := by
        intro r hr
        rcases List.mem_cons.mp hr with hr | hr
        · simpa [hr] using hv
        · exact hk _ hr
      apply ih _ hk'
      simpa [runEntries, he] using h

theorem accepted_within (check : State → List Move → Bool)
    (sound : ∀ s w, check s w = true → Good (s,w))
    (es : List Entry) (out : List Row) (h : runEntries check es [] = some out)
    (r : Row) (hr : r ∈ out) : within r.1 23 := by
  have hg := runEntries_sound check sound es [] out (by simp) h r hr
  exact ⟨r.2,hg.1,hg.2⟩

/-- Instantiate the interpreter with the concrete twelve-frame seed check. -/
theorem checked_within (es : List Entry) (out : List Row)
    (h : runEntries seedCheck es [] = some out) (r : Row) (hr : r ∈ out) :
    within r.1 23 :=
  accepted_within seedCheck seedCheck_sound es out h r hr

example (m : Move) : within (step solved m) 23 := by
  have hs : seedCheck solved [] = true := by decide +kernel
  have he : runEntries seedCheck [.seed solved [], .transfer 0 m] [] =
      some [(step solved m, [inverse m]), (solved, [])] := by
    simp [runEntries, eval, hs, NeighborPrefix.transfer]
  exact checked_within _ _ he (step solved m, [inverse m]) (by simp)

#print axioms seedCheck_sound
#print axioms eval_sound
#print axioms runEntries_sound
#print axioms accepted_within
#print axioms checked_within
end Fto.Lower.PooledCertificate
