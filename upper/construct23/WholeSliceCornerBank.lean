import NamedSlicePortfolio
import PhysicalTipPairs
import CornerTransport
import SymmetryInverse
import CornerBankCapacity

/-! A whole-slice criterion using one reusable corner-action catalogue.
    The catalogue and base supply are explicit premises. -/
namespace Fto.Construct23.WholeSliceCornerBank
open Fto Fto.Fibre Fto.Lower.LegalCoordinates
open Fto.Lower.LegalCentrePalettes Fto.Construct23.Guard221Symmetry
open Fto.Construct23.NamedSlicePortfolio Fto.Construct23.PhysicalTipPairs
open Fto.Construct23.MixedCornerBank

noncomputable section

private theorem fin_onto {n : Nat} (f : Fin n → Fin n)
    (hi : Function.Injective f) : Function.Surjective f := by
  classical
  intro y
  by_cases h : ∃ x, f x = y
  · exact h
  · have hd : ((List.finRange n).map f).Nodup := by
      apply List.pairwise_map.mpr
      exact (List.nodup_finRange n).imp (fun h e => h (hi e))
    have hy : y ∉ (List.finRange n).map f := by
      intro hy
      obtain ⟨x,_,hx⟩ := List.mem_map.mp hy
      exact h ⟨x,hx⟩
    have hh := (List.nodup_cons.mpr ⟨hy,hd⟩).length_le_of_subset
      (show y :: (List.finRange n).map f ⊆ List.finRange n from
        fun x _ => List.mem_finRange x)
    simp only [List.length_cons, List.length_map, List.length_finRange] at hh
    omega

private theorem ext_parts {s t : State}
    (hc : sameCorners s t) (hb : sameBase s t) : s = t := by
  funext i
  by_cases h : i.val < 24
  · exact hc i h
  · exact hb i (by omega)

/-- One corner catalogue works on any legal base it preserves. The
    separation check is performed on solved corners once. Surjectivity on
    the 11,520 legal corner ranks follows from finite injectivity. -/
theorem whole_base (b : State) (hb : legal b)
    (words : Fin 11520 → List Move)
    (sep : ∀ i j, sameCorners (run solved (words i))
      (run solved (words j)) → i = j)
    (fixBase : ∀ i, sameBase (run b (words i)) b)
    (d k : Nat) (baseCost : within b d)
    (cost : ∀ i, (words i).length + d ≤ k) :
    ∀ s, legal s → sameBase s b → within s k := by
  classical
  have hl (i) : legal (run b (words i)) := legal_run hb _
  let rank := fun i => cornerRank _ (hl i)
  have inj : Function.Injective rank := by
    intro i j hij
    have hc : sameCorners (run b (words i)) (run b (words j)) := by
      intro p hp
      have a := cornerRank_spec _ (hl i) p hp
      have c := cornerRank_spec _ (hl j) p hp
      change cornerRank _ _ = cornerRank _ _ at hij
      rw [hij] at a
      exact a.trans c.symm
    have hbase : sameBase (run b (words i)) (run b (words j)) :=
      fun p hp => (fixBase i p hp).trans (fixBase j p hp).symm
    exact right_from_solved b hb words sep (ext_parts hc hbase)
  intro s hs hbase
  obtain ⟨i,hi⟩ := fin_onto rank inj (cornerRank s hs)
  have hc : sameCorners s (run b (words i)) := by
    intro p hp
    have a := cornerRank_spec s hs p hp
    have c := cornerRank_spec _ (hl i) p hp
    change cornerRank _ _ = _ at hi
    rw [hi] at c
    exact a.trans c.symm
  have he := ext_parts hc (fun p hp => (hbase p hp).trans (fixBase i p hp).symm)
  rw [he]
  exact weaken (covered baseCost (words i)) (cost i)

/-- A single reusable catalogue can certify an entire named slice if
    every physical base has an affordable legal anchor and preserves the
    catalogue. No free-corner assumption is imposed on arbitrary states. -/
