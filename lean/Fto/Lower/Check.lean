import Fto.Lower.Witness

/-! Executable reference checker for small trees and subtrees.
This uses the native 60-site representation throughout. -/
namespace Fto.Lower
open Orbit

def records (out : State → Bool) (b : State) (p : List Move) : Bool :=
  (List.finRange 12).all fun r =>
    if b 24 == body (frame r) 24 && (List.finRange 60).all (fun i => b i == body (frame r) i)
    then out (key r p) else true

def audit (pass : Nat → State → Bool) (out : State → Bool) :
    Nat → State → List Move → Bool
  | 0, b, p => if pass 0 b then records out b p else true
  | d+1, b, p => if pass (d+1) b then
      (records out b p && ((List.finRange 16).all fun m => if nextOK p m then
        audit pass out d (step b m) (p ++ [m]) else true)) else true

private theorem records_sound {out : State → Bool} {b : State} {p : List Move}
    (h : records out b p = true) {r : Fin 12} (e : b = body (frame r)) :
    out (key r p) = true := by
  unfold records at h
  have hr := List.all_eq_true.mp h r (List.mem_finRange r)
  simpa [e] using hr

theorem audit_sound {pass : Nat → State → Bool} {out : State → Bool}
    {d : Nat} {b : State} {p : List Move} (h : audit pass out d b p = true) :
    Tree (fun n s => pass n s = true) (fun k => out k = true) d b p := by
  induction d generalizing b p with
  | zero =>
    intro hp r e
    change pass 0 b = true at hp
    rw [audit,ite_eq_left hp] at h
    exact records_sound (out := out) (b := b) (p := p) (r := r) h e
  | succ d ih =>
    intro hp
    change pass (d+1) b = true at hp
    rw [audit,ite_eq_left hp,Bool.and_eq_true] at h
    refine ⟨fun r e => records_sound (out := out) (b := b) (p := p) (r := r) h.1 e, ?_⟩
    intro m hm
    have hm' := List.all_eq_true.mp h.2 m (List.mem_finRange m)
    rw [ite_eq_left hm] at hm'
    exact ih hm'

/-- Small end-to-end test. Reporting every key with the original colour
at site 1 is a deliberate overestimate. The seed changes that colour. -/
theorem seed_smoke : legal (run solved seed) ∧ ¬ within (run solved seed) 1 := by
  let pass := fun (_ : Nat) (_ : State) => true
  let out := fun k : State => k 1 == solved 1
  have checked : audit pass out 1 (body solved) [] = true := by decide +kernel
  have absent : out (corners (run solved seed)) = false := by decide +kernel
  have safe : Safe (fun n b => pass n b = true) := fun _ _ => rfl
  refine ⟨⟨seed,rfl⟩,fun h => ?_⟩
  have hit := tree_complete safe (audit_sound checked) ((batch_iff (seed_returns solved) 1).mp h)
  exact Bool.false_ne_true (absent.symm.trans hit)

set_option maxHeartbeats 5000000 in
/-- Exact shallow example using the same base word as the H200 quick check. -/
theorem tiny_exact :
    let s := run solved [0,2,1]
    legal s ∧ within s 3 ∧ ¬ within s 2 := by
  let w : List Move := [0,2,1]
  let pass := fun (_ : Nat) (_ : State) => true
  let out := fun (_ : State) => false
  have checked : audit pass out 2 (body (run solved w)) [] = true := by decide +kernel
  have safe : Safe (fun n b => pass n b = true) := fun _ _ => rfl
  refine ⟨⟨w,rfl⟩,⟨undo w,by decide +kernel,0,?_⟩,fun h => ?_⟩
  · have e : solved = frame 0 :=
      funext (by decide +kernel : ∀ i, solved i = frame 0 i)
    exact (run_undo solved w).trans e
  · exact Bool.false_ne_true (tree_complete safe (audit_sound checked) ((batch_iff rfl 2).mp h))

end Fto.Lower
