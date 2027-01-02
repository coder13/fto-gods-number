import Fto.Model

/-! Full-site action certificates justify replacing a contiguous scramble. -/
namespace Fto.LocalMoveRelations

def address : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (address w i)

theorem run_apply (s : State) (w : List Move) (i : Site) :
    run s w i = s (address w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s m) w i = s (src m (address w i))
    rw [ih]
    rfl

theorem replacement (u v : List Move)
    (h : ∀ i, address u i = address v i) (s : State) :
    run s u = run s v := by
  funext i
  rw [run_apply, run_apply, h]

theorem in_context (a u v b : List Move)
    (h : ∀ i, address u i = address v i) (s : State) :
    run s (a ++ u ++ b) = run s (a ++ v ++ b) := by
  simp only [run_append]
  rw [replacement u v h]

set_option maxRecDepth 10000
set_option maxHeartbeats 8000000

theorem sample0 : ∀ i, address [1, 0, 1, 2, 5] i = address [0, 2, 1, 5, 1] i := by
  decide +kernel

theorem sample1 : ∀ i, address [10, 13, 2, 5, 9] i = address [9, 0, 2, 8, 10] i := by
  decide +kernel

theorem sample2 : ∀ i, address [13, 8, 13, 0, 1] i = address [1, 2, 13, 10, 13] i := by
  decide +kernel

theorem sample3 : ∀ i, address [14, 15, 6, 7, 12] i = address [12, 7, 3, 15, 11] i := by
  decide +kernel

theorem sample4 : ∀ i, address [0, 1, 0, 1, 5, 2] i = address [2, 1, 5, 8, 1] i := by
  decide +kernel

theorem sample5 : ∀ i, address [5, 8, 10, 9, 5, 2] i = address [2, 9, 8, 10, 13] i := by
  decide +kernel

theorem sample6 : ∀ i, address [9, 5, 2, 8, 13, 8] i = address [1, 0, 13, 2, 1, 5] i := by
  decide +kernel

theorem sample7 : ∀ i, address [13, 2, 13, 8, 10, 1] i = address [5, 10, 8, 9, 2, 9] i := by
  decide +kernel

#print axioms sample0
#print axioms replacement
#print axioms in_context
end Fto.LocalMoveRelations
