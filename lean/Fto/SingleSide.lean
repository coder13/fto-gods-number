import Fto.AllShapes
import Fto.EntranceStep

namespace Fto.Physical.SingleSide
open Projection

/-- Duplicate representatives are harmless. The rank only budgets the
shallow descent, and need not be the shortest distance. -/
structure Graph where
  rep : Slot → State
  rank : Slot → Fin 12

def Graph.atSlot (g : Graph) (q : Slot) := canon (false,g.rep q)

/-- This can be checked with one successor index for each move on each
representative. No inverse to the slot map is required. -/
structure Closed (g : Graph) : Prop where
  start : ∃ q, canon (false,solved) = g.atSlot q
  stepOK : ∀ q m, ∃ r, canon (false,step (g.rep q) m) = g.atSlot r

variable {g : Graph}

theorem covered (h : Closed g) {s} (hs : legal s) :
    ∃ q, canon (false,s) = g.atSlot q := by
  obtain ⟨w,rfl⟩ := hs
  suffices ∀ t q, canon (false,t) = g.atSlot q →
      ∃ r, canon (false,run t w) = g.atSlot r by
    obtain ⟨q,hq⟩ := h.start
    exact this _ q hq
  induction w with
  | nil => exact fun _ q eq => ⟨q,eq⟩
  | cons m w ih =>
    intro t q eq
    obtain ⟨n,hn⟩ := (sameClass.mp eq).both.1 m
    obtain ⟨r,hr⟩ := h.stepOK q n
    exact ih (step t m) r ((sameClass.mpr hn).trans hr)

/-- A single downhill move suffices. There is no label mask propagation. -/
def Descent (g : Graph) : Prop :=
  ∀ q, (g.rank q).val ≤ 9 → (∃ j, g.atSlot q = target j) ∨
    ∃ m r, canon (false,step (g.rep q) m) = g.atSlot r ∧ (g.rank r).val < (g.rank q).val

theorem shallow (h : Descent g) (q : Slot) (low : (g.rank q).val ≤ 9) :
    ∃ j n, n ≤ (g.rank q).val ∧ Path n (g.atSlot q) (target j) := by
  rcases h q low with ⟨j,hj⟩ | ⟨m,r,hr,lt⟩
  · exact ⟨j,0,Nat.zero_le _,hj ▸ Path.stop _⟩
  obtain ⟨j,n,hn,path⟩ := shallow h r (by omega)
  exact ⟨j,n+1,by omega,.more ⟨(false,g.rep q),m,rfl,hr⟩ path⟩
termination_by (g.rank q).val

/-- Only one raw checkerboard and its 81 exact edge lifts are fixed.
The other centres and corners may vary. A symmetry can change the solved
frame, so the normalized state is only assumed oriented. -/
def Fibre32 (u : State) : Prop :=
  ∀ e : Algebra.Edge, ∀ t, oriented t → sameCentre false u t →
    sameEdges (OneSide.shift u e) t → within t 32

theorem deep {s u} {b : Side} (hs : legal s) (eq : canon (b,s) = canon (false,u))
    (done : Fibre32 u) : within s 32 := by
  obtain ⟨t,ho,raw⟩ := RawOrbit.lift (sameClass.mp eq) hs
  have valid := (OneSide.normalizeFor (fun _ => False) hs (fun ⟨_,h⟩ => h) ho).2.1
  obtain ⟨e,he⟩ := OneSide.exactEdges raw.symm valid
  exact RawOrbit.undo hs ho (done e t ⟨s,hs,ho⟩ raw.symm.1 he)

/-- Interface to the uniform and refined slot tests. A coordinate decoder
may return a legal start in a different frame, provided it exhibits the
orbit change from that start to the actual normalized state. -/
theorem ofStarts {u : State} {t : Uniform.Table} {state : Refinement.Start}
    (decode : ∀ e : Algebra.Edge, ∀ v, oriented v → sameCentre false u v →
      sameEdges (OneSide.shift u e) v →
      ∃ x c i, let s := state x (t.cornerInv c) i
               legal s ∧ Orbit.From (· = s) v)
    (test : ∀ x c i, legal (state x (t.cornerInv c) i) →
      within (state x (t.cornerInv c) i) 32) : Fibre32 u := by
  intro e v hv hc he
  obtain ⟨x,c,i,hs,ho⟩ := decode e v hv hc he
  exact Orbit.expand (fun _ h => h.symm ▸ test x c i hs) _ ho

