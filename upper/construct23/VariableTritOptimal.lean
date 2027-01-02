import VariablePricedScores

/-! Exact cost of the edge-trit projection. This does not assert that the
    corresponding word is shortest for its full sticker permutation. -/
namespace Fto.Construct23.VariableTritOptimal
open Fto.Algebra Fto.Construct23.VariablePricedScores

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def reach : Nat → List Edge
  | 0 => [0]
  | n+1 => (List.finRange 8).flatMap fun m => (reach n).map (shift m)

theorem mem_reach (w : List Shift) : eWord w ∈ reach w.length := by
  induction w with
  | nil => simp [reach, eWord]
  | cons m w ih =>
    simp only [List.length_cons, reach, List.mem_flatMap, List.mem_map]
    exact ⟨m, List.mem_finRange _, eWord w, ih, rfl⟩

private theorem small : ∀ k : Fin 4, ∀ e ∈ reach k.val,
    (tritWord e).length ≤ k.val := by
  decide +kernel

theorem trit_length_min (w : List Shift) :
    (tritWord (eWord w)).length ≤ w.length := by
  by_cases h : w.length < 4
  · exact small ⟨w.length,h⟩ _ (mem_reach w)
  · have := (trit_spec (eWord w)).2
    omega

/-- Any checker word with the specified edge action costs at least the
    selected trit word. Its corner and centre actions may differ. -/
theorem edge_price_min (e : Edge) (w : List Shift) (h : eWord w = e) :
    (tritWord e).length ≤ w.length := by
  simpa only [h] using trit_length_min w

theorem edge_price_attained (e : Edge) :
    eWord (tritWord e) = e := (trit_spec e).1

#print axioms trit_length_min
#print axioms edge_price_min
end Fto.Construct23.VariableTritOptimal
