import ChargedTripleSlide

/-! Price-minimal labelled-action representatives for raw triples.
    This gives a complete mathematical catalogue predicate. The finite
    native catalogue must still be shown to implement that predicate. -/
namespace Fto.Construct23.MinimalTripleCatalogue
open Fto Fto.Construct23.ChargedTripleSlide
open Fto.Construct23.B03SegmentSupply Fto.Construct23.PhysicalRunDecomposition
open Fto.Construct23.ShortRunGenerator Fto.Construct23.MultiRunRecognition
set_option maxRecDepth 2000
set_option maxHeartbeats 1000000

/-- Minimal outer price with the middle word and the two board labels
    fixed. Only proper triples in the raw budget are considered. -/
def minimal (a b c : Segment) : Prop :=
  proper [a,b,c] ∧ b.2.length ≤ 2 ∧ a.2.length + c.2.length ≤ 5 ∧
    ∀ x z : List Move, proper [(a.1,x),b,(c.1,z)] →
      x.length + z.length ≤ 5 →
      same (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2) →
      a.2.length + c.2.length ≤ x.length + z.length

private theorem least {P : Nat → Prop} (h : ∃ n, P n) :
    ∃ n, P n ∧ ∀ m, P m → n ≤ m := by
  classical
  have aux (n : Nat) (hn : P n) : ∃ m, P m ∧ ∀ k, P k → m ≤ k := by
    induction n using Nat.strongRecOn with
    | ind n ih =>
      by_cases he : ∃ k, k < n ∧ P k
      · obtain ⟨k,hk,hp⟩ := he
        exact ih k hk hp
      · exact ⟨n,hn,fun k hk => by
          by_cases hnk : n ≤ k
          · exact hnk
          · exact False.elim (he ⟨k,by omega,hk⟩)⟩
  obtain ⟨n,hn⟩ := h
  exact aux n hn

/-- Construct a price-minimal representative preserving the entire
    labelled action, with the same middle and board labels. -/
theorem representative (a b c : Segment) (hp : proper [a,b,c])
    (hb : b.2.length ≤ 2) (hac : a.2.length + c.2.length ≤ 5) :
    ∃ x z : List Move, minimal (a.1,x) b (c.1,z) ∧
      x.length + z.length ≤ a.2.length + c.2.length ∧
      same (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2) := by
  classical
  let P : Nat → Prop := fun n => ∃ x z : List Move,
    proper [(a.1,x),b,(c.1,z)] ∧ x.length + z.length = n ∧
      same (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2)
  have hex : ∃ n, P n := by
    exact ⟨_,a.2,c.2,by simpa using hp,rfl,rfl⟩
  obtain ⟨n,⟨x,z,hp',heq,hsame⟩,hn⟩ := least hex
  have hle : n ≤ a.2.length + c.2.length :=
    hn _ ⟨a.2,c.2,by simpa using hp,rfl,rfl⟩
  have hle' : x.length + z.length ≤ a.2.length + c.2.length := by omega
  have hmin : minimal (a.1,x) b (c.1,z) := by
    refine ⟨hp',hb,by simpa using (show x.length + z.length ≤ 5 by omega),?_⟩
    intro x' z' hp'' _ he'
    have hnew : same (x' ++ b.2 ++ z') (a.2 ++ b.2 ++ c.2) := he'.trans hsame
    have hn := hn _ ⟨x',z',hp'',rfl,hnew⟩
    change x.length + z.length ≤ x'.length + z'.length
    omega
  exact ⟨x,z,hmin,hle',hsame⟩

/-- Every raw triple has a price-minimal representative on every
    legal colored start. Ties are allowed. -/
theorem covers : coversRaw minimal := by
  intro s a b c hs hp hb hac hm
  obtain ⟨x,z,hmin,hle,hsame⟩ := representative a b c hp hb hac
  refine ⟨(a.1,x),b,(c.1,z),hmin.1,hmin,?_,?_⟩
  · simp only [List.length_append]
    omega
  · exact (same_run hsame s).symm

/-- Complete price-minimal recognition, with unrestricted prefixes and
    suffixes. The short-run branch is still a separate obligation. -/
theorem minimal_fallback {s : State} (hs : legal s) :
    within s 23 ↔ shortRoute s 23 ∨ selectedRoute minimal s := by
  constructor
  · intro h
    rcases (within_split hs).1 h with h | h
    · exact Or.inl h
    · exact Or.inr (transfer_raw covers hs h)
  · rintro (⟨q,_,_,hc,hg⟩ | h)
    · exact ⟨flatten q,hc,hg⟩
    · exact selected_sound h