theorem reduce32 (closed : Closed g) (desc : Descent g)
    (base : ∀ j s, legal s → canon (false,s) = target j → within s 23)
    (ten : ∀ q, (g.rank q).val = 10 → Fibre32 (g.rep q))
    (eleven : ∀ q, (g.rank q).val = 11 → Fibre32 (g.rep q)) : upper 32 := by
  intro s hs
  obtain ⟨q,eq⟩ := covered closed hs
  by_cases low : (g.rank q).val ≤ 9
  · obtain ⟨j,n,hn,path⟩ := shallow desc q low
    obtain ⟨w,hw,hit⟩ := realize path false s eq
    exact prepend (base j _ (legal_run hs w) hit) (by omega)
  apply deep hs eq
  by_cases h : (g.rank q).val = 10
  · exact ten q h
  exact eleven q (by omega)

/-- For the alternative using the checked join, keep the direction of
the frame witnesses. Only forward changes and raw equality are needed. -/
inductive Trace (u : State) : Side → State → Prop
  | start : Trace u false u
  | frame {b v} (k : Orbit.Generator) : Trace u b v → Trace u (exchange k b) (Orbit.act k v)
  | raw {b v w} : Trace u b v → Same b v w → Trace u b w

theorem Trace.chain {u v w b} (h : Trace u false v) (k : Trace v b w) :
    Trace u b w := by
  induction k with
  | start => exact h
  | frame g _ ih => exact .frame g ih
  | raw _ he ih => exact .raw ih he

theorem Trace.move {u v b} (h : Trace u b v) (m : Move) :
    ∃ n, Trace (step u n) b (step v m) := by
  induction h generalizing m with
  | start => exact ⟨m,.start⟩
  | raw _ he ih =>
    obtain ⟨n,hn⟩ := ih m
    exact ⟨n,.raw hn (he.turn m)⟩
  | @frame b v k _ ih =>
    obtain ⟨l,rfl⟩ := onto k m
    obtain ⟨n,hn⟩ := ih l
    have eq : Orbit.act k (step v l) = step (Orbit.act k v) (Orbit.mv k l) := Orbit.equiv k v [l]
    exact ⟨n,eq ▸ Trace.frame k hn⟩

theorem Trace.info {u v b} (h : Trace u b v) :
    Related (false,u) (b,v) ∧ ∃ z, Orbit.From (· = u) z ∧ Same b z v := by
  induction h with
  | start => exact ⟨.refl _,_,.start rfl,.refl _ _⟩
  | frame k _ ih =>
    obtain ⟨rel,z,hz,raw⟩ := ih
    exact ⟨rel.trans (.frame k _ _),_,.change k hz,RawOrbit.mapSame k raw⟩
  | raw _ he ih =>
    obtain ⟨rel,z,hz,raw⟩ := ih
    exact ⟨rel.trans (.raw he),z,hz,raw.trans he⟩

structure Checked (g : Graph) : Prop where
  start : ∃ q, Trace (g.rep q) false solved
  stepOK : ∀ q m, ∃ r, Trace (g.rep r) false (step (g.rep q) m)
  eleven : ∀ q, (g.rank q).val = 11 → ∃ u, Join.J11.index.first u ∧ Trace u false (g.rep q)

theorem traced (h : Checked g) {s} (hs : legal s) (b : Side) :
    ∃ q, Trace (g.rep q) b s := by
  obtain ⟨w,rfl⟩ := hs
  have init : ∃ q, Trace (g.rep q) b solved := by
    obtain ⟨q,hq⟩ := h.start
    cases b
    · exact ⟨q,hq⟩
    have eq : Orbit.act 5 solved = solved := funext (by decide +kernel : ∀ i, Orbit.act 5 solved i = solved i)
    have ht := Trace.frame 5 hq
    rw [eq] at ht
    exact ⟨q,ht⟩
  suffices ∀ t q, Trace (g.rep q) b t → ∃ r, Trace (g.rep r) b (run t w) by
    obtain ⟨q,hq⟩ := init
    exact this _ q hq
  induction w with
  | nil => exact fun _ q hq => ⟨q,hq⟩
  | cons m w ih =>
    intro t q hq
    obtain ⟨n,hn⟩ := hq.move m
    obtain ⟨r,hr⟩ := h.stepOK q n
    exact ih _ r (hr.chain hn)

