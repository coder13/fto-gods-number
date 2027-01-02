import PricedTripleRoute
import ProjectedMultiTarget

/-! Complete decomposition of a displayed physical word into maximal board
    runs. This connects the short-triple gate to arbitrary solution words. -/
namespace Fto.Construct23.PhysicalRunDecomposition
open Fto Fto.Construct23.B03SegmentSupply Fto.Construct23.PricedTripleRoute
open Fto.Construct23.MultiRunRecognition Fto.Construct23.ShortRunGenerator

def split : List Move → List Segment
  | [] => []
  | m :: ms =>
    match split ms with
    | [] => [(board m, [m])]
    | (b,w) :: q =>
      if board m = b then (b,m :: w) :: q
      else (board m,[m]) :: (b,w) :: q

theorem flatten_split (w : List Move) : flatten (split w) = w := by
  induction w with
  | nil => rfl
  | cons m ms ih =>
    cases he : split ms with
    | nil =>
      have hm : ms = [] := by simpa [he, flatten] using ih.symm
      simp [split, flatten, hm]
    | cons x q =>
      obtain ⟨b,v⟩ := x
      by_cases hb : board m = b
      · simpa [split, he, hb, flatten] using congrArg (List.cons m) ih
      · simpa [split, he, hb, flatten] using congrArg (List.cons m) ih

theorem proper_split (w : List Move) : proper (split w) := by
  induction w with
  | nil => exact True.intro
  | cons m ms ih =>
    cases he : split ms with
    | nil =>
      simp [split, he, proper]
    | cons x q =>
      obtain ⟨b,v⟩ := x
      have hp : proper ((b,v)::q) := he ▸ ih
      obtain ⟨hv,hs,hn,ht⟩ := hp
      by_cases hb : board m = b
      · simp only [split, he, hb, ↓reduceIte, proper]
        refine ⟨by simp,?_,hn,ht⟩
        intro j hj
        rcases List.mem_cons.mp hj with rfl | hj
        · exact hb
        · exact hs j hj
      · simp only [split, he, hb, ↓reduceIte, proper]
        refine ⟨by simp,?_,?_,hv,hs,hn,ht⟩
        · intro j hj
          have hj' : j = m := by simpa using hj
          subst j
          rfl
        · simp only [List.head?_cons, Option.map_some]
          exact fun h => hb (Option.some.inj h).symm

/-- The raw bank contains every word triple of the charged shape,
    including two-turn middle words. No dominance filter is applied. -/
theorem bank_iff (x y z : List Move) (a b c : Bool) :
    (x,y,z) ∈ bank a b c ↔
      (∀ m ∈ x, onSide a m) ∧ (∀ m ∈ y, onSide b m) ∧
      (∀ m ∈ z, onSide c m) ∧ y.length ≤ 2 ∧ x.length + z.length ≤ 5 := by
  unfold bank
  constructor
  · intro h
    obtain ⟨u,hu,h⟩ := List.mem_flatMap.mp h
    obtain ⟨v,hv,h⟩ := List.mem_flatMap.mp h
    obtain ⟨w,hw,he⟩ := List.mem_map.mp h
    have he' : (u,v,w) = (x,y,z) := he
    cases he'
    obtain ⟨hw,hc⟩ := List.mem_filter.mp hw
    obtain ⟨_,hx⟩ := (mem_sideWords a 5 x).1 hu
    obtain ⟨hy,hy'⟩ := (mem_sideWords b 2 y).1 hv
    obtain ⟨_,hz⟩ := (mem_sideWords c 5 z).1 hw
    exact ⟨hx,hy',hz,hy,of_decide_eq_true hc⟩
  · rintro ⟨hx,hy,hz,h2,h5⟩
    apply List.mem_flatMap.mpr
    refine ⟨x,(mem_sideWords a 5 x).2 ⟨by omega,hx⟩,?_⟩
    apply List.mem_flatMap.mpr
    refine ⟨y,(mem_sideWords b 2 y).2 ⟨h2,hy⟩,?_⟩
    apply List.mem_map.mpr
    exact ⟨z,List.mem_filter.mpr ⟨(mem_sideWords c 5 z).2 ⟨by omega,hz⟩,
      decide_eq_true h5⟩,rfl⟩

