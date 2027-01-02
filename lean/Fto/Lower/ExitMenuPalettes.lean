import Fto.Lower.ExitMenuFibre
import Fto.Lower.VisibleCentreSwap

namespace Fto.Lower.ExitMenu.Palettes
open LegalCentrePalettes LegalCoordinates VisibleCentreSwap
open Fto.Lower.ExitMenu.Fibre

theorem assign (xs : List Site) (ys : List Nat) (nd : xs.Nodup)
    (len : xs.length = ys.length) : ∃ f : State, xs.map f = ys := by
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => exact ⟨solved,rfl⟩
    | cons => simp at len
  | cons x xs ih =>
    cases ys with
    | nil => simp at len
    | cons y ys =>
      obtain ⟨fresh,tail⟩ := List.nodup_cons.mp nd
      obtain ⟨f,h⟩ := ih ys tail (by simpa using len)
      let g : State := fun i => if i = x then y else f i
      have same : xs.map g = xs.map f := by
        apply List.map_congr_left
        intro i hi
        have ne : i ≠ x := by intro e; exact fresh (e ▸ hi)
        simp [g,ne]
      exact ⟨g,by rw [List.map_cons,same,h]; simp [g]⟩

theorem paint (b : Bool) (n : Fin 369600) :
    ∃ t : State, ((nativeSites b).map t).Perm ((nativeSites b).map solved) ∧
      (nativeSites b).map (fun i => colourIndex b (t i)) = BalancedIndex.decode n := by
  have h := BalancedIndex.decode_balanced n
  have hs := native_balanced (s:=solved) ⟨[],rfl⟩ b
  have perm := List.perm_iff_count.mpr (fun x => (h.2 x).trans (hs.2 x).symm)
  have len : ∀ a, (nativeSites a).length = 12 := by decide +kernel
  obtain ⟨t,ht⟩ := assign (nativeSites b) ((BalancedIndex.decode n).map (colourValue b))
    (nodup b) (by rw [len,List.length_map,h.1])
  refine ⟨t,?_,?_⟩
  · rw [ht]
    have p := perm.map (colourValue b)
    rw [List.map_map] at p
    exact p.trans (List.Perm.of_eq (List.map_congr_left
      (native_value (s:=solved) ⟨[],rfl⟩ b)))
  · have rev : ∀ a x, colourIndex a (colourValue a x) = x := by decide +kernel
    change ((nativeSites b).map (colourIndex b ∘ t)) = _
    rw [← List.map_map,ht,List.map_map]
    simp [Function.comp_def,rev]

theorem place (s : Position) (b : Bool) (n : Fin 369600) :
    ∃ t : Position, paletteRank t.val t.property b = n ∧
      ∀ i, i ∉ nativeSites b → t.val i = s.val i := by
  obtain ⟨target,p,eq⟩ := paint b n
  obtain ⟨w,_,inside,outside⟩ := palette _ target s.property p
  refine ⟨⟨_,legal_run s.property w⟩,?_,outside⟩
  apply BalancedIndex.decode_injective
  unfold paletteRank
  rw [BalancedIndex.decode_encode,← eq]
  exact List.map_congr_left (fun i hi => congrArg (colourIndex b) (inside i hi))

theorem corner_eq (s t : Position)
    (eq : ∀ i : Site, i.val < 24 → s.val i = t.val i) :
    cornerRank s.val s.property = cornerRank t.val t.property := by
  have same : (fun k => Fto.Fibre.sameCorners s.val (Fto.Fibre.corner k)) =
      (fun k => Fto.Fibre.sameCorners t.val (Fto.Fibre.corner k)) := by
    funext k
    exact propext ⟨fun h i hi => (eq i hi).symm.trans (h i hi),
      fun h i hi => (eq i hi).trans (h i hi)⟩
  unfold cornerRank
  exact (show ∀ (p q : Fin 11520 → Prop) (hp : ∃ i, p i) (hq : ∃ i, q i),
    p = q → Classical.choose hp = Classical.choose hq from
      fun p q hp hq e => by subst q; rfl) _ _ _ _ same

