import Fto.Model

/-! Labelled-site identities can replace a scramble segment in any context.
The trace records the source site, independently of the starting colours. -/
namespace Fto.Lower.ScrambleReplacement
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
    exact ih (step s m)

theorem identity_context (s : State) {u v : List Move}
    (h : trace u = trace v) (a b : List Move) :
    run s (a ++ u ++ b) = run s (a ++ v ++ b) := by
  have he (t : State) : run t u = run t v := by
    funext i
    rw [run_trace, run_trace, h]
  rw [run_append, run_append, run_append, run_append, he]

/-- A verified site identity with a nonincreasing length preserves any
solution bound, including in the presence of an arbitrary prefix and suffix. -/
theorem replace_solution (s : State) (a u v b : List Move)
    (h : trace u = trace v) (hl : v.length ≤ u.length)
    {n : Nat} (hw : (a ++ u ++ b).length ≤ n)
    (hg : goal (run s (a ++ u ++ b))) :
    (a ++ v ++ b).length ≤ n ∧ goal (run s (a ++ v ++ b)) := by
  constructor
  · simp only [List.length_append] at *
    omega
  · rw [← identity_context s h a b]
    exact hg

#print axioms run_trace
#print axioms replace_solution
end Fto.Lower.ScrambleReplacement
