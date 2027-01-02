import Fto.Lower.Batch

/-! Conditional coverage of a rectangular set of setups and finishes. -/
namespace Fto.Lower.FamilyWaveUnion
open Orbit

abbrev Setup := List Move
abbrev End := List Move × Fin 12
def middle (e : End) := run (frame e.2) (undo e.1)
def start (p : Setup) (e : End) := run (middle e) (undo p)

/-- A whole product can be certified from its factors. -/
theorem rectangle (p : Setup) (e : End) (hp : p.length ≤ 14) (he : e.1.length ≤ 9) :
    within (start p e) 23 := by
  refine ⟨p ++ e.1, by rw [List.length_append]; omega, e.2, ?_⟩
  change run (start p e) (p ++ e.1) = frame e.2
  rw [run_append, run_eq, run_eq]
  rfl

theorem lane (p : Setup) (e : End) (x : State) :
    corners (start p e) = corners x ↔ run (corners x) p = corners (middle e) := by
  unfold start
  rw [corners_run,run_eq (corners x) _ p]
  exact eq_comm

theorem endpoint (p : Setup) (e : End) (x : State) :
    body (start p e) = body x ↔ run (body x) p = body (middle e) := by
  unfold start
  rw [body_run,run_eq (body x) _ p]
  exact eq_comm

abbrev Route := List Setup × List End

/-- Take the union of routes for each corner before testing all corners.
Different corners of the same body can use different intermediates. -/
def supplies (rs : List Route) (b k : State) :=
  ∃ r ∈ rs, ∃ p ∈ r.1, ∃ e ∈ r.2,
    run b p = body (middle e) ∧ run k p = corners (middle e)

theorem union_iff (rs : List Route) (x : State) :
    supplies rs (body x) (corners x) ↔
    ∃ r ∈ rs, ∃ p ∈ r.1, ∃ e ∈ r.2, start p e = x := by
  constructor
  · rintro ⟨r,hr,p,hp,e,he,hb,hc⟩
    exact ⟨r,hr,p,hp,e,he,parts ((endpoint p e x).mpr hb) ((lane p e x).mpr hc)⟩
  · rintro ⟨r,hr,p,hp,e,he,h⟩
    exact ⟨r,hr,p,hp,e,he,(endpoint p e x).mp (congrArg body h),
      (lane p e x).mp (congrArg corners h)⟩

theorem family (rs : List Route) (b : State)
    (budget : ∀ r ∈ rs, (∀ p ∈ r.1, p.length ≤ 14) ∧ (∀ e ∈ r.2, e.1.length ≤ 9))
    (xs : List State) (fixed : ∀ x ∈ xs, body x = b)
    (hits : ∀ x ∈ xs, supplies rs b (corners x)) :
    ∀ x ∈ xs, within x 23 := by
  intro x hx
  have hit := hits x hx
  rw [← fixed x hx, union_iff] at hit
  obtain ⟨r,hr,p,hp,e,he,h⟩ := hit
  rw [← h]
  exact rectangle p e ((budget r hr).1 p hp) ((budget r hr).2 e he)

/-- For a specified target body and finish body, a setup must have
the specified pullback on every edge and centre label. -/
theorem determined (p q : Setup) (e f : End) (x : State)
    (a : body (start p e) = body x) (b : body (start q f) = body x)
    (same : body (middle e) = body (middle f)) :
    run (body (middle e)) (undo p) = run (body (middle e)) (undo q) := by
  rw [← body_run, ← body_run]
  exact a.trans ((show body (run (middle e) (undo q)) = body x by
    rw [body_run, same, ← body_run]
    exact b).symm)

private theorem sizes {α β : Type} (xs : List α) (f : α → List β) (k : Nat)
    (h : ∀ i ∈ xs, (f i).length ≤ k) : (xs.flatMap f).length ≤ xs.length * k := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul, Nat.add_comm]
    exact Nat.add_le_add (ih (fun i hi => h i (by simp [hi]))) (h x (by simp))

noncomputable def fits (x : State) (p : Setup) (e : End) : Bool := by
  classical
  exact decide (run (body x) p = body (middle e))

private theorem fits_iff (x : State) (p : Setup) (e : End) :
    fits x p e = true ↔ body (start p e) = body x := by
  classical
  rw [endpoint]
  exact decide_eq_true_eq.to_iff

private theorem recolour (f : Nat → Nat) (s : State) (w : List Move) :
    run (f ∘ s) w = f ∘ run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons m t ih => exact ih (step s m)

