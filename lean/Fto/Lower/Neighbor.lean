import Fto.Model

namespace Fto

/-- A solved neighbour can be reached by undoing one turn. -/
theorem neighbor_within {s : State} {n : Nat}
    (h : within s n) (m : Move) : within (step s m) (n + 1) := by
  obtain ⟨w, hw, hg⟩ := h
  refine ⟨inverse m :: w, ?_, ?_⟩
  · simp only [List.length_cons]
    omega
  · change goal (run (step (step s m) (inverse m)) w)
    rw [undo_step]
    exact hg

set_option maxHeartbeats 8000000

theorem double_src : ∀ m i, src m (src m i) = src (inverse m) i := by
  decide +kernel

theorem double_step (s : State) (m : Move) :
    step (step s m) m = step s (inverse m) := by
  funext i
  exact congrArg s (double_src m i)

/-- When the first solution turn is the neighbour's turn, it cancels. -/
theorem neighbor_cancel {s : State} {w : List Move} (m : Move)
    (h : goal (run s (m :: w))) : within (step s m) w.length := by
  exact ⟨w, Nat.le_refl _, h⟩

/-- Two turns on the same face combine into one. -/
theorem neighbor_combine {s : State} {w : List Move} (m : Move)
    (h : goal (run s (inverse m :: w))) :
    within (step s m) (w.length + 1) := by
  refine ⟨m :: w, by simp, ?_⟩
  change goal (run (step (step s m) m) w)
  rw [double_step]
  exact h

/-- A commuting first turn can be moved before a cancellation. -/
theorem neighbor_commute_cancel {s : State} {w : List Move} (m a : Move)
    (comm : ∀ x : State, step (step x m) a = step (step x a) m)
    (h : goal (run s (a :: m :: w))) :
    within (step s m) (w.length + 1) := by
  refine ⟨a :: w, by simp, ?_⟩
  change goal (run (step (step s m) a) w)
  rw [comm]
  exact h

/-- A commuting first turn can be moved before a same-face combination. -/
theorem neighbor_commute_combine {s : State} {w : List Move} (m a : Move)
    (comm : ∀ x : State, step (step x m) a = step (step x a) m)
    (h : goal (run s (a :: inverse m :: w))) :
    within (step s m) (w.length + 2) := by
  refine ⟨[a, m] ++ w, by simp, ?_⟩
  change goal (run (step (step (step s m) a) m) w)
  rw [comm, double_step]
  exact h

end Fto
