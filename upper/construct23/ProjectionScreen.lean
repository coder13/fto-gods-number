import EntranceObstruction

/-! Finite, auditable projection screens for a specified entrance architecture.
    The caller supplies completeness of the candidate projection bank. A miss
    excludes only that architecture. -/
namespace Fto.Construct23.ProjectionScreen
open Fto Fto.Construct23.EntranceObstruction

instance edgeDec (s t : State) : Decidable (EdgeEq s t) := by
  unfold EdgeEq
  infer_instance

def misses (s : State) (bank : List (List Move)) : Bool :=
  bank.all fun w => decide (¬ EdgeEq s (run solved w))

theorem misses_sound {s : State} {bank : List (List Move)}
    (h : misses s bank = true) (w : List Move) (hw : w ∈ bank) :
    ¬ EdgeEq s (run solved w) := by
  have hh := (List.all_eq_true.mp h) w hw
  exact of_decide_eq_true hh

/-- The bank may consist of representative words, including longer ones.
    Completeness is required only after projection to the fixed edge. -/
theorem screen_excludes {s : State} {d : Nat} {bank : List (List Move)}
    (complete : ∀ w : List Move, w.length ≤ d →
      ∃ v ∈ bank, EdgeEq (run solved w) (run solved v))
    (miss : misses s bank = true) :
    ¬ ∃ k v u : List Move, u.length ≤ d ∧
      EdgeEq (run solved k) solved ∧ EdgeEq (run solved v) solved ∧
      s = run (run (run solved k) v) u := by
  apply excludes_product
  intro u hu he
  obtain ⟨v,hv,hq⟩ := complete u hu
  apply misses_sound miss v hv
  intro i lo hi
  exact (he i lo hi).trans (hq i lo hi)

/-- Exact labelled edge coordinates, in the physical site order. -/
def edgeKey (s : State) (i : Fin 12) : Nat :=
  s ⟨24 + i.val, by have := i.isLt; omega⟩

theorem edgeKey_iff (s t : State) : edgeKey s = edgeKey t ↔ EdgeEq s t := by
  constructor
  · intro h i lo hi
    let j : Fin 12 := ⟨i.val - 24, by omega⟩
    have e : (⟨24 + j.val, by have := j.isLt; omega⟩ : Site) = i := by
      apply Fin.ext
      change 24 + (i.val - 24) = i.val
      omega
    have hj := congrArg (fun k : Fin 12 → Nat => k j) h
    change s _ = t _ at hj
    rwa [e] at hj
  · intro h
    funext i
    exact h _ (by change 24 ≤ 24 + i.val; omega)
      (by change 24 + i.val < 36; have := i.isLt; omega)

/-- Native projected output is useful once its *completeness* is linked
    to the physical model. An absent key then excludes the specified product.
    Extra keys in the supplied list only weaken the screen. -/
theorem key_screen_excludes {s : State} {d : Nat} (keys : List (Fin 12 → Nat))
    (complete : ∀ w : List Move, w.length ≤ d → edgeKey (run solved w) ∈ keys)
    (miss : edgeKey s ∉ keys) :
    ¬ ∃ k v u : List Move, u.length ≤ d ∧
      EdgeEq (run solved k) solved ∧ EdgeEq (run solved v) solved ∧
      s = run (run (run solved k) v) u := by
  apply excludes_product
  intro u hu he
  apply miss
  rw [(edgeKey_iff _ _).2 he]
  exact complete u hu

/-- A sufficient link for a native key dump generated from a physical bank.
    Checking only the dump's size or digest cannot establish this equality. -/
theorem linked_keys_complete {d : Nat} (bank : List (List Move))
    (keys : List (Fin 12 → Nat))
    (link : keys = bank.map (fun w => edgeKey (run solved w)))
    (bankComplete : ∀ w : List Move, w.length ≤ d →
      ∃ v ∈ bank, EdgeEq (run solved w) (run solved v)) :
    ∀ w : List Move, w.length ≤ d → edgeKey (run solved w) ∈ keys := by
  intro w hw
  obtain ⟨v,hv,he⟩ := bankComplete w hw
  rw [link]
  exact List.mem_map.mpr ⟨v,hv,((edgeKey_iff _ _).2 he).symm⟩

def oneBank : List (List Move) := [] :: (List.finRange 16).map (fun m => [m])

theorem one_complete (w : List Move) (hw : w.length ≤ 1) : w ∈ oneBank := by
  cases w with
  | nil => simp [oneBank]
  | cons m w =>
    cases w with
    | nil =>
      simp only [oneBank, List.mem_cons, List.mem_map]
      exact Or.inr ⟨m, List.mem_finRange m, rfl⟩
    | cons n w => simp at hw

theorem one_projection (w : List Move) (hw : w.length ≤ 1) :
    ∃ v ∈ oneBank, EdgeEq (run solved w) (run solved v) :=
  ⟨w, one_complete w hw, fun _ _ _ => rfl⟩

/-- A small physical control for the finite-bank bridge. -/
theorem control : ¬ ∃ k v u : List Move, u.length ≤ 1 ∧
      EdgeEq (run solved k) solved ∧ EdgeEq (run solved v) solved ∧
      run solved [0,3] = run (run (run solved k) v) u := by
  apply screen_excludes one_projection
  decide +kernel

#print axioms key_screen_excludes
#print axioms linked_keys_complete
#print axioms screen_excludes
#print axioms control
end Fto.Construct23.ProjectionScreen
