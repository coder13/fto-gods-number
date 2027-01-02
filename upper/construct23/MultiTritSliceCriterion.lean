import MultiTritSymmetry

/-! A sufficient whole-slice criterion for transported complete corner families.
    The finite supply premise is intentionally unproved. -/
namespace Fto.Construct23.MultiTritSliceCriterion
open Fto Fto.Fibre Fto.Lower.LegalCoordinates Fto.Lower.LegalCentrePalettes
open Fto.Lower
open Fto.Construct23.NamedSlicePortfolio Fto.Construct23.WholeSliceCornerBank
open Fto.Construct23.Guard221Symmetry
open Fto.Construct23.MultiTritSymmetry

noncomputable def placed (g : Symmetry.Index) (i : Family) (c : Shell.Index) : State :=
  Symmetry.act g (family i c)

theorem placed_spec (g : Symmetry.Index) (i : Family) (c : Shell.Index) :
    legal (placed g i c) ∧ within (placed g i c) 23 :=
  transported_spec (fun _ : Unit => (g,i)) ((),c)

theorem placed_injective (g : Symmetry.Index) (i : Family) :
    Function.Injective (placed g i) := by
  intro c d h
  have hh : transported (fun _ : Unit => (g,i)) ((),c) =
      transported (fun _ : Unit => (g,i)) ((),d) := h
  exact congrArg Prod.snd
    (transported_inj (fun _ : Unit => (g,i))
      (fun _ _ _ => Subsingleton.elim _ _) hh)

/-- It is enough to find, for each legal canonical base, one placed
    family whose entire corner orbit fixes that base. The existing corner
    rank theorem then fills every legal corner on that base. -/
theorem whole_slice {p : Slice} {t : Position} (ht : sliceMatch p t.val)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (g : Symmetry.Index) (i : Family),
        ∀ c, sameBase (placed g i c) (bodyAt (fiber p t q) e)) :
    ∀ s, legal s → sliceMatch p s → within s 23 := by
  apply whole_slice_from_arrivals ht 23
  intro q e
  obtain ⟨g,i,hbase⟩ := supply q e
  refine ⟨placed g i, fun _ => [], fun _ => 23,
    fun c => (placed_spec g i c).1, fun c => (placed_spec g i c).2,
    hbase, ?_, ?_⟩
  · intro c d hc
    apply placed_injective g i
    funext j
    by_cases hj : j.val < 24
    · exact hc j hj
    · exact (hbase c j (by omega)).trans (hbase d j (by omega)).symm
  · intro c
    exact Nat.le_refl _

private noncomputable def edgeRep : Fin 239500800 → Position :=
  Classical.choose (EdgeLadder.stage0 (⟨solved,⟨[],rfl⟩⟩ : Position))

private theorem edgeRep_inj :
    Function.Injective (fun e => LegalEdges.row (edgeRep e).val) :=
  (Classical.choose_spec
    (EdgeLadder.stage0 (⟨solved,⟨[],rfl⟩⟩ : Position))).1

private theorem body_edge (t : Position) (e : Fin 239500800) :
    LegalEdges.row (bodyAt t e) = LegalEdges.row (edgeRep e).val := by
  funext j
  have h := (Classical.choose_spec (ExitMenu.Palettes.realize (edgeRep e)
    (paletteRank t.val t.property false, paletteRank t.val t.property true))).1
  exact h (LegalEdges.site j) (by change 24 + j.val < 36; have := j.isLt; omega)

private theorem small_inj {n m : Nat} (f : Fin n → Fin m)
    (hf : Function.Injective f) : n ≤ m := by
  have hd : ((List.finRange n).map f).Nodup := by
    apply List.pairwise_map.mpr
    exact (List.nodup_finRange n).imp (fun h e => h (hf e))
  have h := hd.length_le_of_subset
    (show (List.finRange n).map f ⊆ List.finRange m from
      fun x _ => List.mem_finRange x)
  simpa only [List.length_map, List.length_finRange] using h

private def familyCode : Family → Nat
  | .inl i => i.val
  | .inr i => 96 + i.val

private theorem familyCode_lt (i : Family) : familyCode i < 177 := by
  cases i with
  | inl i => exact Nat.lt_trans i.isLt (by decide)
  | inr i => have := i.isLt; change 96 + i.val < 177; omega

private theorem familyCode_inj : Function.Injective familyCode := by
  intro i j h
  cases i <;> cases j
  · exact congrArg Sum.inl (Fin.ext h)
  · rename_i i j
    have := i.isLt
    change i.val = 96 + j.val at h
    omega
  · rename_i i j
    have := j.isLt
    change 96 + i.val = j.val at h
    omega
  · apply congrArg Sum.inr
    apply Fin.ext
    change 96 + _ = 96 + _ at h
    omega

private def routeCode (g : Symmetry.Index) (i : Family) : Fin 101952 :=
  ⟨(g.1.val * 48 + g.2.val) * 177 + familyCode i, by
    have := g.1.isLt
    have := g.2.isLt
    have := familyCode_lt i
    omega⟩

private theorem routeCode_inj {g h : Symmetry.Index} {i j : Family}
    (he : routeCode g i = routeCode h j) : g = h ∧ i = j := by
  have hv := congrArg Fin.val he
  change (g.1.val * 48 + g.2.val) * 177 + familyCode i =
    (h.1.val * 48 + h.2.val) * 177 + familyCode j at hv
  have := familyCode_lt i
  have := familyCode_lt j
  have := g.2.isLt
  have := h.2.isLt
  have hi : familyCode i = familyCode j := by omega
  have hg : g = h := by
    apply Prod.ext <;> apply Fin.ext <;> omega
  exact ⟨hg, familyCode_inj hi⟩

/-- The finite all-trit bank cannot supply every base of a named slice.
    This obstruction concerns this particular supply predicate only. -/
theorem supply_impossible (t : Position) :
    ¬ (∀ e : Fin 239500800, ∃ (g : Symmetry.Index) (i : Family),
      ∀ c, sameBase (placed g i c) (bodyAt t e)) := by
  classical
  intro h
  let g := fun e => Classical.choose (h e)
  let i := fun e => Classical.choose (Classical.choose_spec (h e))
  have hi (e) : ∀ c, sameBase (placed (g e) (i e) c) (bodyAt t e) :=
    Classical.choose_spec (Classical.choose_spec (h e))
  let f := fun e => routeCode (g e) (i e)
  have hf : Function.Injective f := by
    intro e d hed
    obtain ⟨hg,hh⟩ := routeCode_inj hed
    apply edgeRep_inj
    change LegalEdges.row (edgeRep e).val = LegalEdges.row (edgeRep d).val
    rw [← body_edge t e, ← body_edge t d]
    funext j
    have he := hi e 0 (LegalEdges.site j) (by
      change 24 ≤ 24 + j.val
      omega)
    have hd := hi d 0 (LegalEdges.site j) (by
      change 24 ≤ 24 + j.val
      omega)
    rw [hg, hh] at he
    exact he.symm.trans hd
  have := small_inj f hf
  omega

#print axioms placed_injective
#print axioms whole_slice
#print axioms supply_impossible
end Fto.Construct23.MultiTritSliceCriterion
