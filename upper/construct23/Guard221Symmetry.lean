import Guard221Universal
import SymmetryLegalTransfer

/-! Physical lifting of the symmetry-selective guard routes. -/
namespace Fto.Construct23.Guard221Symmetry
open Fto Fto.Construct23.Guard220Layers Fto.Construct23.GuardSideCodec
open Fto.Construct23.GuardPatternTransfer Fto.Construct23.SymmetryLegalTransfer

structure Slice where
  side : Bool
  colors : Fin 12 → Nat

def sliceMatch (p : Slice) (s : State) : Prop :=
  ∀ i, s (slot p.side i) = p.colors i

/-- A two-symmetry receipt checks only the selected sites. The actions
    themselves are the physical full-state symmetries. -/
theorem route_sound (srcSlice dstSlice : Slice) (w : List Move)
    (a b : Symmetry.Index) (f : Fin 12 → Fin 12)
    (pos_ok : ∀ i, pull w (Symmetry.pos a (Symmetry.pos b (slot dstSlice.side i))) =
      slot srcSlice.side (f i))
    (col_ok : ∀ i, Symmetry.col b (Symmetry.col a (srcSlice.colors (f i))) =
      dstSlice.colors i)
    (s : State) (hs : sliceMatch srcSlice s) :
    sliceMatch dstSlice (Symmetry.act b (Symmetry.act a (run s w))) := by
  intro i
  change Symmetry.col b (Symmetry.col a
    (run s w (Symmetry.pos a (Symmetry.pos b (slot dstSlice.side i))))) = _
  rw [read_pull, pos_ok, hs]
  exact col_ok i

/-- A single checked route charges its actual length. The destination
    hypothesis concerns the complete legal state, including unrestricted sites. -/
theorem within_of_route (srcSlice dstSlice : Slice) (w : List Move)
    (a b : Symmetry.Index) (f : Fin 12 → Fin 12) (n m : Nat)
    (pos_ok : ∀ i, pull w (Symmetry.pos a (Symmetry.pos b (slot dstSlice.side i))) =
      slot srcSlice.side (f i))
    (col_ok : ∀ i, Symmetry.col b (Symmetry.col a (srcSlice.colors (f i))) =
      dstSlice.colors i)
    (solve : ∀ t, legal t → sliceMatch dstSlice t → within t n)
    {s : State} (hs : legal s) (hp : sliceMatch srcSlice s)
    (budget : w.length + n ≤ m) : within s m := by
  have ha := paired_transfer (legal_run hs w) a n
  have hb := paired_transfer ha.1 b n
  have hd := route_sound srcSlice dstSlice w a b f pos_ok col_ok s hp
  exact prepend (ha.2 (hb.2 (solve _ hb.1 hd))) budget

/-- Transport the complete physical state to a certified named slice.
    Both paired symmetries are reversed at zero move cost. -/
theorem upper_of_transported_slices {N : Nat} (slices : Fin N → Slice)
    (solve : ∀ i s, legal s → sliceMatch (slices i) s → within s 21)
    (access : ∀ s, legal s → ∃ w : List Move, w.length ≤ 2 ∧
      ∃ a b : Symmetry.Index, ∃ i : Fin N,
        sliceMatch (slices i) (Symmetry.act b (Symmetry.act a (run s w)))) :
    upper 23 := by
  intro s hs
  obtain ⟨w,hw,a,b,i,hm⟩ := access s hs
  have ha := paired_transfer (legal_run hs w) a 21
  have hb := paired_transfer ha.1 b 21
  have h := ha.2 (hb.2 (solve i _ hb.1 hm))
  exact prepend h (by omega)

#print axioms within_of_route
#print axioms route_sound
#print axioms upper_of_transported_slices
end Fto.Construct23.Guard221Symmetry
