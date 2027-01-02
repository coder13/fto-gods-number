import MinimalTripleCatalogue
import NamedSlicePortfolio
import B03Classification

/-! Exact finite selected-slice gate using the price-minimal triple fallback.
The gate is a specification of supply, not a proof that supply exists. -/
namespace Fto.Construct23.PricedSliceGate
open Fto Fto.Fibre Fto.Lower.LegalCoordinates Fto.Construct23.PricedTripleRoute
open Fto.Construct23.ChargedTripleSlide
open Fto.Construct23.MinimalTripleCatalogue
open Fto.Construct23.PhysicalRunDecomposition Fto.Construct23.B03SegmentSupply
open Fto.Construct23.ShortRunGenerator Fto.Construct23.MultiRunRecognition
open Fto.Construct23.NamedSlicePortfolio Fto.Construct23.CenterFiberGeneral
open Fto.Construct23.Guard221Symmetry Fto.Construct23.B03Predecessors
open Fto.Construct23.B03Puncture Fto.Construct23.B03Classification
set_option maxHeartbeats 2000000

/-- The same priced catalogue, with a smaller total budget. -/
def catalogueAt (s : State) (k : Nat) : Prop :=
  ∃ (u v : List Move) (a b c : Segment), proper [a,b,c] ∧
    c.1 = a.1 ∧ (a.2,c.2) ∈ catalogue a.1 b ∧
    u.length + (a.2 ++ b.2 ++ c.2).length + v.length ≤ k ∧
    goal (run (run (run s u) (a.2 ++ b.2 ++ c.2)) v)

/-- The full labelled-action catalogue preserves the budget of the original
    word, even when the access and exit have different prices. -/
theorem exact_at {s : State} (hs : legal s) {k : Nat} (hk : k ≤ 23) :
    within s k ↔ shortRoute s k ∨ catalogueAt s k := by
  constructor
  · rintro ⟨w,hw,hg⟩
    let q := split w
    have hq : proper q := proper_split w
    have he : flatten q = w := flatten_split w
    have hc : (flatten q).length ≤ 23 := by rw [he]; omega
    by_cases hn : q.length ≤ 11
    · exact Or.inl ⟨q,hq,hn,by rw [he]; exact hw,by rw [he]; exact hg⟩
    · obtain ⟨pre,a,b,c,post,hdec,hb,hac,_,_,_⟩ :=
        forced_keys hs q hq (by omega) hc
      have ht : proper (a :: b :: c :: post) := by
        have aux (p r : List Segment) (h : proper (p ++ r)) : proper r := by
          induction p with
          | nil => exact h
          | cons x p ih => exact ih h.2.2.2
        exact aux pre _ (hdec ▸ hq)
      have ht' : proper [a,b,c] := by
        have h₁ := ht.2.2.2
        have h₂ := h₁.2.2.2
        exact ⟨ht.1,ht.2.1,ht.2.2.1,h₁.1,h₁.2.1,h₁.2.2.1,
          h₂.1,h₂.2.1,by simp,True.intro⟩
      obtain ⟨x,z,hm,hp',hl,heq⟩ := catalogue_complete a b c ht' hb hac
      have hca : c.1 = a.1 := by
        have h₁ : b.1 ≠ a.1 := fun h => ht'.2.2.1 (by simp [h])
        have h₂ : c.1 ≠ b.1 := fun h => ht'.2.2.2.2.2.1 (by simp [h])
        cases ea : a.1 <;> cases eb : b.1 <;> cases ec : c.1 <;> simp_all
      have hflat : flatten q = flatten pre ++ (a.2 ++ b.2 ++ c.2) ++ flatten post := by
        rw [hdec]
        simp only [flatten, List.flatMap_append, List.flatMap_cons, List.append_assoc]
      have hlen : (flatten pre).length + (a.2 ++ b.2 ++ c.2).length +
          (flatten post).length ≤ k := by
        have hh : (flatten q).length ≤ k := by rw [he]; exact hw
        rw [hflat] at hh
        simp only [List.length_append] at hh ⊢
        omega
      have hr : run (run (run s (flatten pre)) (a.2 ++ b.2 ++ c.2))
          (flatten post) = run s w := by
        rw [← he, hflat]
        simp only [run_append]
      right
      refine ⟨flatten pre,flatten post,(a.1,x),b,(c.1,z),hp',hca,hm,?_,?_⟩
      · simp only [List.length_append] at hlen ⊢
        omega
      · rw [same_run heq, hr]
        exact hg
  · rintro (⟨q,_,_,hc,hg⟩ | ⟨u,v,a,b,c,_,_,_,hc,hg⟩)
    · exact ⟨flatten q,hc,hg⟩
    · refine ⟨u ++ (a.2 ++ b.2 ++ c.2) ++ v,?_,?_⟩
      · simp only [List.length_append] at hc ⊢
        omega
      · rw [run_append,run_append]
        exact hg