theorem whole_slice {p : Slice} {t : Position} (ht : sliceMatch p t.val)
    (words : Fin 11520 → List Move)
    (sep : ∀ i j, sameCorners (run solved (words i))
      (run solved (words j)) → i = j)
    (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ b : State, ∃ d : Nat, legal b ∧
        sameBase b (bodyAt (fiber p t q) e) ∧ within b d ∧
        (∀ i, sameBase (run b (words i)) b) ∧
        (∀ i, (words i).length + d ≤ k)) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  intro s hs hp
  obtain ⟨q,e,i,hi⟩ := canonical_cover p t ht s hs hp
  obtain ⟨b,d,hb,hbase,hd,hfix,hcost⟩ := supply q e
  apply whole_base b hb words sep hfix d k hd hcost s hs
  intro j hj
  have he := congrFun hi j
  simp only [join, show ¬ j.val < 24 by omega, ↓reduceIte] at he
  exact he.symm.trans (hbase j hj).symm

/-- More flexible than a single fixed-base corner bank: each arrival may
    have a different priced anchor and a different physical word. The
    endpoints must have the desired base and distinct corner projections.
    No uncharged change of base or symmetry is allowed. -/
theorem whole_base_from_arrivals (b : State)
    (anchor : Fin 11520 → State) (word : Fin 11520 → List Move)
    (price : Fin 11520 → Nat)
    (legalAnchor : ∀ y, legal (anchor y))
    (solvedAnchor : ∀ y, within (anchor y) (price y))
    (same : ∀ y, sameBase (run (anchor y) (word y)) b)
    (separate : ∀ x y, sameCorners (run (anchor x) (word x))
      (run (anchor y) (word y)) → x = y)
    (k : Nat) (cost : ∀ y, (word y).length + price y ≤ k) :
    ∀ s, legal s → sameBase s b → within s k := by
  classical
  have hl (y) : legal (run (anchor y) (word y)) := legal_run (legalAnchor y) _
  let rank := fun i => cornerRank _ (hl i)
  have inj : Function.Injective rank := by
    intro i j hij
    apply separate
    intro p hp
    have a := cornerRank_spec _ (hl i) p hp
    have c := cornerRank_spec _ (hl j) p hp
    change cornerRank _ _ = cornerRank _ _ at hij
    rw [hij] at a
    exact a.trans c.symm
  intro s hs hb
  obtain ⟨i,hi⟩ := fin_onto rank inj (cornerRank s hs)
  have hc : sameCorners s (run (anchor i) (word i)) := by
    intro p hp
    have a := cornerRank_spec s hs p hp
    have c := cornerRank_spec _ (hl i) p hp
    change cornerRank _ _ = _ at hi
    rw [hi] at c
    exact a.trans c.symm
  have he := ext_parts hc (fun p hp => (hb p hp).trans (same i p hp).symm)
  rw [he]
  exact weaken (covered (solvedAnchor _) _) (cost _)

/-- The same criterion on every canonical physical base suffices for the
    entire named slice. The supply may vary with both palette and edge. -/
theorem whole_slice_from_arrivals {p : Slice} {t : Position}
    (ht : sliceMatch p t.val) (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (anchor : Fin 11520 → State) (word : Fin 11520 → List Move)
          (price : Fin 11520 → Nat),
        (∀ y, legal (anchor y)) ∧ (∀ y, within (anchor y) (price y)) ∧
        (∀ y, sameBase (run (anchor y) (word y)) (bodyAt (fiber p t q) e)) ∧
        (∀ x y, sameCorners (run (anchor x) (word x))
          (run (anchor y) (word y)) → x = y) ∧
        (∀ y, (word y).length + price y ≤ k)) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  intro s hs hp
  obtain ⟨q,e,i,hi⟩ := canonical_cover p t ht s hs hp
  obtain ⟨anchor,word,price,ha,hp',hb,hd,hc⟩ := supply q e
  apply whole_base_from_arrivals (bodyAt (fiber p t q) e) anchor word price
    ha hp' hb hd k hc s hs
  intro j hj
  have he := congrFun hi j
  simp only [join, show ¬ j.val < 24 by omega, ↓reduceIte] at he
  exact he.symm