/-- A finite outer-word enumeration. The second word receives only the
    remaining outer budget. It is a specification for a bounded search. -/
def pairs (d : Bool) : List (List Move × List Move) :=
  (sideWords d 5).flatMap fun x =>
    (sideWords d (5 - x.length)).map fun z => (x,z)

theorem mem_pairs (d : Bool) (x z : List Move) :
    (x,z) ∈ pairs d ↔
      (∀ m ∈ x, onSide d m) ∧ (∀ m ∈ z, onSide d m) ∧
      x.length + z.length ≤ 5 := by
  constructor
  · intro h
    obtain ⟨u,hu,h⟩ := List.mem_flatMap.mp h
    obtain ⟨v,hv,he⟩ := List.mem_map.mp h
    have he' : (u,v) = (x,z) := he
    cases he'
    obtain ⟨hl,hx⟩ := (mem_sideWords d 5 x).1 hu
    obtain ⟨hl',hz⟩ := (mem_sideWords d (5-x.length) z).1 hv
    exact ⟨hx,hz,by omega⟩
  · rintro ⟨hx,hz,hl⟩
    apply List.mem_flatMap.mpr
    refine ⟨x,(mem_sideWords d 5 x).2 ⟨by omega,hx⟩,?_⟩
    exact List.mem_map.mpr ⟨z,(mem_sideWords d (5-x.length) z).2
      ⟨by omega,hz⟩,rfl⟩

def sameTest (u v : List Move) : Bool :=
  (List.finRange 60).all fun i => run labelled u i == run labelled v i

theorem sameTest_iff (u v : List Move) : sameTest u v = true ↔ same u v := by
  constructor
  · intro h
    funext i
    exact beq_iff_eq.mp ((List.all_eq_true.mp h) i (List.mem_finRange i))
  · intro h
    apply List.all_eq_true.mpr
    intro i _
    exact beq_iff_eq.mpr (congrFun h i)

private def properDec : (p : List Segment) → Decidable (proper p)
  | [] => isTrue True.intro
  | x :: xs =>
    letI := properDec xs
    inferInstanceAs (Decidable (x.2 ≠ [] ∧ (∀ m ∈ x.2, board m = x.1) ∧
      (xs.head?.map Prod.fst ≠ some x.1) ∧ proper xs))

local instance (p : List Segment) : Decidable (proper p) := properDec p

/-- Check all cheaper outer pairs against the full labelled action.
    This is deliberately an exhaustive fallback, not the native
    706,752-action catalogue. -/
def minimalTest (a b c : Segment) : Bool :=
  (pairs a.1).all fun p =>
    if h : proper [(a.1,p.1),b,(c.1,p.2)] then
      !(sameTest (p.1 ++ b.2 ++ p.2) (a.2 ++ b.2 ++ c.2)) ||
        decide (a.2.length + c.2.length ≤ p.1.length + p.2.length)
    else true

/-- On a raw triple, the finite test is exactly the minimality predicate.
    The two outer labels agree in a proper alternating triple. -/
