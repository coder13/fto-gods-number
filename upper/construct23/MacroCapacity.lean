import Fto.Model

/-! Capacity of the charged corner repertoire after a body-only entrance.
The result allows a different entrance state for each of the twelve frames.
It does not rule out interleaving or cancellation across macro boundaries. -/
namespace Fto.Construct23.MacroCapacity

def repertoire (loops bank : List (List Move)) : List (List Move) :=
  [[]] ++ loops ++ (loops.flatMap fun a => loops.map fun b => a ++ b) ++ bank

theorem flat_length_const {α β : Type} (xs : List α) (f : α → List β) (n : Nat)
    (h : ∀ x ∈ xs, (f x).length = n) :
    (xs.flatMap f).length = xs.length * n := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have hx := h x (by simp)
    have ht := ih (fun y hy => h y (by simp [hy]))
    simp only [List.flatMap_cons, List.length_append, hx, ht, List.length_cons,
      Nat.succ_mul]
    omega

theorem repertoire_length (loops bank : List (List Move))
    (hl : loops.length = 16) (hb : bank.length = 448) :
    (repertoire loops bank).length = 721 := by
  have hp : (loops.flatMap fun a => loops.map fun b => a ++ b).length =
      loops.length * loops.length := by
    apply flat_length_const
    intro a ha
    exact List.length_map ..
  simp only [repertoire, List.length_append, List.length_cons, List.length_nil, hp, hl, hb]

def outputs (start : Fin 12 → State) (macros : List (List Move)) : List State :=
  (List.finRange 12).flatMap fun r => macros.map (run (start r))

theorem outputs_length (start : Fin 12 → State) (macros : List (List Move)) :
    (outputs start macros).length = 12 * macros.length := by
  unfold outputs
  have h := flat_length_const (List.finRange 12)
    (fun r => macros.map (run (start r))) macros.length
    (fun r _ => List.length_map ..)
  simpa using h

/-- Conditional on 11,520 distinct legal corner outcomes in the fixed-body
fiber, one entrance per frame followed by this repertoire cannot cover it.
The entrance may depend on the body and frame, but not on the corners. -/
theorem no_repertoire_cover (start : Fin 12 → State) (loops bank : List (List Move))
    (hl : loops.length = 16) (hb : bank.length = 448)
    (states : List State) (unique : states.Nodup) (size : states.length = 11520) :
    ¬ (∀ s ∈ states, ∃ r w, w ∈ repertoire loops bank ∧ run (start r) w = s) := by
  intro covered
  have sub : states ⊆ outputs start (repertoire loops bank) := by
    intro s hs
    obtain ⟨r,w,hw,he⟩ := covered s hs
    exact List.mem_flatMap.mpr ⟨r, List.mem_finRange r, List.mem_map.mpr ⟨w, hw, he⟩⟩
  have h := unique.length_le_of_subset sub
  rw [size, outputs_length, repertoire_length loops bank hl hb] at h
  omega

/-- The expanded fixed-body bank alone still has insufficient capacity.
The bank may use arbitrary words and each frame may choose its own start. -/
theorem no_bank_cover (start : Fin 12 → State) (bank : List (List Move))
    (hb : bank.length = 725) (states : List State)
    (unique : states.Nodup) (size : states.length = 11520) :
    ¬ (∀ s ∈ states, ∃ r w, w ∈ bank ∧ run (start r) w = s) := by
  intro covered
  have sub : states ⊆ outputs start bank := by
    intro s hs
    obtain ⟨r,w,hw,he⟩ := covered s hs
    exact List.mem_flatMap.mpr ⟨r, List.mem_finRange r, List.mem_map.mpr ⟨w, hw, he⟩⟩
  have h := unique.length_le_of_subset sub
  rw [size, outputs_length, hb] at h
  omega

#print axioms no_repertoire_cover
#print axioms no_bank_cover
end Fto.Construct23.MacroCapacity
