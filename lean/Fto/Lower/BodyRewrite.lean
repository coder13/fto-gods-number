import Fto.Lower.Batch

/-! Physical body-preserving replacements in a scramble. -/
namespace Fto.Lower.BodyRewrite
open Fto

def trace : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (trace w i)

theorem run_trace (s : State) (w : List Move) (i : Site) :
    run s w i = s (trace w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s m) w i = _
    rw [ih]
    rfl

theorem source_body : ∀ (m : Move) (i : Site), 24 ≤ i.val → 24 ≤ (src m i).val := by
  decide +kernel

theorem trace_body (w : List Move) (i : Site) (hi : 24 ≤ i.val) :
    24 ≤ (trace w i).val := by
  induction w with
  | nil => exact hi
  | cons m w ih => exact source_body m _ ih

def bodyEq (s t : State) : Prop := ∀ i : Site, 24 ≤ i.val → s i = t i

theorem run_body {s t : State} (h : bodyEq s t) (w : List Move) :
    bodyEq (run s w) (run t w) := by
  intro i hi
  rw [run_trace, run_trace]
  exact h _ (trace_body w i hi)

/-- Prefixes meeting on the visible body can share a suffix. -/
theorem splice_body (s t : State) (a b v : List Move)
    (h : bodyEq (run s a) (run t b)) :
    bodyEq (run s (a ++ v)) (run t (b ++ v)) := by
  simp only [run_append]
  exact run_body h v

/-- A joined path from a goal gives a solution within its move budget. -/
theorem splice_certificate (s : State) (hs : goal s) (a v : List Move) :
    within (run s (a ++ v)) (a ++ v).length := by
  exact ⟨undo (a ++ v), by simp [undo_length], by rw [run_undo]; exact hs⟩

/-- Equality on the visible body at the actual prefix suffices. -/
theorem substitute_at (s : State) (a u v b : List Move)
    (h : bodyEq (run (run s a) u) (run (run s a) v)) :
    bodyEq (run s (a ++ u ++ b)) (run s (a ++ v ++ b)) := by
  simp only [run_append]
  exact run_body h b

/-- A shorter or equal replacement supplies a solution from the new state. -/
theorem certificate_at (s : State) (hs : goal s) (a u v b : List Move)
    (h : bodyEq (run (run s a) u) (run (run s a) v))
    (len : v.length ≤ u.length) :
    bodyEq (run s (a ++ u ++ b)) (run s (a ++ v ++ b)) ∧
      within (run s (a ++ v ++ b)) (a ++ u ++ b).length := by
  refine ⟨substitute_at s a u v b h, undo (a ++ v ++ b), ?_, ?_⟩
  · simp only [undo_length, List.length_append]
    omega
  · rw [run_undo]
    exact hs

/-- Equal physical body actions permit substitution inside any scramble. -/
theorem substitute (s : State) (a u v b : List Move)
    (h : ∀ i : Site, 24 ≤ i.val → trace u i = trace v i) :
    bodyEq (run s (a ++ u ++ b)) (run s (a ++ v ++ b)) := by
  simp only [run_append]
  apply run_body (w := b)
  intro i hi
  simp only [run_trace, h i hi]

/-- A replacement no longer than the original segment retains the budget
and yields a replayable solution from the new position. -/
theorem certificate (s : State) (hs : goal s) (a u v b : List Move)
    (h : ∀ i : Site, 24 ≤ i.val → trace u i = trace v i)
    (len : v.length ≤ u.length) :
    bodyEq (run s (a ++ u ++ b)) (run s (a ++ v ++ b)) ∧
      within (run s (a ++ v ++ b)) (a ++ u ++ b).length := by
  refine ⟨substitute s a u v b h, undo (a ++ v ++ b), ?_, ?_⟩
  · simp only [undo_length, List.length_append]
    omega
  · rw [run_undo]
    exact hs

end Fto.Lower.BodyRewrite
#print axioms Fto.Lower.BodyRewrite.substitute
