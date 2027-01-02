import Guard221Symmetry
import CenterFiberGeneral

/-! Reduce the full-state obligation on a named side to the existing
    physical center-fiber catalogue. No short paths are supplied by the
    choice of a representative. -/
namespace Fto.Construct23.GuardSliceFiber
open Fto Fto.Lower.LegalCoordinates
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardSideCodec
open Fto.Construct23.CenterFiberGeneral Fto.Construct23.CenterFixedFiber
noncomputable section

abbrev PairKey := Fin 369600 × Fin 369600

def representative (k : PairKey) : Position := Classical.choose (pairRank_onto k)

theorem representative_rank (k : PairKey) : pairRank (representative k) = k :=
  Classical.choose_spec (pairRank_onto k)

theorem slice_of_centers {s t : State} (p : Slice) (hc : centers s t)
    (ht : sliceMatch p t) : sliceMatch p s := by
  have inside : ∀ b i, 36 ≤ (slot b i).val := by decide +kernel
  intro i
  exact (hc _ (inside p.side i)).trans (ht i)

/-- The named side fixes 1 of 369600 palettes. For every compatible
    opposite palette, solve every edge/corner index in its physical fiber.
    The catalogue is noncomputable and does not itself supply solutions. -/
theorem slice_iff (p : Slice) (n : Nat) :
    (∀ s, legal s → sliceMatch p s → within s n) ↔
      ∀ k : PairKey, sliceMatch p (representative k).val →
        ∀ i : Index, within ((Classical.choose (exact_fiber (representative k))) i).val.val n := by
  constructor
  · intro solve k hk
    apply (coverage_iff (representative k) n).mp
    intro s hs hc
    exact solve s hs (slice_of_centers p hc hk)
  · intro solve s hs hp
    let t : Position := ⟨s,hs⟩
    let k := pairRank t
    have hc : centers s (representative k).val :=
      (pairRank_eq t (representative k)).mp (by rw [representative_rank])
    have hk : sliceMatch p (representative k).val :=
      slice_of_centers p (fun i hi => (hc i hi).symm) hp
    exact (coverage_iff (representative k) n).mpr (solve k hk) s hs hc

open Fto.Lower.LegalCentrePalettes

def sideRank (t : Position) (b : Bool) : Fin 369600 :=
  paletteRank t.val t.property (!b)

def pack (b : Bool) (fixed other : Fin 369600) : PairKey :=
  if b then (fixed, other) else (other, fixed)

def opposite (b : Bool) (k : PairKey) : Fin 369600 :=
  if b then k.2 else k.1

theorem sideRank_rep (b : Bool) (k : PairKey) :
    sideRank (representative k) b = (if b then k.1 else k.2) := by
  cases b with
  | false => exact congrArg Prod.snd (representative_rank k)
  | true => exact congrArg Prod.fst (representative_rank k)

theorem slice_rank_eq (p : Slice) (s t : Position)
    (hs : sliceMatch p s.val) (ht : sliceMatch p t.val) :
    sideRank s p.side = sideRank t p.side := by
  have cover : ∀ b i, i ∈ nativeSites b → ∃ j : Fin 12, slot (!b) j = i := by
    decide +kernel
  apply paletteRank_eq
  intro i hi
  obtain ⟨j,hj⟩ := cover (!p.side) i hi
  have hj' : slot p.side j = i := by simpa using hj
  rw [← hj']
  exact (hs j).trans (ht j).symm

theorem slice_of_rank (p : Slice) (s t : Position)
    (h : sideRank s p.side = sideRank t p.side) (ht : sliceMatch p t.val) :
    sliceMatch p s.val := by
  have inside : ∀ b i, slot b i ∈ nativeSites (!b) := by decide +kernel
  intro i
  exact (paletteRank_injective s.property t.property (!p.side) h
    _ (inside p.side i)).trans (ht i)

theorem pack_eta (b : Bool) (k : PairKey) :
    pack b (if b then k.1 else k.2) (opposite b k) = k := by
  cases b <;> cases k <;> rfl

/-- For a realizable named slice, only the opposite palette varies.
    Each of its 369600 fibers still needs full edge/corner certificates. -/
theorem one_side_iff (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (n : Nat) :
    (∀ s, legal s → sliceMatch p s → within s n) ↔
      ∀ q : Fin 369600,
        ∀ i : Index, within
          ((Classical.choose (exact_fiber
            (representative (pack p.side (sideRank t p.side) q)))) i).val.val n := by
  constructor
  · intro h q
    have hr : sideRank (representative (pack p.side (sideRank t p.side) q))
          p.side = sideRank t p.side := by
      rw [sideRank_rep]
      cases p.side <;> rfl
    exact (slice_iff p n).mp h _ (slice_of_rank p _ _ hr ht)
  · intro h
    apply (slice_iff p n).mpr
    intro k hk
    have hr := slice_rank_eq p (representative k) t hk ht
    rw [sideRank_rep] at hr
    have e : pack p.side (sideRank t p.side) (opposite p.side k) = k := by
      rw [← hr]
      exact pack_eta _ _
    have hq := h (opposite p.side k)
    rwa [e] at hq

/-- Combining the exact fiber obligation with the physical transport
    theorem supplies a global bound once both finite obligations hold. -/
theorem upper_of_fibers {N : Nat} (slices : Fin N → Slice)
    (solve : ∀ j k, sliceMatch (slices j) (representative k).val →
      ∀ i : Index, within ((Classical.choose (exact_fiber (representative k))) i).val.val 21)
    (access : ∀ s, legal s → ∃ w : List Move, w.length ≤ 2 ∧
      ∃ a b : Symmetry.Index, ∃ j : Fin N,
        sliceMatch (slices j) (Symmetry.act b (Symmetry.act a (run s w)))) :
    upper 23 := by
  apply upper_of_transported_slices slices _ access
  intro j
  exact (slice_iff (slices j) 21).mpr (solve j)

#print axioms one_side_iff
#print axioms slice_of_rank
#print axioms slice_rank_eq
#print axioms slice_of_centers
#print axioms slice_iff
#print axioms upper_of_fibers
end
end Fto.Construct23.GuardSliceFiber