theorem minimalTest_iff {a b c : Segment} (hp : proper [a,b,c])
    (hb : b.2.length ≤ 2) (hac : a.2.length + c.2.length ≤ 5) :
    minimalTest a b c = true ↔ minimal a b c := by
  have hbc : proper [b,c] := hp.2.2.2
  have hc : proper [c] := hbc.2.2.2
  have hab : b.1 ≠ a.1 := fun h => hp.2.2.1 (by simp [h])
  have hcb : c.1 ≠ b.1 := fun h => hbc.2.2.1 (by simp [h])
  have hca : c.1 = a.1 := by
    cases ea : a.1 <;> cases eb : b.1 <;> cases ec : c.1 <;> simp_all
  have sides (x z : List Move) (h : proper [(a.1,x),b,(c.1,z)]) :
      (∀ m ∈ x, onSide a.1 m) ∧ (∀ m ∈ z, onSide a.1 m) := by
    have conv : ∀ (d : Bool) (m : Move), board m = d → onSide d m := by
      intro d m
      have hh : ∀ (d : Bool) (m : Move), board m = d → m ∈ alphabet d := by
        intro d m
        cases d <;> revert m <;> decide +kernel
      exact fun hm => (mem_alphabet d m).1 (hh d m hm)
    exact ⟨fun m hm => conv _ _ (h.2.1 m hm),
      fun m hm => hca ▸ conv _ _ (h.2.2.2.2.2.2.2.1 m hm)⟩
  constructor
  · intro ht
    refine ⟨hp,hb,hac,?_⟩
    intro x z hx hlen he
    obtain ⟨hx',hz'⟩ := sides x z hx
    have hm := (mem_pairs a.1 x z).2 ⟨hx',hz',hlen⟩
    have ht' := (List.all_eq_true.mp ht) (x,z) hm
    change (if h : proper [(a.1,x),b,(c.1,z)] then
      !(sameTest (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2)) ||
        decide (a.2.length + c.2.length ≤ x.length + z.length)
      else true) = true at ht'
    rw [dif_pos hx, (sameTest_iff _ _).2 he] at ht'
    simpa using ht'
  · rintro ⟨_,_,_,hmin⟩
    apply List.all_eq_true.mpr
    intro p hm
    obtain ⟨x,z⟩ := p
    obtain ⟨_,_,hl⟩ := (mem_pairs a.1 x z).1 hm
    change (if h : proper [(a.1,x),b,(c.1,z)] then
      !(sameTest (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2)) ||
        decide (a.2.length + c.2.length ≤ x.length + z.length)
      else true) = true
    by_cases hp' : proper [(a.1,x),b,(c.1,z)]
    · rw [dif_pos hp']
      by_cases he : same (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2)
      · rw [(sameTest_iff _ _).2 he]
        simp only [Bool.not_true, Bool.false_or, decide_eq_true_eq]
        exact hmin x z hp' hl he
      · have hn : sameTest (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2) = false := by
          cases hh : sameTest (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2) with
          | false => rfl
          | true => exact False.elim (he ((sameTest_iff _ _).1 hh))
        rw [hn]
        rfl
    · rw [dif_neg hp']

/-- The executable test retains an affordable representative for every
    raw triple. This is containment for the full bounded generator. -/
theorem test_complete (a b c : Segment) (hp : proper [a,b,c])
    (hb : b.2.length ≤ 2) (hac : a.2.length + c.2.length ≤ 5) :
    ∃ x z : List Move, minimalTest (a.1,x) b (c.1,z) = true ∧
      x.length + z.length ≤ a.2.length + c.2.length ∧
      same (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2) := by
  obtain ⟨x,z,hm,hl,he⟩ := representative a b c hp hb hac
  exact ⟨x,z,(minimalTest_iff hm.1 hm.2.1 hm.2.2.1).2 hm,hl,he⟩

/-- Finite catalogue for a fixed middle word and outer board. It keeps
    all price ties. The middle is not restricted to one turn. -/
def catalogue (d : Bool) (b : Segment) : List (List Move × List Move) :=
  (pairs d).filter fun p =>
    decide (proper [(d,p.1),b,(d,p.2)]) && minimalTest (d,p.1) b (d,p.2)

attribute [local irreducible] catalogue pairs minimalTest

/-- Every raw proper triple is represented in the finite catalogue with
    the same full labelled action and no greater outer price. -/
theorem catalogue_complete (a b c : Segment) (hp : proper [a,b,c])
    (hb : b.2.length ≤ 2) (hac : a.2.length + c.2.length ≤ 5) :
    ∃ x z : List Move, (x,z) ∈ catalogue a.1 b ∧
      proper [(a.1,x),b,(c.1,z)] ∧ x.length + z.length ≤ a.2.length + c.2.length ∧
      same (x ++ b.2 ++ z) (a.2 ++ b.2 ++ c.2) := by
  obtain ⟨x,z,hm,hl,he⟩ := representative a b c hp hb hac
  have hbc : proper [b,c] := hp.2.2.2
  have hca : c.1 = a.1 := by
    have h₁ : b.1 ≠ a.1 := fun h => hp.2.2.1 (by simp [h])
    have h₂ : c.1 ≠ b.1 := fun h => hbc.2.2.1 (by simp [h])
    have aux : ∀ x y z : Bool, y ≠ x → z ≠ y → z = x := by
      intro x y z h₁ h₂
      cases x <;> cases y <;> cases z <;> simp_all
    exact aux _ _ _ h₁ h₂
  have conv (d : Bool) (m : Move) (h : board m = d) : onSide d m := by
    have hh : ∀ (d : Bool) (m : Move), board m = d → m ∈ alphabet d := by
      intro d m
      cases d <;> revert m <;> decide +kernel
    exact (mem_alphabet _ _).1 (hh d m h)
  have hx : ∀ m ∈ x, onSide a.1 m := fun m h => conv _ _ (hm.1.2.1 m h)
  have hz : ∀ m ∈ z, onSide a.1 m := by
    intro m h
    have hc' : proper [(c.1,z)] := hm.1.2.2.2.2.2.2
    exact hca ▸ conv _ _ (hc'.2.1 m h)
  refine ⟨x,z,?_,hm.1,hl,he⟩
  unfold catalogue
  refine List.mem_filter.mpr ⟨(mem_pairs _ _ _).2 ⟨hx,hz,by omega⟩,?_⟩
  have ht := (minimalTest_iff hm.1 hm.2.1 hm.2.2.1).2 hm
  have hp' : proper [(a.1,x),b,(a.1,z)] := by simpa only [← hca] using hm.1
  have ht' : minimalTest (a.1,x) b (a.1,z) = true := by
    simpa only [hca] using ht
  simp only [Bool.and_eq_true, decide_eq_true_eq]
  exact ⟨hp',ht'⟩

/-- Deterministic first representative for a labelled action. Catalogue
    entries retain all minimum-price ties until this lookup. -/
def pick (d : Bool) (b : Segment) (x z : List Move) : Option (List Move × List Move) :=
  (catalogue d b).find? fun p =>
    sameTest (p.1 ++ b.2 ++ p.2) (x ++ b.2 ++ z)

theorem pick_complete (a b c : Segment) (hp : proper [a,b,c])
    (hb : b.2.length ≤ 2) (hac : a.2.length + c.2.length ≤ 5) :
    ∃ p, pick a.1 b a.2 c.2 = some p ∧
      proper [(a.1,p.1),b,(a.1,p.2)] ∧
      p.1.length + p.2.length ≤ a.2.length + c.2.length ∧
      same (p.1 ++ b.2 ++ p.2) (a.2 ++ b.2 ++ c.2) := by
  obtain ⟨x,z,hm,_,_,he⟩ := catalogue_complete a b c hp hb hac
  have hs : (pick a.1 b a.2 c.2).isSome = true := by
    apply List.find?_isSome.mpr
    exact ⟨(x,z),hm,(sameTest_iff _ _).2 he⟩
  cases hh : pick a.1 b a.2 c.2 with
  | none => simp [hh] at hs
  | some p =>
    have hm' : p ∈ catalogue a.1 b := List.mem_of_find?_eq_some hh
    have hh' : (catalogue a.1 b).find? (fun q =>
        sameTest (q.1 ++ b.2 ++ q.2) (a.2 ++ b.2 ++ c.2)) = some p := hh
    have ht' : sameTest (p.1 ++ b.2 ++ p.2) (a.2 ++ b.2 ++ c.2) = true :=
      List.find?_some (p := fun q : List Move × List Move => sameTest (q.1 ++ b.2 ++ q.2) (a.2 ++ b.2 ++ c.2)) (a := p) hh'
    have he' : same (p.1 ++ b.2 ++ p.2) (a.2 ++ b.2 ++ c.2) :=
      (sameTest_iff _ _).1 ht'
    have hm'' := hm'
    unfold catalogue at hm''
    have hparts := List.mem_filter.mp hm''
    have hflags := (Bool.and_eq_true _ _).mp hparts.2
    have hp' : proper [(a.1,p.1),b,(a.1,p.2)] := of_decide_eq_true hflags.1
    have hlen := ((mem_pairs _ _ _).1 hparts.1).2.2
    have hmin := (minimalTest_iff hp' hb hlen).1 hflags.2
    have hca : c.1 = a.1 := by
      have h₁ : b.1 ≠ a.1 := fun h => hp.2.2.1 (by simp [h])
      have h₂ : c.1 ≠ b.1 := fun h => hp.2.2.2.2.2.1 (by simp [h])
      have aux : ∀ x y z : Bool, y ≠ x → z ≠ y → z = x := by
        intro x y z h₁ h₂
        cases x <;> cases y <;> cases z <;> simp_all
      exact aux _ _ _ h₁ h₂
    have hp'' : proper [(a.1,a.2),b,(a.1,c.2)] := by
      have hp0 : proper [(a.1,a.2),b,(c.1,c.2)] := hp
      simpa only [hca] using hp0
    exact ⟨p,rfl,hp',hmin.2.2.2 _ _ hp'' hac he'.symm,he'⟩

/-- The selector depends only on the labelled action and fixed middle.
    Equal-price spellings therefore share one deterministic representative. -/
theorem pick_congr (d : Bool) (b : Segment) {x z x' z' : List Move}
    (he : same (x ++ b.2 ++ z) (x' ++ b.2 ++ z')) :
    pick d b x z = pick d b x' z' := by
  have ht (p : List Move × List Move) :
      sameTest (p.1 ++ b.2 ++ p.2) (x ++ b.2 ++ z) =
      sameTest (p.1 ++ b.2 ++ p.2) (x' ++ b.2 ++ z') := by
    apply Bool.eq_iff_iff.mpr
    rw [sameTest_iff, sameTest_iff]
    exact ⟨fun h => h.trans he, fun h => h.trans he.symm⟩
  unfold pick
  have hf : (fun p : List Move × List Move =>
      sameTest (p.1 ++ b.2 ++ p.2) (x ++ b.2 ++ z)) =
      (fun p => sameTest (p.1 ++ b.2 ++ p.2) (x' ++ b.2 ++ z')) := funext ht
  rw [hf]

theorem pick_idempotent (d : Bool) (b : Segment) {x z : List Move}
    {p : List Move × List Move} (h : pick d b x z = some p) :
    pick d b p.1 p.2 = some p := by
  have ht : sameTest (p.1 ++ b.2 ++ p.2) (x ++ b.2 ++ z) = true := by
    have hh : (catalogue d b).find? (fun q =>
        sameTest (q.1 ++ b.2 ++ q.2) (x ++ b.2 ++ z)) = some p := h
    exact List.find?_some (p := fun q : List Move × List Move =>
      sameTest (q.1 ++ b.2 ++ q.2) (x ++ b.2 ++ z)) hh
  exact (pick_congr d b ((sameTest_iff _ _).1 ht)).trans h

/-- The finite catalogue is used with unrestricted full-state access and
    exit words, both charged in the same budget. -/
def catalogueRoute (s : State) : Prop :=
  ∃ (u v : List Move) (a b c : Segment), proper [a,b,c] ∧
    c.1 = a.1 ∧ (a.2,c.2) ∈ catalogue a.1 b ∧
    u.length + (a.2 ++ b.2 ++ c.2).length + v.length ≤ 23 ∧
    goal (run (run (run s u) (a.2 ++ b.2 ++ c.2)) v)

/-- Complete gate with an executable bounded catalogue. This equivalence
    still requires an actual short-run or target-owned catalogue hit. -/
theorem catalogue_fallback {s : State} (hs : legal s) :
    within s 23 ↔ shortRoute s 23 ∨ catalogueRoute s := by
  constructor
  · intro h
    rcases (within_split hs).1 h with h | h
    · exact Or.inl h
    · obtain ⟨u,v,a,b,c,hp,hb,hac,_,hc,hg⟩ := h
      obtain ⟨x,z,hm,hp',hl,he⟩ := catalogue_complete a b c hp hb hac
      have hbc : proper [b,c] := hp.2.2.2
      have hca : c.1 = a.1 := by
        have h₁ : b.1 ≠ a.1 := fun h => hp.2.2.1 (by simp [h])
        have h₂ : c.1 ≠ b.1 := fun h => hbc.2.2.1 (by simp [h])
        have aux : ∀ x y z : Bool, y ≠ x → z ≠ y → z = x := by
          intro x y z h₁ h₂
          cases x <;> cases y <;> cases z <;> simp_all
        exact aux _ _ _ h₁ h₂
      right
      refine ⟨u,v,(a.1,x),b,(c.1,z),hp',hca,hm,?_,?_⟩
      · simp only [List.length_append] at hc ⊢
        omega
      · rw [same_run he]
        exact hg
  · rintro (⟨q,_,_,hc,hg⟩ | ⟨u,v,a,b,c,_,_,_,hc,hg⟩)
    · exact ⟨flatten q,hc,hg⟩
    · refine ⟨u ++ (a.2 ++ b.2 ++ c.2) ++ v,?_,?_⟩
      · simp only [List.length_append] at *
        omega
      · rw [run_append,run_append]
        exact hg

#print axioms pick_congr
#print axioms pick_idempotent
#print axioms pick_complete
#print axioms catalogue_fallback
#print axioms catalogue_complete
#print axioms test_complete
#print axioms minimalTest_iff
#print axioms covers
#print axioms minimal_fallback
end Fto.Construct23.MinimalTripleCatalogue
