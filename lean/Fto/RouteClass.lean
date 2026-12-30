import Fto.RouteTips
import Fto.RouteShift
import Fto.ProductGraph

namespace Fto.Physical.RouteClass
open Algebra Projection Coverage Uniform DeepUniform Refinement RouteTips RouteData
open SingleSide RouteShift KeyBatch

set_option maxHeartbeats 30000000
set_option maxRecDepth 12000

/-- Replace forgotten labels by a corner colour. No symmetry can turn that
colour into an edge or a centre. This records which sites were actually
used during quotient normalization, even when the completion has symmetries. -/
def tag (s : State) : State := fun i => if relevant i then s i else 0

def GoodEdges (u : State) := ∀ j, edge j → ∃ i : Site, edge i ∧ u j = i.val

private theorem sameShift (u : State) (h : GoodEdges u) (e : Lift) :
    Same false u (OneSide.shift u e) := by
  constructor
  · intro j hj
    have sep : ∀ i, centre false i → ¬edge i := by decide +kernel
    rw [OneSide.shift,ite_eq_right (sep j hj)]
  refine ⟨offset e,fun j hj f i => ?_⟩
  obtain ⟨p,hp,he⟩ := h j hj
  obtain ⟨g,k,rfl⟩ := Projection.complete false p hp
  have read : OneSide.shift u e j = (piece false g (k + offset e g)).val := by
    have ix : ∀ a b, let n := ((0x2b584a931706 : Nat) >>>
        (4 * ((piece false a b).val - 24))) % 16
        Fin.ofNat 4 (n / 3) = a ∧ Fin.ofNat 3 n = b := by decide +kernel
    simp only [OneSide.shift,hj,↓reduceIte,he,(ix g k).1,(ix g k).2]
  rw [read,he]
  constructor
  · intro eq
    obtain ⟨rfl,rfl⟩ := distinct _ _ _ _ _ (Fin.ext eq)
    rfl
  · intro eq
    obtain ⟨rfl,hm⟩ := distinct _ _ _ _ _ (Fin.ext eq)
    have cancel : ∀ x y z : Trit, x + z = y + z → x = y := by decide +kernel
    rw [cancel _ _ _ hm]

theorem tagged {u : State} (valid : GoodEdges u) (x ci e) (w : Word) :
    Same false (tag (run (start u x ci e) w)) (run u w) := by
  have a : Agrees (tag (run (start u x ci e) w)) (run (OneSide.shift u e) w) := by
    intro j hj
    rw [tag,ite_eq_left hj,readPull,readPull,startRing]
    exact Or.imp (pullEdge _ _).mpr (pullCentre _ _).mpr hj
  have act (w : Word) {s t : State} (h : Same false s t) :
      Same false (run s w) (run t w) := by
    induction w generalizing s t with
    | nil => exact h
    | cons m w ih => exact ih (h.turn m)
  apply Same.trans _ (act w (sameShift u valid e).symm)
  refine ⟨fun j hj => a j (.inr hj),fun _ => 0,fun j hj f i => ?_⟩
  rw [a _ (.inl hj),Fin.add_zero]

private theorem bound {s t : State} (hs : ∀ i, s i < 60) (h : Orbit.From (· = s) t) :
    ∀ i, t i < 60 := by
  obtain ⟨g,rfl⟩ := (Symmetry.orbit_iff hs).mp h
  have small : ∀ c (i : Site), Symmetry.col (0,c) i.val < 60 := by decide +kernel
  exact fun i => small g.2 ⟨_,hs (Symmetry.pos g i)⟩

private theorem toRep {s v : State} {j : Label} (hs : ∀ i, s i < 60)
    (h : Orbit.From (· = s) v) (eq : Same false v (seed j)) :
    ∃ t e, Orbit.From (· = s) t ∧ matchesTemplate j e t ∧ representative j e = e := by
  obtain ⟨hc,d,hd⟩ := eq.symm
  have ht : matchesTemplate j (encode d) v := by
    refine ⟨hc,fun q hq => ?_⟩
    obtain ⟨f,i,hp⟩ := Projection.complete false _ ((pullStable false (exampleWord j.val) q).1 hq)
    rw [variantState,variantRead _ _ _ _ _ _ hp.symm,decoded]
    exact ((hd q hq f i).mp (by rw [seed,readPull _,← hp,(cycles _ _ _).2.1])).symm
  by_cases he : representative j (encode d) = encode d
  · exact ⟨_,_,h,ht,he⟩
  have moved := compose h (Symmetry.generated (bound hs h) (toRepresentative j (encode d)))
  refine ⟨_,_,moved,?_,(verified j (encode d)).1⟩
  apply (template_iff ..).mpr
  intro i hi
  obtain ⟨hp,hq⟩ := (verified j (encode d)).2 he i hi
  rw [← hq]
  exact congrArg _ ((template_iff ..).mp ht _ hp)

