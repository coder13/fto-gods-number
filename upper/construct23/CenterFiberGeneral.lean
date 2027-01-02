import CenterFixedFiber

/-! Every legal named center pair has the same physical edge/corner fiber
    size. Repainting here is an existence construction with no short-cost
    claim. -/
namespace Fto.Construct23.CenterFiberGeneral
open Fto Fto.Fibre Fto.Lower Fto.Lower.LegalCoordinates
open Fto.Lower.LegalCentrePalettes Fto.Construct23.CenterFixedFiber

noncomputable section
open scoped Classical
set_option maxHeartbeats 30000000

def centers (s t : State) : Prop := ∀ i : Site, 36 ≤ i.val → s i = t i
abbrev Fiber (t : Position) := {s : Position // centers s.val t.val}

private theorem ext_parts (s t : Position)
    (base : ∀ i : Site, i.val < 36 → s.val i = t.val i)
    (ce : centers s.val t.val) : s = t := by
  apply Subtype.ext
  funext i
  by_cases h : i.val < 36
  · exact base i h
  · exact ce i (by omega)

/-- Repaint both palettes, preserving all corners and edges. -/
private theorem paint_exists (t s : Position) :
    ∃ u : Position, (∀ i : Site, i.val < 36 → u.val i = s.val i) ∧
      centers u.val t.val := by
  obtain ⟨u,hu,hk⟩ := Fto.Lower.ExitMenu.Palettes.realize s
    (paletteRank t.val t.property false, paletteRank t.val t.property true)
  have ha : paletteRank u.val u.property false = paletteRank t.val t.property false :=
    congrArg Prod.fst hk
  have hb : paletteRank u.val u.property true = paletteRank t.val t.property true :=
    congrArg (fun k => k.2.1) hk
  have ca := paletteRank_injective u.property t.property false ha
  have cb := paletteRank_injective u.property t.property true hb
  have cover : ∀ i : Site, 36 ≤ i.val → i ∈ nativeSites false ∨ i ∈ nativeSites true := by
    decide +kernel
  exact ⟨u,hu,fun i hi => (cover i hi).elim (ca i) (cb i)⟩

private noncomputable def paint (t s : Position) : Position :=
  Classical.choose (paint_exists t s)
private theorem paint_base (t s : Position) (i : Site) (hi : i.val < 36) :
    (paint t s).val i = s.val i := (Classical.choose_spec (paint_exists t s)).1 i hi
private theorem paint_center (t s : Position) : centers (paint t s).val t.val :=
  (Classical.choose_spec (paint_exists t s)).2

private def origin : Position := ⟨solved,⟨[],rfl⟩⟩

def pairRank (s : Position) : Fin 369600 × Fin 369600 :=
  (paletteRank s.val s.property false, paletteRank s.val s.property true)

theorem pairRank_eq (s t : Position) :
    pairRank s = pairRank t ↔ centers s.val t.val := by
  have inside : ∀ b i, i ∈ nativeSites b → 36 ≤ (i : Site).val := by decide +kernel
  have cover : ∀ i : Site, 36 ≤ i.val → i ∈ nativeSites false ∨ i ∈ nativeSites true := by
    decide +kernel
  constructor
  · intro h i hi
    have ha := paletteRank_injective s.property t.property false (congrArg Prod.fst h)
    have hb := paletteRank_injective s.property t.property true (congrArg Prod.snd h)
    exact (cover i hi).elim (ha i) (hb i)
  · intro h
    exact Prod.ext
      (paletteRank_eq s.property t.property false (fun i hi => h i (inside false i hi)))
      (paletteRank_eq s.property t.property true (fun i hi => h i (inside true i hi)))

/-- Every balanced named pair occurs on a legal state. -/
theorem pairRank_onto (k : Fin 369600 × Fin 369600) :
    ∃ s : Position, pairRank s = k := by
  obtain ⟨s,_,h⟩ := Fto.Lower.ExitMenu.Palettes.realize origin k
  have ha : paletteRank s.val s.property false = k.1 := congrArg Prod.fst h
  have hb : paletteRank s.val s.property true = k.2 := congrArg (fun p => p.2.1) h
  exact ⟨s,Prod.ext ha hb⟩

/-- A physical bijection for every legal named center pair. -/
theorem exact_fiber (t : Position) :
    ∃ f : Index → Fiber t, Function.Injective f ∧ ∀ s, ∃ i, f i = s := by
  let f : Index → Fiber t := fun i =>
    ⟨paint t (enumeration i).val,paint_center t _⟩
  refine ⟨f,?_,?_⟩
  · intro i j h
    have base : ∀ k : Site, k.val < 36 →
        (enumeration i).val.val k = (enumeration j).val.val k := by
      intro k hk
      exact (paint_base t _ k hk).symm.trans
        ((congrArg (fun u : Fiber t => u.val.val k) h).trans (paint_base t _ k hk))
    apply enumeration_injective
    apply Subtype.ext
    exact ext_parts _ _ base
      (fun k hk => ((enumeration i).property k hk).trans
        ((enumeration j).property k hk).symm)
  · intro s
    let u := paint origin s.val
    have uf : fixed u.val := paint_center origin s.val
    obtain ⟨i,hi⟩ := enumeration_onto ⟨u,uf⟩
    refine ⟨i,Subtype.ext ?_⟩
    apply ext_parts
    · intro k hk
      exact (paint_base t _ k hk).trans
        ((congrArg (fun p : CenterPosition => p.val.val k) hi).trans
          (paint_base origin s.val k hk))
    · intro k hk
      exact (paint_center t _ k hk).trans (s.property k hk).symm

/-- The same route criterion is valid in every legal named center fiber. -/
theorem coverage_iff (t : Position) (n : Nat) :
    (∀ s : State, legal s → centers s t.val → within s n) ↔
      ∀ i : Index, within ((Classical.choose (exact_fiber t)) i).val.val n := by
  let f := Classical.choose (exact_fiber t)
  have onto := (Classical.choose_spec (exact_fiber t)).2
  constructor
  · intro h i
    exact h _ (f i).val.property (f i).property
  · intro h s hs hc
    obtain ⟨i,hi⟩ := onto ⟨⟨s,hs⟩,hc⟩
    have q := h i
    rw [hi] at q
    exact q

#print axioms pairRank_eq
#print axioms pairRank_onto
#print axioms exact_fiber
#print axioms coverage_iff
end
end Fto.Construct23.CenterFiberGeneral