/-- A finite coordinate obligation for each named slice, with a fixed
    legal representative. It is exact even when the catalogue has no hit. -/
theorem exact_named (p : Slice) (t : Position) (ht : sliceMatch p t.val)
    {k : Nat} (hk : k ≤ 23) :
    (∀ (q : Fin 369600) (e : Fin 239500800) (i : Fin 11520),
      let s := join (bodyAt (fiber p t q) e) (corner i)
      shortRoute s k ∨ catalogueAt s k) ↔
      (∀ s, legal s → sliceMatch p s → within s k) := by
  constructor
  · intro h s hs hp
    obtain ⟨q,e,i,he⟩ := canonical_cover p t ht s hs hp
    have hl := (canonical_join p t ht q e i).1
    have hb := (exact_at hl hk).2 (h q e i)
    rwa [he] at hb
  · intro h q e i
    obtain ⟨hl,hp⟩ := canonical_join p t ht q e i
    exact (exact_at hl hk).1 (h _ hl hp)

/-- For a fixed middle, the selected spelling is a complete invariant of
    the labelled action on proper affordable outer pairs. -/
theorem pick_iff_action (d : Bool) (b : Segment) (x z x' z' : List Move)
    (h : proper [(d,x),b,(d,z)]) (_h' : proper [(d,x'),b,(d,z')])
    (hb : b.2.length ≤ 2) (hc : x.length + z.length ≤ 5)
    (_hc' : x'.length + z'.length ≤ 5) :
    pick d b x z = pick d b x' z' ↔
      same (x ++ b.2 ++ z) (x' ++ b.2 ++ z') := by
  constructor
  · intro he
    obtain ⟨p,hp,_,_,ha⟩ := pick_complete (d,x) b (d,z) h hb hc
    have hp' : pick d b x' z' = some p := he.symm.trans hp
    have ht : sameTest (p.1 ++ b.2 ++ p.2) (x' ++ b.2 ++ z') = true := by
      have hh : (catalogue d b).find? (fun q =>
          sameTest (q.1 ++ b.2 ++ q.2) (x' ++ b.2 ++ z')) = some p := hp'
      exact List.find?_some (p := fun q : List Move × List Move =>
        sameTest (q.1 ++ b.2 ++ q.2) (x' ++ b.2 ++ z')) hh
    exact ha.symm.trans ((sameTest_iff _ _).1 ht)
  · exact fun he => pick_congr d b he

/-- A canonical triple uses the first minimum-price spelling for its fixed
    middle and board. The middle and both external words are still charged. -/
def pickedAt (s : State) (k : Nat) : Prop :=
  ∃ (u v : List Move) (d : Bool) (b : Segment) (x z : List Move),
    proper [(d,x),b,(d,z)] ∧ b.2.length ≤ 2 ∧ x.length + z.length ≤ 5 ∧
    pick d b x z = some (x,z) ∧
    u.length + (x ++ b.2 ++ z).length + v.length ≤ k ∧
    goal (run (run (run s u) (x ++ b.2 ++ z)) v)

/-- Normalize a concrete triple without changing its full labelled action
    or increasing its cost. -/
theorem normalize_triple {s : State} {k : Nat} (u v : List Move)
    (a b c : Segment) (hp : proper [a,b,c]) (hb : b.2.length ≤ 2)
    (hac : a.2.length + c.2.length ≤ 5)
    (hc : u.length + (a.2 ++ b.2 ++ c.2).length + v.length ≤ k)
    (hg : goal (run (run (run s u) (a.2 ++ b.2 ++ c.2)) v)) : pickedAt s k := by
  obtain ⟨p,hpck,hp',hl,he⟩ := pick_complete a b c hp hb hac
  have hfix := pick_idempotent a.1 b hpck
  refine ⟨u,v,a.1,b,p.1,p.2,hp',hb,by omega,hfix,?_,?_⟩
  · simp only [List.length_append] at hc ⊢
    omega
  · rw [same_run he]
    exact hg

theorem picked_sound {s : State} {k : Nat} (h : pickedAt s k) : within s k := by
  obtain ⟨u,v,d,b,x,z,_,_,_,_,hc,hg⟩ := h
  refine ⟨u ++ (x ++ b.2 ++ z) ++ v,?_,?_⟩
  · simp only [List.length_append] at hc ⊢
    omega
  · rw [run_append,run_append]
    exact hg

/-- Complete deterministic priced recognition. The restriction is on the
    spelling of the triple, not on which physical states can be reached. -/
theorem picked_exact {s : State} (hs : legal s) {k : Nat} (hk : k ≤ 23) :
    within s k ↔ shortRoute s k ∨ pickedAt s k := by
  constructor
  · rintro ⟨w,hw,hg⟩
    let q := split w
    have hq : proper q := proper_split w
    have he : flatten q = w := flatten_split w
    have hc : (flatten q).length ≤ 23 := by rw [he]; omega
    by_cases hn : q.length ≤ 11
    · exact Or.inl ⟨q,hq,hn,by rw [he]; exact hw,by rw [he]; exact hg⟩
    · obtain ⟨pre,a,b,c,post,hdec,hb,hac,_,_,_⟩ :=
        forced_keys hs q hq (by omega) hc
      have hrest : proper (a :: b :: c :: post) := by
        have aux (p r : List Segment) (h : proper (p ++ r)) : proper r := by
          induction p with
          | nil => exact h
          | cons x p ih => exact ih h.2.2.2
        exact aux pre _ (hdec ▸ hq)
      have ht : proper [a,b,c] := by
        have h₁ := hrest.2.2.2
        have h₂ := h₁.2.2.2
        exact ⟨hrest.1,hrest.2.1,hrest.2.2.1,h₁.1,h₁.2.1,h₁.2.2.1,
          h₂.1,h₂.2.1,by simp,True.intro⟩
      have hflat : flatten q = flatten pre ++ (a.2 ++ b.2 ++ c.2) ++ flatten post := by
        rw [hdec]
        simp only [flatten, List.flatMap_append, List.flatMap_cons, List.append_assoc]
      have hlen : (flatten pre).length + (a.2 ++ b.2 ++ c.2).length +
          (flatten post).length ≤ k := by
        have hh : (flatten q).length ≤ k := by rw [he]; exact hw
        rw [hflat] at hh
        simp only [List.length_append] at hh ⊢
        omega
      have hr : run (run (run s (flatten pre)) (a.2 ++ b.2 ++ c.2))
          (flatten post) = run s w := by
        rw [← he, hflat]
        simp only [run_append]
      exact Or.inr (normalize_triple (flatten pre) (flatten post) a b c ht hb hac hlen
        (hr ▸ hg))
  · rintro (⟨q,_,_,hc,hg⟩ | h)
    · exact ⟨flatten q,hc,hg⟩
    · exact picked_sound h

/-- Equivalent finite named-slice gate with a unique spelling per fixed
    middle and labelled triple action. -/
def pickedGate (sample : Fin 24 → Position) (k : Nat) : Prop :=
  ∀ j q e i, let s := join (bodyAt (fiber (nativeSlices j) (sample j) q) e) (corner i)
    shortRoute s k ∨ pickedAt s k

theorem pickedGate_iff (sample : Fin 24 → Position)
    (ok : ∀ j, sliceMatch (nativeSlices j) (sample j).val)
    {k : Nat} (hk : k ≤ 23) :
    pickedGate sample k ↔ ∀ s, legal s → selected nativeSlices s → within s k := by
  constructor
  · intro h s hs hsel
    obtain ⟨j,hj⟩ := hsel
    obtain ⟨q,e,i,he⟩ := canonical_cover (nativeSlices j) (sample j) (ok j) s hs hj
    have hl := (canonical_join (nativeSlices j) (sample j) (ok j) q e i).1
    have hb := (picked_exact hl hk).2 (h j q e i)
    rwa [he] at hb
  · intro h j q e i
    obtain ⟨hl,hp⟩ := canonical_join (nativeSlices j) (sample j) (ok j) q e i
    exact (picked_exact hl hk).1 (h _ hl ⟨j,hp⟩)

theorem upper_of_picked (sample : Fin 24 → Position)
    (ok : ∀ j, sliceMatch (nativeSlices j) (sample j).val)
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected nativeSlices t)
    (supply : pickedGate sample 21) : upper 23 := by
  apply upper_B03_checked access
  intro s hs hsel _
  exact ((pickedGate_iff sample ok (by decide : 21 ≤ 23)).1 supply) s hs hsel

/-- The 24 named slices are covered exactly when every canonical join
    passes the priced gate. A representative is needed for each palette. -/
def finiteGate (sample : Fin 24 → Position) (k : Nat) : Prop :=
  ∀ j q e i, let s := join (bodyAt (fiber (nativeSlices j) (sample j) q) e) (corner i)
    shortRoute s k ∨ catalogueAt s k

theorem finiteGate_iff (sample : Fin 24 → Position)
    (ok : ∀ j, sliceMatch (nativeSlices j) (sample j).val)
    {k : Nat} (hk : k ≤ 23) :
    finiteGate sample k ↔ ∀ s, legal s → selected nativeSlices s → within s k := by
  constructor
  · intro h s hs hsel
    obtain ⟨j,hj⟩ := hsel
    exact ((exact_named (nativeSlices j) (sample j) (ok j) hk).1
      (fun q e i => h j q e i)) s hs hj
  · intro h j q e i
    exact (exact_named (nativeSlices j) (sample j) (ok j) hk).2
      (fun s hs hp => h s hs ⟨j,hp⟩) q e i

/-- A complete priced supply on the named slices, together with the
    separate two-turn access premise, implies the global 23 bound.
    Neither premise is supplied by the catalogue construction. -/
theorem upper_of_gate (sample : Fin 24 → Position)
    (ok : ∀ j, sliceMatch (nativeSlices j) (sample j).val)
    (access : ∀ s, legal s → ∃ t, entrance s t ∧ selected nativeSlices t)
    (supply : finiteGate sample 21) : upper 23 := by
  apply upper_B03_checked access
  intro s hs hsel _
  exact ((finiteGate_iff sample ok (by decide : 21 ≤ 23)).1 supply) s hs hsel

#print axioms pick_iff_action
#print axioms picked_exact
#print axioms pickedGate_iff
#print axioms upper_of_picked
#print axioms finiteGate_iff
#print axioms upper_of_gate
#print axioms exact_at
#print axioms exact_named
end Fto.Construct23.PricedSliceGate
