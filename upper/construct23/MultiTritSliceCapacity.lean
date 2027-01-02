import MultiTritCapacity

/-! Link the tuple bound to a real, legal named slice. No large list is
    evaluated: the lists below serve only as finite counting witnesses. -/
namespace Fto.Construct23.MultiTritSliceCapacity
open Fto Fto.Fibre Fto.Lower Fto.Lower.LegalCoordinates
open Fto.Construct23.Guard221Symmetry Fto.Construct23.NamedSlicePortfolio
open Fto.Construct23.MultiTritCapacity

noncomputable section

private def origin : Position := ⟨solved,⟨[],rfl⟩⟩

private def corners : Fin 11520 → Position :=
  Classical.choose (Fto.Lower.CornerLadder.stage0 origin)

private theorem corners_inj : Function.Injective corners :=
  (Classical.choose_spec (Fto.Lower.CornerLadder.stage0 origin)).1

private theorem corners_base (i : Fin 11520) : sameBase (corners i).val solved :=
  (Classical.choose_spec (Fto.Lower.CornerLadder.stage0 origin)).2.1 i

abbrev Coordinates := (Fin 369600 × Fin 239500800) × Fin 11520

def target (p : Slice) (t : Position) (x : Coordinates) : State :=
  join (bodyAt (fiber p t x.1.1) x.1.2) (corners x.2).val

theorem target_spec (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    (x : Coordinates) : legal (target p t x) ∧ sliceMatch p (target p t x) := by
  let c := corners x.2
  let r := cornerRank c.val c.property
  have he : target p t x = join (bodyAt (fiber p t x.1.1) x.1.2) (corner r) := by
    funext j
    by_cases hj : j.val < 24
    · exact (show (corners x.2).val j = corner r j from
        cornerRank_spec c.val c.property j hj)
        |> (fun h => by simpa only [target, join, hj, ↓reduceIte] using h)
    · simp only [target, join, hj, ↓reduceIte]
  rw [he]
  exact canonical_join p t ht _ _ _

theorem target_inj (p : Slice) (t : Position) : Function.Injective (target p t) := by
  rintro ⟨⟨q,e⟩,c⟩ ⟨⟨r,f⟩,d⟩ h
  have hb : sameBase (bodyAt (fiber p t q) e) (bodyAt (fiber p t r) f) := by
    intro j hj
    have he := congrFun h j
    simpa only [target, join, show ¬ j.val < 24 by omega, ↓reduceIte] using he
  obtain ⟨hq,he⟩ := base_coordinates p t q r e f hb
  subst r
  subst f
  have hc : c = d := by
    apply corners_inj
    apply Subtype.ext
    funext j
    by_cases hj : j.val < 24
    · have he := congrFun h j
      simpa only [target, join, hj, ↓reduceIte] using he
    · exact (corners_base c j (by omega)).trans (corners_base d j (by omega)).symm
  subst d
  rfl

private def cross {α β : Type} (l : List α) (r : List β) : List (α × β) :=
  l.flatMap fun a => r.map fun b => (a,b)

private theorem cross_length {α β : Type} (l : List α) (r : List β) :
    (cross l r).length = l.length * r.length := by
  induction l with
  | nil => simp [cross]
  | cons a l ih =>
    change ((r.map fun b => (a,b)) ++ cross l r).length = (l.length+1)*r.length
    rw [List.length_append, List.length_map, ih, Nat.succ_mul]
    omega

private theorem cross_mem {α β : Type} {a : α} {b : β}
    {l : List α} {r : List β} : (a,b) ∈ cross l r ↔ a ∈ l ∧ b ∈ r := by
  constructor
  · intro h
    obtain ⟨x,hx,hy⟩ := List.mem_flatMap.mp h
    obtain ⟨y,hy,he⟩ := List.mem_map.mp hy
    cases he
    exact ⟨hx,hy⟩
  · rintro ⟨ha,hb⟩
    exact List.mem_flatMap.mpr ⟨a,ha,List.mem_map.mpr ⟨b,hb,rfl⟩⟩

private theorem cross_nodup {α β : Type} {l : List α} {r : List β}
    (hl : l.Nodup) (hr : r.Nodup) : (cross l r).Nodup := by
  induction l with
  | nil => simp [cross]
  | cons a l ih =>
    have ha : ((r.map fun b => (a,b))).Nodup := by
      apply List.pairwise_map.mpr
      exact hr.imp (fun h he => h (congrArg Prod.snd he))
    change ((r.map fun b => (a,b)) ++ cross l r).Nodup
    apply List.nodup_append.mpr
    refine ⟨ha, ih (List.nodup_cons.mp hl).2, ?_⟩
    intro x hx y hy he
    obtain ⟨b,_,hb⟩ := List.mem_map.mp hx
    subst x
    subst y
    have h := (cross_mem.mp hy).1
    exact (List.nodup_cons.mp hl).1 h

private def indices : List Coordinates :=
  cross (cross (List.finRange 369600) (List.finRange 239500800))
    (List.finRange 11520)

private theorem indices_length : indices.length = 1019744590233600000 := by
  simp only [indices, cross_length, List.length_finRange]

private theorem indices_nodup : indices.Nodup :=
  cross_nodup (cross_nodup (List.nodup_finRange _) (List.nodup_finRange _))
    (List.nodup_finRange _)

/-- Even with all affordable exits and all paired frames, this fixed
    priced catalogue cannot cover every legal state of a named slice. -/
theorem not_whole_slice (p : Slice) (t : Position) (ht : sliceMatch p t.val) :
    ¬ (∀ s, legal s → sliceMatch p s → s ∈ bank) := by
  classical
  intro h
  have hn : (indices.map (target p t)).Nodup :=
    List.pairwise_map.mpr (indices_nodup.imp (fun h e => h (target_inj p t e)))
  have hs : indices.map (target p t) ⊆ bank := by
    intro s hs
    obtain ⟨x,_,rfl⟩ := List.mem_map.mp hs
    exact h _ (target_spec p t ht x).1 (target_spec p t ht x).2
  have hh := hn.length_le_of_subset hs
  rw [List.length_map, indices_length, bank_length, slots_exact] at hh
  omega

#print axioms target_spec
#print axioms target_inj
#print axioms not_whole_slice
end
end Fto.Construct23.MultiTritSliceCapacity