theorem normalize {v : State} {j : Label} (small : ∀ i, v i < 60)
    (trace : Trace (tag v) false (seed j)) :
    ∃ g k d, Family.required .eleven k = Family.selected .eleven j ∧
      ∀ r f i, let p := Symmetry.pos g (ringSite r f i)
        relevant p ∧ Symmetry.col g (v p) = ringState k (ringSite r f (i + offset d f)) := by
  have hs : ∀ i, tag v i < 60 := by
    intro i
    unfold tag
    split
    · exact small _
    · decide
  obtain ⟨y,hy,raw⟩ := trace.info.2
  obtain ⟨t,e,h,ht,hr⟩ := toRep hs hy raw
  have moved := compose h (Symmetry.generated (bound hs h) (ringSym j e))
  obtain ⟨g,hg⟩ := (Symmetry.orbit_iff hs).mp moved
  refine ⟨g,ringId j e,ringDiff j e,Family.correspondence .eleven j e hr,?_⟩
  intro r f i
  obtain ⟨hp,hq⟩ := (normalized j e hr).2 r f i
  have right : Symmetry.act g (tag v) (ringSite r f i) =
      ringState (ringId j e) (ringSite r f (i + offset (ringDiff j e) f)) := by
    rw [hg,← hq]
    exact congrArg _ ((template_iff ..).mp ht _ hp).symm
  unfold Symmetry.act tag at right
  split at right
  · exact ⟨by assumption,right⟩
  · have lo : ∀ c, Symmetry.col (0,c) 0 < 24 := by decide +kernel
    have hi : ∀ k r f i, 24 ≤ ringState k (ringSite r f i) := by decide +kernel
    exact False.elim ((Nat.not_le_of_gt (lo g.2)) (right.symm ▸ hi _ _ _ _))

/-- Check a gathered word only once. For each lift the raw projection
trace supplies some normalized endpoint. Tagging forces its symmetry
to preserve the selected side, hence its colour action is in the list. -/
theorem enters {s : Labels} {f : Fin 12 → Fin 24 → Gather}
    (hs : s.Valid) (positions : Positions s f)
    (lists : ∀ g, relevant (Symmetry.pos g (ringSite 1 0 0)) → ∃ w, s.rel w = g.2)
    {u : State} (valid : GoodEdges u) {d : Gather} {a : Word} (len : a.length ≤ 10)
    (gather : ∀ i, pull a (tipSite 2 i) = tipSite 2 (d (pc a i)))
    {j : Label} (short : Family.selected .eleven j = true)
    (trace : Trace (run u a) false (seed j))
    (x ci e) (legalStart : legal (start u x ci e)) :
    Entrance s.norm (start u x ci e) (x ∘ d ∘ ci) := by
  have ht := Trace.chain (Trace.raw .start (tagged valid x ci e a)) trace
  obtain ⟨g,k,h,small,rings⟩ := normalize (Symmetry.legal_labels (legal_run legalStart a)) ht
  obtain ⟨w,hw⟩ := lists g (rings 1 0 0).1
  obtain ⟨r,c⟩ := g
  change s.rel w = c at hw
  subst c
  let q : Route := ⟨a,len,d,fun _ => k,fun _ => [w]⟩
  have ok : RouteAction.Rings u q e (r,s.rel w) h := by
    intro t l i
    obtain ⟨hp,he⟩ := rings t l i
    have good : relevant (pull a (Symmetry.pos (r,s.rel w) (ringSite t l i))) :=
      Or.imp (pullEdge a _).mpr (pullCentre a _).mpr hp
    refine ⟨good,?_⟩
    rw [readPull,startRing _ good] at he
    exact he
  obtain ⟨b,hb,ho⟩ := RouteAction.identifies (tips hs positions q gather r w) ok legalStart
  exact ⟨a,k,w,b,len,⟨small.trans short,hb⟩,ho⟩

open ProductGraph

structure Record where
  word : Word
  gather : Nat
  frame : List Gen
  label : Label
  lift : Lift

def Valid (u : State) (z : Record) :=
  z.word.length ≤ 10 ∧ Family.selected .eleven z.label = true ∧
  (∀ i, pull z.word (tipSite 2 i) = tipSite 2 (lookup z.gather (pc z.word i))) ∧
  Agrees (transform z.frame (run u z.word)) (variantState z.label z.lift)

theorem traceOf {u : State} {z : Record} (h : Valid u z) :
    Trace (run u z.word) false (seed z.label) := by
  have frame (w : List Gen) : Trace (run u z.word) false (transform w (run u z.word)) := by
    induction w with
    | nil => exact .start
    | cons k w ih =>
      have a := Trace.frame (gen k) ih
      rw [(by decide +kernel : ∀ g : Gen, exchange (gen g) false = false) k] at a
      exact a
  apply Trace.raw (frame z.frame)
  apply Same.trans _ (variation false (exampleWord z.label.val) z.lift).symm
  refine ⟨fun i hi => h.2.2.2 i (.inr hi),fun _ => 0,fun i hi p b => ?_⟩
  rw [h.2.2.2 i (.inl hi),Fin.add_zero]
  rfl

theorem routes {s : Labels} {f : Fin 12 → Fin 24 → Gather}
    (hs : s.Valid) (positions : Positions s f)
    (lists : ∀ g, relevant (Symmetry.pos g (ringSite 1 0 0)) → ∃ w, s.rel w = g.2)
    {u : State} (valid : GoodEdges u) (t : Table) {p : Plan}
    (words : ∀ d ∈ p.routes, ∃ z : Record, lookup z.gather = d ∧ Valid u z) :
    DeepShort.Routes t p (start u) s.norm := by
  intro d hd x c e
  obtain ⟨z,rfl,h⟩ := words d hd
  exact enters hs positions lists valid h.1 h.2.2.1 h.2.1 (traceOf h) x (t.cornerInv c) e

end Fto.Physical.RouteClass
