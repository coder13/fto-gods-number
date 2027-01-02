import Fto.Model

/-! Full-site permutation certificates for bounded scramble rewrites. -/
namespace Fto.PermutationTransfer

def track : State := fun i => i.val

theorem run_map (f : Nat → Nat) (s : State) (w : List Move) :
    run (fun i => f (s i)) w = fun i => f (run s w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (fun i => f (step s m i)) w = _
    rw [ih]
    rfl

theorem run_track (s : State) (w : List Move) :
    run s w = fun i => s (Fin.ofNat 60 (run track w i)) := by
  have h : (fun i => s (Fin.ofNat 60 (track i))) = s := by
    funext i
    simp [track]
  calc
    run s w = run (fun i => s (Fin.ofNat 60 (track i))) w := by rw [h]
    _ = _ := run_map (fun n => s (Fin.ofNat 60 n)) track w

/-- Equality on the sixty distinct sites implies equality on every state. -/
theorem lift_action {u v : List Move} (h : run track u = run track v) (s : State) :
    run s u = run s v := by rw [run_track s u, run_track s v, h]

/-- A certified short prefix can replace any equal full-site action. -/
theorem rewrite23 {s : State} (q w a b : List Move)
    (h : goal (run s (q ++ w)))
    (ha : run track (q ++ w) = run track (a ++ b))
    (hl : (a ++ b).length ≤ 23) : within s 23 :=
  ⟨a ++ b, hl, by rw [← lift_action ha s]; exact h⟩

#print axioms run_map
#print axioms run_track
#print axioms lift_action
#print axioms rewrite23
end Fto.PermutationTransfer
