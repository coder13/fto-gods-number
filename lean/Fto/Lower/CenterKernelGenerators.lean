import Fto.Lower.LocalMoveRelations

/-! Concrete ten-turn scrambles which fix all corner and edge sites.
The full subgroup order is checked separately by the native Schreier audit. -/
namespace Fto.Lower.CenterKernelGenerators
open Fto Fto.LocalMoveRelations

def scrambles : List (List Move) := [
  [5, 9, 11, 15, 11, 7, 11, 9, 13, 9],
  [10, 4, 2, 6, 10, 15, 12, 7, 2, 14],
  [9, 2, 12, 6, 4, 1, 12, 14, 4, 10],
  [14, 11, 6, 3, 1, 6, 15, 14, 7, 9],
  [7, 14, 15, 10, 4, 2, 6, 10, 12, 2],
  [12, 3, 8, 9, 0, 1, 11, 14, 4, 6],
  [9, 5, 8, 3, 6, 11, 14, 0, 1, 13],
  [0, 2, 15, 10, 8, 2, 12, 7, 4, 10],
  [8, 11, 6, 11, 14, 11, 8, 5, 8, 13]
]

set_option maxHeartbeats 80000000 in
set_option maxRecDepth 10000 in
theorem lengths : ∀ w ∈ scrambles, w.length = 10 := by
  decide +kernel

set_option maxHeartbeats 80000000 in
set_option maxRecDepth 10000 in
theorem fixes : ∀ w ∈ scrambles, ∀ i : Fin 36,
    address w (Fin.ofNat 60 i.val) = Fin.ofNat 60 i.val := by
  decide +kernel

theorem preserves (s : State) (w : List Move) (hw : w ∈ scrambles)
    (i : Fin 36) : run s w (Fin.ofNat 60 i.val) = s (Fin.ofNat 60 i.val) := by
  rw [run_apply, fixes w hw i]

theorem preserves_concat (s : State) (ws : List (List Move))
    (hw : ∀ w ∈ ws, w ∈ scrambles) (i : Fin 36) :
    run s ws.flatten (Fin.ofNat 60 i.val) = s (Fin.ofNat 60 i.val) := by
  induction ws generalizing s with
  | nil => rfl
  | cons w ws ih =>
    change run s (w ++ ws.flatten) _ = _
    rw [run_append, ih (run s w) (fun v hv => hw v (List.mem_cons_of_mem _ hv)),
      preserves s w (hw w (List.mem_cons_self ..)) i]

#print axioms lengths
#print axioms fixes
#print axioms preserves
#print axioms preserves_concat
end Fto.Lower.CenterKernelGenerators