noncomputable def equal (a b : State) : Bool := by
  classical
  exact decide (a = b)

private theorem equal_iff (a b : State) : equal a b = true ↔ a = b := by
  classical
  exact decide_eq_true_eq.to_iff

private theorem restrict {α : Type} (l : List α) (p q : α → Bool)
    (sub : ∀ a, p a = true → q a = true) :
    (l.filter p).length ≤ (l.filter q).length := by
  induction l with
  | nil => simp
  | cons a t ih =>
    cases h : p a with
    | true => simpa [h,sub a h] using ih
    | false => cases hq : q a <;> simp [h,hq] <;> omega

/-- Keep up to c setups per body action in main. Each finish has at
most c compatible main setups. Each remaining setup has at most m
compatible finishes. This upper bound never charges a missing start
as a new lower bound. -/
theorem ceiling (x : State) (main extra : List Setup) (finishes : List End)
    (states : List State) (distinct : states.Nodup) (c m : Nat)
    (hc : ∀ e ∈ finishes, (main.filter (fun p => fits x p e)).length ≤ c)
    (hm : ∀ p ∈ extra, (finishes.filter (fits x p)).length ≤ m)
    (cover : ∀ y ∈ states, body y = body x ∧
      ∃ p ∈ main ++ extra, ∃ e ∈ finishes, start p e = y) :
    states.length ≤ finishes.length * c + extra.length * m := by
  let first := fun e => (main.filter (fun p => fits x p e)).map (fun p => start p e)
  let rest := fun p => (finishes.filter (fits x p)).map (start p)
  have a := sizes finishes first c (by simpa [first] using hc)
  have b := sizes extra rest m (by simpa [rest] using hm)
  have sub : states ⊆ finishes.flatMap first ++ extra.flatMap rest := by
    intro y hy
    obtain ⟨eq,p,hp,e,he,rfl⟩ := cover y hy
    have fit := (fits_iff x p e).mpr eq
    rcases List.mem_append.mp hp with hp | hp
    · exact List.mem_append.mpr (.inl (List.mem_flatMap.mpr ⟨e,he,
        List.mem_map.mpr ⟨p,List.mem_filter.mpr ⟨hp,fit⟩,rfl⟩⟩))
    · exact List.mem_append.mpr (.inr (List.mem_flatMap.mpr ⟨p,hp,
        List.mem_map.mpr ⟨e,List.mem_filter.mpr ⟨he,fit⟩,rfl⟩⟩))
  have le := distinct.length_le_of_subset sub
  rw [List.length_append] at le
  exact Nat.le_trans le (Nat.add_le_add a b)

/-- Check the two lists separately. The marker identifies each edge and
each centre triple. Its label names need not be those of the finish. -/
theorem factorBound (x marker : State) (main extra : List Setup) (ends : List End)
    (states : List State) (distinct : states.Nodup) (c m : Nat)
    (shared : ∀ e ∈ ends, ∃ ρ : Nat → Nat, marker = ρ ∘ body (middle e))
    (hc : ∀ k, (main.filter (fun p => equal (run marker (undo p)) k)).length ≤ c)
    (hm : ∀ k, (ends.filter (fun e => equal (body (middle e)) k)).length ≤ m)
    (cover : ∀ y ∈ states, body y = body x ∧
      ∃ p ∈ main ++ extra, ∃ e ∈ ends, start p e = y) :
    states.length ≤ ends.length * c + extra.length * m := by
  refine ceiling x main extra ends states distinct c m ?_ ?_ cover
  · intro e he
    obtain ⟨ρ,h⟩ := shared e he
    refine Nat.le_trans (restrict _ _ _ ?_) (hc (ρ ∘ body x))
    intro p hp
    apply (equal_iff _ _).mpr
    have eq := (fits_iff x p e).mp hp
    rw [h, recolour, ← body_run]
    exact congrArg (fun s => ρ ∘ s) eq
  · intro p _
    refine Nat.le_trans (restrict _ _ _ ?_) (hm (run (body x) p))
    intro e he
    exact (equal_iff _ _).mpr ((endpoint p e x).mp ((fits_iff x p e).mp he)).symm

#print axioms rectangle
#print axioms union_iff
#print axioms family
#print axioms lane
#print axioms determined
#print axioms ceiling
#print axioms factorBound
end Fto.Lower.FamilyWaveUnion