/-- A solution in at most eleven maximal board runs. -/
def shortRoute (s : State) (k : Nat) : Prop :=
  ∃ q : List Segment, proper q ∧ q.length ≤ 11 ∧
    (flatten q).length ≤ k ∧ goal (run s (flatten q))

/-- A charged raw triple, with unrestricted physical words on both sides.
    The endpoint and goal are full states, including all centers and corners. -/
def tripleRoute (s : State) : Prop :=
  ∃ (u v : List Move) (a b c : Segment),
    proper [a,b,c] ∧ b.2.length ≤ 2 ∧ a.2.length + c.2.length ≤ 5 ∧
    (a.2,b.2,c.2) ∈ bank a.1 b.1 c.1 ∧
    u.length + (a.2 ++ b.2 ++ c.2).length + v.length ≤ 23 ∧
    goal (run (run (run s u) (a.2 ++ b.2 ++ c.2)) v)

/-- Completeness of the raw triple fallback for all long displayed routes.
    No minimality or cancellation assumptions are used. -/
theorem within_split {s : State} (hs : legal s) :
    within s 23 ↔ shortRoute s 23 ∨ tripleRoute s := by
  constructor
  · rintro ⟨w,hw,hg⟩
    let q := split w
    have hq : proper q := proper_split w
    have he : flatten q = w := flatten_split w
    have hc : (flatten q).length ≤ 23 := he ▸ hw
    by_cases hn : q.length ≤ 11
    · exact Or.inl ⟨q,hq,hn,hc,by rw [he]; exact hg⟩
    · have hn' : 12 ≤ q.length := by omega
      obtain ⟨pre,a,b,c,post,hdec,hb,hac,hcost,hm,_⟩ :=
        forced_keys hs q hq hn' hc
      have ht : proper (a :: b :: c :: post) := by
        have aux (p r : List Segment) (h : proper (p ++ r)) : proper r := by
          induction p with
          | nil => exact h
          | cons x p ih => exact ih h.2.2.2
        exact aux pre _ (hdec ▸ hq)
      have ht' : proper [a,b,c] := by
        have ht₁ := ht.2.2.2
        have ht₂ := ht₁.2.2.2
        exact ⟨ht.1,ht.2.1,ht.2.2.1,ht₁.1,ht₁.2.1,ht₁.2.2.1,
          ht₂.1,ht₂.2.1,by simp,True.intro⟩
      right
      refine ⟨flatten pre,flatten post,a,b,c,ht',hb,hac,hm,hcost,?_⟩
      have hrun : run s (flatten q) = run (run (run s (flatten pre))
          (a.2 ++ b.2 ++ c.2)) (flatten post) := by
        rw [hdec]
        simp only [flatten, List.flatMap_append, List.flatMap_cons,
          run_append, List.append_assoc]
      rw [← hrun,he]
      exact hg
  · rintro (⟨q,_,_,hc,hg⟩ | ⟨u,v,a,b,c,_,_,_,_,hc,hg⟩)
    · exact ⟨flatten q,hc,hg⟩
    · refine ⟨u ++ (a.2 ++ b.2 ++ c.2) ++ v,?_,?_⟩
      · simp only [List.length_append] at *
        omega
      · rw [run_append,run_append]
        exact hg

/-- A negative test is exhaustive only when both branches are ruled out.
    In particular a failed narrower canonical catalogue cannot replace
    `tripleRoute` without a charge-preserving containment theorem. -/
theorem exclude {s : State} (hs : legal s) (hshort : ¬ shortRoute s 23)
    (htriple : ¬ tripleRoute s) : ¬ within s 23 := by
  intro h
  rcases (within_split hs).1 h with h | h
  · exact hshort h
  · exact htriple h

/-- A priced retained catalogue may use a different triple for the
    same physical endpoint. Its positive hits always give a solution. -/