abbrev Pair := Fin 369600 × Fin 369600

theorem realize (s : Position) (k : Pair) :
    ∃ t : Position, (∀ i : Site, i.val < 36 → t.val i = s.val i) ∧
      key t = (k.1,k.2,cornerRank s.val s.property) := by
  obtain ⟨a,ha,oa⟩ := place s false k.1
  obtain ⟨t,ht,ot⟩ := place a true k.2
  have separate : ∀ i ∈ nativeSites false, i ∉ nativeSites true := by decide +kernel
  have outside : ∀ b (i : Site), i.val < 36 → i ∉ nativeSites b := by decide +kernel
  have eq : ∀ i : Site, i.val < 36 → t.val i = s.val i :=
    fun i hi => (ot i (outside true i hi)).trans (oa i (outside false i hi))
  have first := paletteRank_eq t.property a.property false (fun i hi => ot i (separate i hi))
  exact ⟨t,eq,Prod.ext (first.trans ha)
    (Prod.ext ht (corner_eq t s (fun i hi => eq i (by omega))))⟩

theorem independent (s : Position) :
    ∃ f : Pair → Position, Function.Injective f ∧
      ∀ k, ∀ i : Site, i.val < 36 → (f k).val i = s.val i := by
  let f := fun k => Classical.choose (realize s k)
  refine ⟨f,?_,fun k => (Classical.choose_spec (realize s k)).1⟩
  intro k l h
  have e := (Classical.choose_spec (realize s k)).2.symm.trans
    ((congrArg key h).trans (Classical.choose_spec (realize s l)).2)
  simp only [Prod.mk.injEq] at e
  exact Prod.ext e.1 e.2.1

theorem exact_size : 369600 * 369600 = 136604160000 := by decide +kernel

def CornerSupply := ∀ j : Fin 11520, ∃ s : Position,
    Here s.val ∧ cornerRank s.val s.property = j

theorem reduce (supply : CornerSupply) : Realized := by
  rintro ⟨a,b,j⟩
  obtain ⟨s,here,rfl⟩ := supply j
  obtain ⟨t,eq,k⟩ := realize s (a,b)
  refine ⟨t,?_,k⟩
  unfold Here at *
  rw [← here]
  funext i
  exact eq (LegalEdges.site i) (by unfold LegalEdges.site; simp; omega)

#print axioms independent
#print axioms reduce

def SameBase (s t : Position) := ∀ i : Site, i.val < 36 → t.val i = s.val i

def ranks (t : Position) : Pair :=
  (paletteRank t.val t.property false,paletteRank t.val t.property true)

theorem bijection (s : Position) :
    Function.Injective (fun t : { x : Position // SameBase s x } => ranks t.val) ∧
    ∀ k : Pair, ∃ t : { x : Position // SameBase s x }, ranks t.val = k := by
  constructor
  · intro x y he
    have same : ∀ b, paletteRank x.val.val x.val.property b =
        paletteRank y.val.val y.val.property b := by
      intro b; cases b
      · exact congrArg Prod.fst he
      · exact congrArg Prod.snd he
    have zones : ∀ i : Site, i.val < 36 ∨ i ∈ nativeSites false ∨ i ∈ nativeSites true := by
      decide +kernel
    apply Subtype.ext
    apply Subtype.ext
    funext i
    rcases zones i with h | h | h
    · exact (x.property i h).trans (y.property i h).symm
    · exact paletteRank_injective _ _ false (same false) i h
    · exact paletteRank_injective _ _ true (same true) i h
  · intro k
    obtain ⟨t,eq,h⟩ := realize s k
    refine ⟨⟨t,eq⟩,?_⟩
    have e := congrArg (fun v : Key => (v.1,v.2.1)) h
    exact e

#print axioms bijection
end Fto.Lower.ExitMenu.Palettes