private theorem legal_bounded {s : State} (hs : legal s) : ∀ i, s i < 60 := by
  obtain ⟨w,hw⟩ := hs
  rw [← hw]
  suffices ∀ w : List Move, ∀ t : State, (∀ i, t i < 60) →
      ∀ i, run t w i < 60 from this w solved
        (by decide +kernel : ∀ i : Site, solved i < 60)
  intro v
  induction v with
  | nil => exact fun t ht => ht
  | cons m v ih => exact fun t ht => ih (step t m) (fun i => ht (src m i))

/-- Inverse paired transport is free on legal physical states. -/
theorem paired_within {s : State} (hs : legal s) (g : Symmetry.Index)
    {k : Nat} (hw : within s k) : within (Symmetry.act g s) k := by
  have h := Fto.Construct23.SymmetryLegalTransfer.paired_transfer hs g k
  have ht := (Fto.Construct23.SymmetryLegalTransfer.paired_transfer h.1
    (Fto.Construct23.SymmetryInverse.inverseIndex g) k).2
  have he := Fto.Construct23.SymmetryInverse.undo_action g s (legal_bounded hs)
  rw [he] at ht
  exact ht hw

/-- Supply may use a different paired frame at each arrival. Physical
    base alignment and corner separation are tested *after* transport. -/
theorem whole_base_from_paired (b : State)
    (anchor : Fin 11520 → State) (word : Fin 11520 → List Move)
    (frame : Fin 11520 → Symmetry.Index) (price : Fin 11520 → Nat)
    (ha : ∀ i, legal (anchor i))
    (hw : ∀ i, within (anchor i) (price i))
    (hb : ∀ i, sameBase (Symmetry.act (frame i) (run (anchor i) (word i))) b)
    (sep : ∀ i j,
      sameCorners (Symmetry.act (frame i) (run (anchor i) (word i)))
        (Symmetry.act (frame j) (run (anchor j) (word j))) → i = j)
    (k : Nat) (cost : ∀ i, (word i).length + price i ≤ k) :
    ∀ s, legal s → sameBase s b → within s k := by
  classical
  let out := fun i => Symmetry.act (frame i) (run (anchor i) (word i))
  have hl (i) : legal (out i) :=
    (Fto.Construct23.SymmetryLegalTransfer.paired_transfer
      (legal_run (ha i) _) (frame i) k).1
  have hc (i) : within (out i) k :=
    paired_within (legal_run (ha i) _) (frame i)
      (weaken (covered (hw i) (word i)) (cost i))
  let rank := fun i => cornerRank _ (hl i)
  have inj : Function.Injective rank := by
    intro i j hij
    apply sep
    intro p hp
    have a := cornerRank_spec _ (hl i) p hp
    have c := cornerRank_spec _ (hl j) p hp
    change cornerRank _ _ = cornerRank _ _ at hij
    rw [hij] at a
    exact a.trans c.symm
  intro s hs hbase
  obtain ⟨i,hi⟩ := fin_onto rank inj (cornerRank s hs)
  have hcorner : sameCorners s (out i) := by
    intro p hp
    have a := cornerRank_spec s hs p hp
    have c := cornerRank_spec _ (hl i) p hp
    change cornerRank _ _ = _ at hi
    rw [hi] at c
    exact a.trans c.symm
  have he := ext_parts hcorner (fun p hp => (hbase p hp).trans (hb i p hp).symm)
  rw [he]
  exact hc i

/-- Whole-slice sufficient condition with individually transported arrivals. -/
theorem whole_slice_from_paired {p : Slice} {t : Position}
    (ht : sliceMatch p t.val) (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ (a : Fin 11520 → State) (w : Fin 11520 → List Move)
          (g : Fin 11520 → Symmetry.Index) (d : Fin 11520 → Nat),
        (∀ i, legal (a i)) ∧ (∀ i, within (a i) (d i)) ∧
        (∀ i, sameBase (Symmetry.act (g i) (run (a i) (w i)))
          (bodyAt (fiber p t q) e)) ∧
        (∀ i j, sameCorners (Symmetry.act (g i) (run (a i) (w i)))
          (Symmetry.act (g j) (run (a j) (w j))) → i = j) ∧
        (∀ i, (w i).length + d i ≤ k)) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  intro s hs hp
  obtain ⟨q,e,i,hi⟩ := canonical_cover p t ht s hs hp
  obtain ⟨a,w,g,d,ha,hd,hb,hc,hw⟩ := supply q e
  apply whole_base_from_paired (bodyAt (fiber p t q) e)
    a w g d ha hd hb hc k hw s hs
  intro j hj
  have he := congrFun hi j
  simp only [join, show ¬ j.val < 24 by omega, ↓reduceIte] at he
  exact he.symm

