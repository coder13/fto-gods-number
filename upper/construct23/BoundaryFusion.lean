import Fto.Model

namespace Fto.Construct23.BoundaryFusion
open Fto

def back : List Move → List Move
  | [] => []
  | m :: w => back w ++ [inverse m]

theorem back_length (w : List Move) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back, List.length_append, ih]

theorem undo (s : State) (w : List Move) : run (run s w) (back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (run (step s m) w) (back w ++ [inverse m]) = s
    rw [run_append, ih]
    exact undo_step s m

def fused (a b : Move) : List Move :=
  if a = b then [inverse a] else if inverse a = b then [] else [a, b]

def saving (a b : Move) := 2 - (fused a b).length

theorem double_step (s : State) (a : Move) : step (step s a) a = step s (inverse a) := by
  have h : ∀ m i, src m (src m i) = src (inverse m) i := by decide +kernel
  funext i
  exact congrArg s (h a i)

theorem fused_run (s : State) (a b : Move) :
    run s [a, b] = run s (fused a b) := by
  unfold fused
  split
  · next e => subst b; exact double_step s a
  · next ne =>
    split
    · next e => subst b; exact undo_step s a
    · rfl

theorem fused_length (a b : Move) : (fused a b).length + saving a b = 2 := by
  by_cases h : a = b <;> by_cases h' : inverse a = b <;> simp [saving, fused, h, h']

theorem two_boundaries (s : State) (p mid q : List Move) (a b c d : Move) :
    run s (p ++ [a,b] ++ mid ++ [c,d] ++ q) =
      run s (p ++ fused a b ++ mid ++ fused c d ++ q) := by
  simp only [run_append, fused_run]

theorem covered (p mid q : List Move) (a b c d : Move) {n : Nat}
    (cost : p.length + 2 + mid.length + 2 + q.length ≤ n + saving a b + saving c d) :
    within (run solved (p ++ [a,b] ++ mid ++ [c,d] ++ q)) n := by
  let r := p ++ fused a b ++ mid ++ fused c d ++ q
  have hr : r.length ≤ n := by
    have ha := fused_length a b
    have hc := fused_length c d
    simp only [r, List.length_append]
    omega
  have e : run solved (p ++ [a,b] ++ mid ++ [c,d] ++ q) = run solved r :=
    two_boundaries solved p mid q a b c d
  refine ⟨back r, by simpa only [back_length] using hr, ?_⟩
  rw [e, undo]
  have h : ∀ i : Site, Fin.ofNat 60 (readSite (frameRow 0) i) = i := by decide +kernel
  exact ⟨0, funext fun i => (congrArg solved (h i)).symm⟩

theorem rewrite_covered (u v : List Move) {n : Nat} (len : v.length ≤ n)
    (eq : run solved u = run solved v) : within (run solved u) n := by
  refine ⟨back v, by simpa only [back_length] using len, ?_⟩
  rw [eq, undo]
  have h : ∀ i : Site, Fin.ofNat 60 (readSite (frameRow 0) i) = i := by decide +kernel
  exact ⟨0, funext fun i => (congrArg solved (h i)).symm⟩

def sampleCorrection : List Move := [0,3,0,2,8,11,0,10,0,0,4,0,5,8,12,0,13,0]

theorem sample_two : within (run solved (sampleCorrection ++ [0,1,8,9] ++ [11,5])) 23 := by
  apply rewrite_covered _ (sampleCorrection.take 17 ++ [8,1,8,9,11,5])
  · decide +kernel
  · funext i
    have h : ∀ j : Site,
        run solved (sampleCorrection ++ [0,1,8,9] ++ [11,5]) j =
          run solved (sampleCorrection.take 17 ++ [8,1,8,9,11,5]) j := by decide +kernel
    exact h i

theorem sample_three : within (run solved (sampleCorrection ++ [4,7,12,15] ++ [7,9,13])) 23 := by
  apply rewrite_covered _ (sampleCorrection ++ [4,7,12,9,13])
  · decide +kernel
  · funext i
    have h : ∀ j : Site,
        run solved (sampleCorrection ++ [4,7,12,15] ++ [7,9,13]) j =
          run solved (sampleCorrection ++ [4,7,12,9,13]) j := by decide +kernel
    exact h i

#print axioms fused_run
#print axioms two_boundaries
#print axioms covered
#print axioms sample_two
#print axioms sample_three
end Fto.Construct23.BoundaryFusion