def selectedRoute (keep : Segment → Segment → Segment → Prop) (s : State) : Prop :=
  ∃ (u v : List Move) (a b c : Segment), proper [a,b,c] ∧ keep a b c ∧
    u.length + (a.2 ++ b.2 ++ c.2).length + v.length ≤ 23 ∧
    goal (run (run (run s u) (a.2 ++ b.2 ++ c.2)) v)

theorem selected_sound {keep : Segment → Segment → Segment → Prop} {s : State}
    (h : selectedRoute keep s) : within s 23 := by
  obtain ⟨u,v,a,b,c,_,_,hc,hg⟩ := h
  refine ⟨u ++ (a.2 ++ b.2 ++ c.2) ++ v,?_,?_⟩
  · simp only [List.length_append] at *
    omega
  · rw [run_append,run_append]
    exact hg

/-- This is the missing containment obligation for a narrower catalogue.
    Equality is on the complete physical state. A cheaper replacement is
    allowed, but the actual replacement word length is charged. -/
def coversRaw (keep : Segment → Segment → Segment → Prop) : Prop :=
  ∀ (s : State) (a b c : Segment), legal s → proper [a,b,c] →
    b.2.length ≤ 2 → a.2.length + c.2.length ≤ 5 →
    (a.2,b.2,c.2) ∈ bank a.1 b.1 c.1 →
    ∃ a' b' c' : Segment, proper [a',b',c'] ∧ keep a' b' c' ∧
      (a'.2 ++ b'.2 ++ c'.2).length ≤ (a.2 ++ b.2 ++ c.2).length ∧
      run s (a.2 ++ b.2 ++ c.2) = run s (a'.2 ++ b'.2 ++ c'.2)

theorem transfer_raw {keep : Segment → Segment → Segment → Prop}
    (hcover : coversRaw keep) {s : State} (hs : legal s) :
    tripleRoute s → selectedRoute keep s := by
  rintro ⟨u,v,a,b,c,hp,hb,hac,hm,hcost,hg⟩
  obtain ⟨a',b',c',hp',hk,hc,he⟩ :=
    hcover (run s u) a b c (legal_run hs u) hp hb hac hm
  refine ⟨u,v,a',b',c',hp',hk,by omega,?_⟩
  rw [← he]
  exact hg

/-- Failure of both tests is a sound exclusion only with priced containment.
    A catalogue alone need not satisfy the displayed hypothesis. -/
theorem selected_exclude {keep : Segment → Segment → Segment → Prop}
    (hcover : coversRaw keep) {s : State} (hs : legal s)
    (hshort : ¬ shortRoute s 23) (hsel : ¬ selectedRoute keep s) :
    ¬ within s 23 := by
  intro h
  rcases (within_split hs).1 h with h | h
  · exact hshort h
  · exact hsel (transfer_raw hcover hs h)

def rawKeep (a b c : Segment) : Prop :=
  proper [a,b,c] ∧ b.2.length ≤ 2 ∧ a.2.length + c.2.length ≤ 5 ∧
    (a.2,b.2,c.2) ∈ bank a.1 b.1 c.1

theorem raw_covers : coversRaw rawKeep := by
  intro s a b c hs hp hb hac hm
  exact ⟨a,b,c,hp,⟨hp,hb,hac,hm⟩,Nat.le_refl _,rfl⟩

/-- The unfiltered fallback is complete. No claim about the 706,752
    native actions follows without a separate containment theorem. -/
theorem raw_fallback {s : State} (hs : legal s) :
    within s 23 ↔ shortRoute s 23 ∨ selectedRoute rawKeep s := by
  constructor
  · intro h
    rcases (within_split hs).1 h with h | h
    · exact Or.inl h
    · exact Or.inr (transfer_raw raw_covers hs h)
  · rintro (⟨q,_,_,hc,hg⟩ | h)
    · exact ⟨flatten q,hc,hg⟩
    · exact selected_sound h

#print axioms raw_fallback
#print axioms selected_exclude
#print axioms bank_iff
#print axioms flatten_split
#print axioms proper_split
#print axioms within_split
#print axioms exclude
end Fto.Construct23.PhysicalRunDecomposition