/-- A sitewise-fixed corner bank can be checked once, independently of
    every colored base. Only the priced anchor supply remains per base. -/
theorem whole_slice_fixed {p : Slice} {t : Position}
    (ht : sliceMatch p t.val) (words : Fin 11520 → List Move)
    (fixed : ∀ i, Fto.Construct23.MixedCornerBank.fixed (words i))
    (sep : ∀ i j, sameCorners (run solved (words i))
      (run solved (words j)) → i = j)
    (k : Nat)
    (supply : ∀ q : Fin 369600, ∀ e : Fin 239500800,
      ∃ b : State, ∃ d : Nat, legal b ∧
        sameBase b (bodyAt (fiber p t q) e) ∧ within b d ∧
        (∀ i, (words i).length + d ≤ k)) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  apply whole_slice ht words sep k
  intro q e
  obtain ⟨b,d,hb,he,hw,hc⟩ := supply q e
  exact ⟨b,d,hb,he,hw,fun i =>
    Fto.Construct23.MixedCornerBank.base_fixed b (words i) (fixed i),hc⟩

/-- A color guard on a base suffices even if the word permutes
    identically colored base sites. It transfers to every corner join. -/
theorem guarded_base {s b : State} (hb : sameBase s b) (w : List Move)
    (guard : Fto.Construct23.CornerTransport.preserves b w) :
    sameBase (run s w) b := by
  intro i hi
  have h := guard i hi
  rw [Fto.Construct23.MixedCornerBank.read_pull]
  exact (hb _ h.1).trans h.2

private theorem base_src : ∀ (m : Move) (i : Site), 24 ≤ i.val →
    24 ≤ (src m i).val := by
  decide +kernel

private theorem base_pull (w : List Move) (i : Site) (hi : 24 ≤ i.val) :
    24 ≤ (Fto.Construct23.MixedCornerBank.pull w i).val := by
  induction w generalizing i with
  | nil => exact hi
  | cons m w ih =>
    exact base_src m _ (ih i hi)

/-- The physical color guard is exact: its site-range condition holds
    for every move word. Checking the guard is equivalent to checking
    preservation of the actual base readings. -/
theorem guard_exact (b : State) (w : List Move) :
    Fto.Construct23.CornerTransport.preserves b w ↔ sameBase (run b w) b := by
  constructor
  · intro h
    exact guarded_base (fun _ _ => rfl) w h
  · intro h i hi
    refine ⟨base_pull w i hi, ?_⟩
    exact (Fto.Construct23.MixedCornerBank.read_pull b w i).symm.trans (h i hi)

/-- A concrete anchor per canonical base, with a color-preserving
    shared corner bank. The anchor uses corner index zero. Its
    solution and cost remain independent proof obligations. -/
theorem whole_slice_guarded {p : Slice} {t : Position}
    (ht : sliceMatch p t.val) (words : Fin 11520 → List Move)
    (sep : ∀ i j, sameCorners (run solved (words i))
      (run solved (words j)) → i = j)
    (k : Nat)
    (guard : ∀ q : Fin 369600, ∀ e : Fin 239500800, ∀ i,
      Fto.Construct23.CornerTransport.preserves (bodyAt (fiber p t q) e) (words i))
    (anchor : ∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ d,
      within (join (bodyAt (fiber p t q) e) (corner 0)) d ∧
      ∀ i, (words i).length + d ≤ k) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  apply whole_slice ht words sep k
  intro q e
  let b := join (bodyAt (fiber p t q) e) (corner 0)
  have hb : legal b := (canonical_join p t ht q e 0).1
  have he : sameBase b (bodyAt (fiber p t q) e) := by
    intro j hj
    simp only [b, join, show ¬ j.val < 24 by omega, ↓reduceIte]
  obtain ⟨d,hd,hc⟩ := anchor q e
  have hf (i) : sameBase (run b (words i)) b := by
    have h := guarded_base he (words i) (guard q e i)
    exact fun j hj => (h j hj).trans (he j hj).symm
  exact ⟨b,d,hb,he,hd,hf,hc⟩

