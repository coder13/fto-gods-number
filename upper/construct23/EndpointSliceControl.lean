import FullSymmetricCorner

/-! The endpoint-12 identity-frame control intersects the named 223 side
    slice. The literal sites and colours are those of GuardBoundaryControl.selected.
    No claim is made about all legal states of this slice. -/
namespace Fto.Construct23.EndpointSliceControl
open Fto Fto.Fibre Fto.Construct23.ExtendedCorner
open Fto.Construct23.WeakestMixedCorner Fto.Construct23.MixedCornerBank
open Fto.Construct23.FullSymmetricCorner

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def slot (j : Fin 12) : Site :=
  Fin.ofNat 60 (([45,46,47,48,49,50,54,55,56,57,58,59] : List Nat).getD j.val 0)

def colors (j : Fin 12) : Nat :=
  ([39,39,40,39,40,42,40,43,42,42,43,43] : List Nat).getD j.val 0

def inSlice (s : State) : Prop := ∀ j, s (slot j) = colors j

/-- A selected side can be any twelve noncorner sites. Its literal colours
    must match the transported endpoint in the same physical frame. -/
theorem transported_slice (i : Fin 29) (e : Index) (a : Symmetry.Index)
    (p : Fin 12 → Site) (v : Fin 12 → Nat)
    (noncorner : ∀ j, 24 ≤ (p j).val)
    (alignment : ∀ j, Symmetry.act a (base i) (p j) = v j)
    (cost : (row i).1.2.length + (word e).length ≤ 23) :
    legal (Symmetry.act a (run (base i) (word e))) ∧
    (∀ j, Symmetry.act a (run (base i) (word e)) (p j) = v j) ∧
    within (Symmetry.act a (run (base i) (word e))) 23 := by
  have hb := base_fixed (base i) (word e) (word_fixed e)
  have ha := Fto.Construct23.SymmetricCornerFamily.action_base a hb
  have hw := weaken (covered (base_within i) (word e))
    (show (word e).length + (row i).1.2.length ≤ 23 by omega)
  obtain ⟨hl,hs⟩ := Fto.Construct23.SymmetricCornerFamily.transport
    (legal_run (base_legal i) _) hw a
  exact ⟨hl, fun j => (ha _ (noncorner j)).trans (alignment j), hs⟩

theorem endpoint_match : inSlice (base 12) := by
  unfold inSlice
  rw [ExtendedCorner.base_observed]
  decide +kernel

theorem preserves (e : Index) : inSlice (run (base 12) (word e)) := by
  have h := base_fixed (base 12) (word e) (word_fixed e)
  have slots : ∀ j : Fin 12, 24 ≤ (slot j).val := by decide +kernel
  intro j
  exact (h _ (slots j)).trans (endpoint_match j)

theorem solved (e : Index) (hc : (row 12).1.2.length + (word e).length ≤ 23) :
    legal (run (base 12) (word e)) ∧ inSlice (run (base 12) (word e)) ∧
      within (run (base 12) (word e)) 23 := by
  refine ⟨legal_run (base_legal 12) _, preserves e, ?_⟩
  exact weaken (covered (base_within 12) (word e)) (by omega)

theorem count : (selected 12).length = 1 := by decide +kernel

#print axioms transported_slice
#print axioms solved
end Fto.Construct23.EndpointSliceControl
