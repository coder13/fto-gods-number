import Fto.EdgeLayout

/-! Native (unquotiented) edge permutations of legal states are even. -/
namespace Fto.Lower.LegalEdges
open Fto Fto.Physical.ProductGraph.EdgeLayout

def site (i : Fin 12) : Site := ⟨24+i.val, by have := i.isLt; omega⟩
def row (s : State) : Row 12 := fun i => s (site i)

/-- Adjacent transpositions of the native edge slots for each move. -/
def swaps (m : Move) : List (Fin 11) :=
  match m.val with
  | 0 => [2, 1, 2, 10, 9, 8, 7, 6, 5, 4, 3, 4, 5, 6, 7, 8, 9, 10]
  | 1 => [6, 5, 4, 5, 6, 8, 7, 8]
  | 2 => [1, 0, 1, 7, 6, 5, 4, 3, 2, 3, 4, 5, 6, 7]
  | 3 => [6, 5, 6, 10, 9, 8, 7, 8, 9, 10]
  | 4 => [2, 1, 0, 1, 2, 8, 7, 6, 5, 4, 3, 4, 5, 6, 7, 8]
  | 5 => [5, 9, 8, 7, 6, 7, 8, 9]
  | 6 => [1, 9, 8, 7, 6, 5, 4, 3, 2, 3, 4, 5, 6, 7, 8, 9]
  | 7 => [5, 4, 5, 7, 6, 7]
  | 8 => [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 2, 4, 5, 6, 7, 8, 9, 10]
  | 9 => [8, 7, 6, 5, 4, 5, 6, 8]
  | 10 => [7, 6, 5, 4, 3, 2, 1, 0, 1, 3, 4, 5, 6, 7]
  | 11 => [10, 9, 8, 7, 6, 5, 6, 8, 9, 10]
  | 12 => [8, 7, 6, 5, 4, 3, 2, 1, 0, 1, 2, 4, 5, 6, 7, 8]
  | 13 => [9, 8, 7, 6, 5, 7, 8, 9]
  | 14 => [9, 8, 7, 6, 5, 4, 3, 2, 1, 3, 4, 5, 6, 7, 8, 9]
  | 15 => [7, 6, 5, 4, 5, 7]
  | _ => []

set_option maxHeartbeats 8000000

theorem swaps_even : ∀ m, (swaps m).length % 2 = 0 := by decide +kernel
theorem swaps_action : ∀ m i, site (apply (swaps m) i) = src m (site i) := by
  decide +kernel

theorem row_step (s : State) (m : Move) :
    row (step s m) = (row s) ∘ apply (swaps m) := by
  funext i
  exact congrArg s (swaps_action m i).symm

theorem legal_even {s : State} (hs : legal s) : Signed (row solved) (row s) false := by
  obtain ⟨w,rfl⟩ := hs
  have aux (v : List Move) (t : State) (h : Signed (row solved) (row t) false) :
      Signed (row solved) (row (run t v)) false := by
    induction v generalizing t with
    | nil => exact h
    | cons m v ih =>
      have he : ((swaps m).length % 2 == 1) = false := by
        rw [swaps_even]
        decide
      have hm := byWord (row t) (swaps m)
      rw [he, ← row_step] at hm
      exact ih _ (by simpa using h.chain hm)
  exact aux w solved .start

theorem solved_row : ∀ i, row solved i = 24 + i.val := by decide +kernel

theorem signed_injective {x y : Row 12} {b : Bool} (h : Signed x y b)
    (hx : Function.Injective x) : Function.Injective y := by
  have inv : ∀ (i : Fin 11) (j : Fin 12),
      Fto.Physical.ProductGraph.Unshuffle.swap 12 i
        (Fto.Physical.ProductGraph.Unshuffle.swap 12 i j) = j := by decide +kernel
  have sw : ∀ i : Fin 11, Function.Injective (Fto.Physical.ProductGraph.Unshuffle.swap 12 i) := by
    intro i j k e
    exact (inv i j).symm.trans ((congrArg (Fto.Physical.ProductGraph.Unshuffle.swap 12 i) e).trans (inv i k))
  induction h with
  | start => exact hx
  | next _ i ih => exact ih.comp (sw i)

theorem signed_range {x y : Row 12} {b : Bool} (h : Signed x y b)
    (hx : ∀ i, 24 ≤ x i ∧ x i < 36) :
    ∀ i, 24 ≤ y i ∧ y i < 36 := by
  induction h with
  | start => exact hx
  | next _ i ih => exact fun j => ih (Fto.Physical.ProductGraph.Unshuffle.swap 12 i j)

theorem legal_injective {s : State} (hs : legal s) : Function.Injective (row s) := by
  apply signed_injective (legal_even hs)
  intro i j h
  rw [solved_row, solved_row] at h
  apply Fin.ext
  omega

theorem legal_range {s : State} (hs : legal s) :
    ∀ i, 24 ≤ row s i ∧ row s i < 36 :=
  signed_range (legal_even hs) (fun i => by rw [solved_row]; have := i.isLt; omega)

end Fto.Lower.LegalEdges
#print axioms Fto.Lower.LegalEdges.legal_even
