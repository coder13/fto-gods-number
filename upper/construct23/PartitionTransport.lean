import GuardedArrival

/-! Transport a finite marked-site calculation to arbitrary repeated colours.
    A partition is represented by a choice of site representative. -/
namespace Fto.Construct23.PartitionTransport
open Fto

theorem run_map (f : Nat → Nat) (s : State) (w : List Move) :
    run (fun i => f (s i)) w = fun i => f (run s w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

def marked (rep : Site → Site) : State := fun i => (rep i).val

/-- Only the marked calculation and the endpoint's colour agreement need
    checking. No distinctness of colours is required. -/
theorem transport (rep : Site → Site) (x : State)
    (agree : ∀ i, x i = x (rep i)) (u v : List Move)
    (check : run (marked rep) u = run (marked rep) v) :
    run x u = run x v := by
  let paint : Nat → Nat := fun n => x (Fin.ofNat 60 n)
  have restore : (fun i => paint (marked rep i)) = x := by
    funext i
    have hi : Fin.ofNat 60 (rep i).val = rep i := Fin.ext (by simp)
    exact (congrArg x hi).trans (agree i).symm
  have h := congrArg (fun s : State => fun i => paint (s i)) check
  rw [← run_map, ← run_map, restore] at h
  exact h

#print axioms transport
end Fto.Construct23.PartitionTransport
