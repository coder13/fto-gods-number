import Fto.Lower.EdgePopulation

/-! The physical fiber with both center palettes fixed to the solved frame.
    The enumeration is noncomputable and supplies no short solutions. -/
namespace Fto.Construct23.CenterFixedFiber
open Fto Fto.Fibre Fto.Lower Fto.Lower.LegalCoordinates
open Fto.Lower.LegalCentrePalettes

noncomputable section
open scoped Classical
set_option maxHeartbeats 30000000
set_option maxRecDepth 12000

def fixed (s : State) := ∀ i : Site, 36 ≤ i.val → s i = solved i
abbrev CenterPosition := {s : Position // fixed s.val}
abbrev Index := Fin 239500800 × Fin 11520

private def origin : Position := ⟨solved,⟨[],rfl⟩⟩

/-- Change both palettes to the solved palettes while preserving the
    physical corners and edges. The palette operation has no turn bound. -/
private theorem normalize (s : Position) :
    ∃ t : Position, (∀ i : Site, i.val < 36 → t.val i = s.val i) ∧ fixed t.val := by
  obtain ⟨t,ht,hk⟩ := Fto.Lower.ExitMenu.Palettes.realize s
    (paletteRank solved origin.property false, paletteRank solved origin.property true)
  have ha : paletteRank t.val t.property false = paletteRank solved origin.property false :=
    congrArg Prod.fst hk
  have hb : paletteRank t.val t.property true = paletteRank solved origin.property true :=
    congrArg (fun k => k.2.1) hk
  have ca := paletteRank_injective t.property origin.property false ha
  have cb := paletteRank_injective t.property origin.property true hb
  have cover : ∀ i : Site, 36 ≤ i.val → i ∈ nativeSites false ∨ i ∈ nativeSites true := by
    decide +kernel
  exact ⟨t,ht,fun i hi => (cover i hi).elim (ca i) (cb i)⟩

private theorem fixed_ext (s t : Position) (hs : fixed s.val) (ht : fixed t.val)
    (he : LegalEdges.row s.val = LegalEdges.row t.val)
    (hc : cornerRank s.val s.property = cornerRank t.val t.property) : s = t := by
  apply Subtype.ext
  funext i
  by_cases h : i.val < 24
  · have a := cornerRank_spec s.val s.property i h
    have b := cornerRank_spec t.val t.property i h
    rw [hc] at a
    exact a.trans b.symm
  by_cases h' : i.val < 36
  · let j : Fin 12 := ⟨i.val-24,by omega⟩
    have e : LegalEdges.site j = i := by apply Fin.ext; dsimp [LegalEdges.site,j]; omega
    exact e ▸ (congrFun he j)
  · exact (hs i (by omega)).trans (ht i (by omega)).symm

private theorem catalogue :
    ∃ f : Index → CenterPosition, Function.Injective f ∧ ∀ s, ∃ i, f i = s := by
  obtain ⟨bank,bi,_⟩ := EdgeLadder.stage0 origin
  let normalized := fun i => Classical.choose (normalize (bank i))
  have norm := fun i => Classical.choose_spec (normalize (bank i))
  have edge_norm (i) : LegalEdges.row (normalized i).val = LegalEdges.row (bank i).val := by
    funext j
    exact (norm i).1 _ (by unfold LegalEdges.site; simp; omega)
  let pick := fun i j => Classical.choose (CornerLadder.everyCorner (normalized i) j)
  have spec := fun i j => Classical.choose_spec (CornerLadder.everyCorner (normalized i) j)
  have edge_pick (i j) : LegalEdges.row (pick i j).val = LegalEdges.row (bank i).val := by
    apply Eq.trans _ (edge_norm i)
    funext k
    exact (spec i j).1 (LegalEdges.site k) (by unfold LegalEdges.site; simp)
  have fix_pick (i j) : fixed (pick i j).val := fun k hk =>
    ((spec i j).1 k (by omega)).trans ((norm i).2 k hk)
  let f : Index → CenterPosition := fun ij => ⟨pick ij.1 ij.2,fix_pick ij.1 ij.2⟩
  refine ⟨f,?_,?_⟩
  · intro a b h
    have eq : pick a.1 a.2 = pick b.1 b.2 := congrArg Subtype.val h
    have e : a.1 = b.1 := bi ((edge_pick _ _).symm.trans
      ((congrArg (fun s : Position => LegalEdges.row s.val) eq).trans (edge_pick _ _)))
    have c : a.2 = b.2 := (spec a.1 a.2).2.symm.trans
      ((congrArg (fun s : Position => cornerRank s.val s.property) eq).trans (spec b.1 b.2).2)
    exact Prod.ext e c
  · intro s
    let rank := fun i => EdgeLadder.number (bank i)
    have ri : Function.Injective rank := fun i j h => bi (EdgeLadder.equalRow h)
    obtain ⟨i,hi⟩ := CornerLadder.onto rank ri (EdgeLadder.number s.val)
    let j := cornerRank s.val.val s.val.property
    refine ⟨(i,j), Subtype.ext ?_⟩
    exact fixed_ext _ _ (fix_pick i j) s.property
      ((edge_pick i j).trans (EdgeLadder.equalRow hi))
      (spec i j).2

/-- Exact cardinality as a bijection with 239,500,800 × 11,520.
    The coordinates are physical, with no rotation quotient. -/
theorem exact_fiber :
    ∃ f : Index → CenterPosition, Function.Injective f ∧ ∀ s, ∃ i, f i = s :=
  catalogue

/-- Any costed certificate on the complete catalogue transfers to every
    legal state with both palettes fixed, for any explicit budget. -/
theorem costed {n : Nat} (f : Index → CenterPosition)
    (onto : ∀ s, ∃ i, f i = s)
    (solve : ∀ i, within (f i).val.val n) :
    ∀ s : Position, fixed s.val → within s.val n := by
  intro s hs
  obtain ⟨i,hi⟩ := onto ⟨s,hs⟩
  have h := solve i
  rw [hi] at h
  exact h

noncomputable def enumeration : Index → CenterPosition := Classical.choose exact_fiber

theorem enumeration_injective : Function.Injective enumeration :=
  (Classical.choose_spec exact_fiber).1

theorem enumeration_onto : ∀ s, ∃ i, enumeration i = s :=
  (Classical.choose_spec exact_fiber).2

/-- This is an exact reduction of the fixed-center obligation, in the
    solved physical frame. It makes no assumption of independent edge and
    corner solving costs. -/
theorem coverage_iff (n : Nat) :
    (∀ s : State, legal s → fixed s → within s n) ↔
      ∀ e : Fin 239500800, ∀ c : Fin 11520,
        within (enumeration (e,c)).val.val n := by
  constructor
  · exact fun h e c => h _ (enumeration (e,c)).val.property (enumeration (e,c)).property
  · intro h s hs hf
    obtain ⟨⟨e,c⟩,he⟩ := enumeration_onto ⟨⟨s,hs⟩,hf⟩
    have q := h e c
    rw [he] at q
    exact q

/-- A reusable charged route on the product catalogue. The route may depend
    on both coordinates, and its endpoint need not have fixed centres. -/
theorem routed {a b : Nat} (route : ∀ e : Fin 239500800, ∀ c : Fin 11520,
    ∃ w : List Move, w.length ≤ a ∧ within (run (enumeration (e,c)).val.val w) b) :
    ∀ s : State, legal s → fixed s → within s (a+b) := by
  apply (coverage_iff _).mpr
  intro e c
  obtain ⟨w,hw,hh⟩ := route e c
  exact prepend hh (by omega)

#print axioms exact_fiber
#print axioms costed
#print axioms coverage_iff
#print axioms routed
end
end Fto.Construct23.CenterFixedFiber