def Listed (b : Side) (s : State) := ∃ u, Join.J11.index.first u ∧ Trace u b s

set_option maxHeartbeats 6000000 in
theorem joined {s} (hs : legal s) (listed : ∀ b, Listed b s) : within s 32 := by
  obtain ⟨u,hu,ha⟩ := listed false
  obtain ⟨t,ho,raw⟩ := RawOrbit.lift ha.info.1.symm hs
  have both : ∀ b, Listed b t := by
    clear raw
    induction ho with
    | start he => exact he.symm ▸ listed
    | change k _ ih =>
      intro b
      obtain ⟨v,hv,h⟩ := ih (exchange k b)
      have inv : ∀ g b, exchange g (exchange g b) = b := by decide +kernel
      exact ⟨v,hv,by simpa only [inv] using Trace.frame k h⟩
  obtain ⟨_,valid,_,back⟩ := OneSide.normalizeRows Fibre.combinedRange (fun _ => False)
    hs (fun ⟨_,h⟩ => h) ho
  obtain ⟨e,he⟩ := OneSide.exactEdges raw.symm valid
  apply Fibre.directAll hs
  apply back
  apply Join.Index.correct (Family.verifiedJoin .eleven) u hu e t raw.symm.1 he
  obtain ⟨_,⟨r,hr,rfl⟩,trace⟩ := both true
  obtain ⟨z,hz,hb⟩ := trace.info.2
  have small : ∀ r ∈ Join.J11.index.reps, ∀ i, readSite r.raw i < 60 := by decide +kernel
  obtain ⟨a,rfl⟩ := (Symmetry.orbit_iff (small r hr)).mp hz
  have large : 24 ≤ t 45 := by
    obtain ⟨f,w,rfl⟩ := toFrame ⟨s,hs,ho⟩
    rw [readPull]
    have big : ∀ (f : Fin 12) j, centre true j → 24 ≤ Orbit.frame f j := by decide +kernel
    exact big _ _ ((pullStable true w 45).2 (by decide))
  obtain ⟨v,hv,hc⟩ := Family.second_of_act r hr a (by rw [hb.1 _ (by decide)]; exact large)
  refine ⟨v,?_,fun j hj => (hc j hj).trans (hb.1 j hj)⟩
  change v ∈ Join.J11.index.find (Join.key t)
  rw [← Family.key_same hb]
  exact hv

/-- Reuse the same classifier on both sides. Only rank eleven needs
inclusion in the checked join. No ten-turn endpoint selection is used. -/
theorem joined32 (check : Checked g) (desc : Descent g)
    (base : ∀ j b s, legal s → canon (b,s) = target j → within s 23)
    (ten : ∀ q, (g.rank q).val = 10 → Fibre32 (g.rep q)) : upper 32 := by
  intro s hs
  apply Classical.byContradiction
  intro bad
  apply bad
  apply joined hs
  intro b
  obtain ⟨q,hq⟩ := traced check hs b
  have eq := sameClass.mpr hq.info.1.symm
  by_cases low : (g.rank q).val ≤ 9
  · obtain ⟨j,n,hn,path⟩ := shallow desc q low
    obtain ⟨w,hw,hit⟩ := realize path b s eq
    exact False.elim (bad (prepend (base j _ _ (legal_run hs w) hit) (by omega)))
  by_cases h : (g.rank q).val = 10
  · exact False.elim (bad (deep hs eq (ten q h)))
  obtain ⟨u,hu,ht⟩ := check.eleven q (by omega)
  exact ⟨u,hu,ht.chain hq⟩

end Fto.Physical.SingleSide