/-- A reusable structural guard. A word fixes every unlabelled base
    site and may permute equally colored sites on the named side. -/
def uniformGuard (p : Slice) (w : List Move) : Prop :=
  ∀ i : Site, 24 ≤ i.val →
    Fto.Construct23.MixedCornerBank.pull w i = i ∨
      ∃ j l : Fin 12, i = Fto.Construct23.GuardSideCodec.slot p.side j ∧
        Fto.Construct23.MixedCornerBank.pull w i =
          Fto.Construct23.GuardSideCodec.slot p.side l ∧ p.colors l = p.colors j

theorem uniform_preserves {p : Slice} {s : State} (hs : sliceMatch p s)
    (w : List Move) (h : uniformGuard p w) :
    Fto.Construct23.CornerTransport.preserves s w := by
  have hr : ∀ b i, 24 ≤ (Fto.Construct23.GuardSideCodec.slot b i).val := by
    decide +kernel
  intro i hi
  rcases h i hi with he | ⟨j,l,hj,hl,hc⟩
  · rw [he]
    exact ⟨hi,rfl⟩
  · refine ⟨hl ▸ hr p.side l, ?_⟩
    rw [hl, hj, hs l, hs j, hc]

/-- The structural guard and corner separation can both be checked once
    per word for the entire named slice. Only the priced anchor supply
    varies with the canonical base. -/
theorem whole_slice_uniform {p : Slice} {t : Position}
    (ht : sliceMatch p t.val) (words : Fin 11520 → List Move)
    (sep : ∀ i j, sameCorners (run solved (words i))
      (run solved (words j)) → i = j)
    (guard : ∀ i, uniformGuard p (words i)) (k : Nat)
    (anchor : ∀ q : Fin 369600, ∀ e : Fin 239500800, ∃ d,
      within (join (bodyAt (fiber p t q) e) (corner 0)) d ∧
      ∀ i, (words i).length + d ≤ k) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  apply whole_slice ht words sep k
  intro q e
  let b := join (bodyAt (fiber p t q) e) (corner 0)
  have hb : legal b ∧ sliceMatch p b := canonical_join p t ht q e 0
  have he : sameBase b (bodyAt (fiber p t q) e) := by
    intro j hj
    simp only [b, join, show ¬ j.val < 24 by omega, ↓reduceIte]
  obtain ⟨d,hd,hc⟩ := anchor q e
  have hf (i) : sameBase (run b (words i)) b := by
    have h := guarded_base (fun _ _ => rfl : sameBase b b) (words i)
      (uniform_preserves hb.2 (words i) (guard i))
    exact h
  exact ⟨b,d,hb.1,he,hd,hf,hc⟩

/-- Any shared catalogue supplying the separated corner words must
    contain at least 11,520 entries. This is a necessary condition on
    this particular interface, independent of the anchor supply. -/
theorem shared_bank_minimum (bank : List (List Move))
    (words : Fin 11520 → List Move)
    (members : ∀ i, words i ∈ bank)
    (sep : ∀ i j, sameCorners (run solved (words i))
      (run solved (words j)) → i = j) : 11520 ≤ bank.length := by
  classical
  by_cases h : 11520 ≤ bank.length
  · exact h
  · exact False.elim (Fto.Construct23.CornerBankCapacity.no_separated_bank bank
      (fun w => run solved w) words members
      (fun i j hij => sep i j (fun a _ => congrFun hij a)) (by omega))

#print axioms uniform_preserves
#print axioms whole_slice_uniform
#print axioms guard_exact
#print axioms guarded_base
#print axioms whole_slice_guarded
#print axioms whole_slice_fixed
#print axioms paired_within
#print axioms whole_base_from_paired
#print axioms whole_slice_from_paired
#print axioms whole_base
#print axioms whole_slice
#print axioms whole_base_from_arrivals
#print axioms whole_slice_from_arrivals
end
end Fto.Construct23.WholeSliceCornerBank

#print axioms Fto.Construct23.WholeSliceCornerBank.shared_bank_minimum
