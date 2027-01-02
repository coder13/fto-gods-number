import Fto.Symmetry

/-! Arrival-first certificates in an explicit solved frame. -/
namespace Fto.Construct23.ForwardFrame
open Fto

def frame (r : Fin 12) : State := fun i =>
  solved (Fin.ofNat 60 (readSite (frameRow r.val) i))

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

theorem frame_goal (r : Fin 12) : goal (frame r) := ⟨r, rfl⟩

def emit (r : Fin 12) (arrival correction : List Move) : State :=
  run (run (frame r) arrival) correction

theorem covered (r : Fin 12) (u k : List Move) (n : Nat)
    (cost : u.length + k.length ≤ n) : within (emit r u k) n := by
  refine ⟨back k ++ back u, ?_, ?_⟩
  · simp only [List.length_append, back_length]
    omega
  · change goal (run (run (run (frame r) u) k) (back k ++ back u))
    rw [run_append, undo, undo]
    exact frame_goal r

theorem aligned (r : Fin 12) (u v p k : List Move)
    (route : run (run (frame r) u) p = run (frame r) v) :
    emit r u (p ++ k) = emit r v k := by
  simp only [emit, run_append, route]

-- Equality of full endpoints also equates their native stabilizers in every
-- frame, including when the arrival frame is not the identity.
theorem aligned_stabilizer (r : Fin 12) (u v p k : List Move)
    (route : run (run (frame r) u) p = run (frame r) v)
    (g : Symmetry.Index) :
    Symmetry.act g (emit r u (p ++ k)) = emit r u (p ++ k) ↔
      Symmetry.act g (emit r v k) = emit r v k := by
  rw [aligned r u v p k route]

namespace Control
-- The first complete-at-22 aligned receipt, frame 2. Both finishes are
-- nonempty B words, and the longer finish includes the alignment route.
def u : List Move := [2,7,13,8,6,15,4,7,7,14,15,7,10]
def v : List Move := [2,7,13,8,11,12,7,3,12,6,11,14,10]
def p : List Move := [6,3,6,7,11,6,11,15]
def k : List Move := [3]

theorem route : run (run (frame 2) u) p = run (frame 2) v := by
  have h : ∀ i : Site, run (run (frame 2) u) p i = run (frame 2) v i := by
    decide +kernel
  exact funext h

theorem b_only : ∀ m ∈ p ++ k, m.val % 8 ∈ ([3,4,6,7] : List Nat) := by
  decide +kernel

theorem overlap : emit 2 u (p ++ k) = emit 2 v k := aligned 2 u v p k route

theorem costs : u.length + (p ++ k).length ≤ 23 ∧ v.length + k.length ≤ 23 := by
  decide

theorem witness : within (emit 2 u (p ++ k)) 23 := covered 2 u _ 23 costs.1

theorem stabilizers (g : Symmetry.Index) :
    Symmetry.act g (emit 2 u (p ++ k)) = emit 2 u (p ++ k) ↔
      Symmetry.act g (emit 2 v k) = emit 2 v k := aligned_stabilizer 2 u v p k route g
end Control

#print axioms covered
#print axioms Control.route
#print axioms Control.overlap
#print axioms Control.stabilizers
end Fto.Construct23.ForwardFrame
