import Fto.Lower.Search

/-! A constructive source of legal candidates sharing a common body.
The seed and conjugates are the ones used by lower/h200/model.py. -/
namespace Fto.Lower

/-- The first edge chooses at most one matching frame. The rest of the
projected row must still be compared. -/
theorem first_edge : ∀ r t, Orbit.frame r 24 = Orbit.frame t 24 → r = t := by
  decide +kernel

theorem unique_frame {b : State} {r t : Fin 12}
    (hr : b = body (Orbit.frame r)) (ht : b = body (Orbit.frame t)) : r = t :=
  first_edge r t (congrFun (hr.symm.trans ht) 24)

/-- A native move word has this effect by pulling back its sites. -/
def pull : List Move → Site → Site
  | [] => id
  | m :: w => src m ∘ pull w

theorem pull_run (s : State) (w : List Move) (i : Site) :
    run s w i = s (pull w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

def seed : List Move := (List.replicate 9 ([0,1,2,12] : List Move)).flatten

set_option maxHeartbeats 6000000 in
theorem seed_sites : ∀ i : Site, 24 ≤ i.val → pull seed i = i := by decide +kernel

def Returns (w : List Move) := ∀ s : State, body (run s w) = body s

theorem seed_returns : Returns seed := by
  intro s
  funext i
  by_cases h : i.val < 24
  · simp [body,h]
  · simp [body,h,pull_run,seed_sites i (Nat.le_of_not_lt h)]

theorem append_returns {u v : List Move} (hu : Returns u) (hv : Returns v) :
    Returns (u ++ v) := by
  intro s
  rw [run_append,hv,hu]

theorem conjugate_returns {w : List Move} (h : Returns w) (v : List Move) :
    Returns (v ++ w ++ undo v) := by
  intro s
  rw [run_append,body_run,run_append,h,body_run,run_undo]

/-- Empty conjugator for the seed itself. A singleton produces the other
sixteen actions, and longer conjugators are also sound. -/
def recipe (paths : List (List Move)) :=
  (paths.map (fun v => v ++ seed ++ undo v)).flatten

theorem recipe_returns (paths : List (List Move)) : Returns (recipe paths) := by
  induction paths with
  | nil => exact fun _ => rfl
  | cons v vs ih => exact append_returns (conjugate_returns seed_returns v) ih

/-- Build a legal witness by replay. No exhaustiveness or orbit-size
claim about the corner generator set is required. -/
theorem legal_witness (base : List Move) (paths : List (List Move)) {s : State}
    (hb : body (run solved base) = body s)
    (hc : corners (run solved (recipe paths)) = run (corners s) (undo base)) :
    legal s := by
  refine ⟨recipe paths ++ base,?_⟩
  rw [run_append]
  apply parts
  · rw [body_run,recipe_returns,← body_run,hb]
  · rw [corners_run]
    exact (run_eq _ _ _).mpr hc

end Fto.Lower
