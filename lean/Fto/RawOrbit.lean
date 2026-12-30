import Fto.Projection
import Fto.Symmetry

namespace Fto.RawOrbit
open Projection

set_option maxHeartbeats 8000000

private theorem overflow (k : Orbit.Generator) {n : Nat} (h : 60 ≤ n) :
    Orbit.col k n = 0 := by
  have high : ∀ g : Orbit.Generator, Orbit.colorMap g.val >>> 480 = 0 := by decide +kernel
  unfold Orbit.col
  rw [show 8*n = 480 + (8*n-480) by omega, Nat.shiftRight_add, high, Nat.zero_shiftRight]

private theorem inject (k : Orbit.Generator) (p : Site) (hp : edge p) (n : Nat) :
    Orbit.col k n = Orbit.col k p.val ↔ n = p.val := by
  have unique : ∀ g (p q : Site), edge p → Orbit.col g q.val = Orbit.col g p.val →
      q.val = p.val := by decide +kernel
  have nz : ∀ g (p : Site), edge p → Orbit.col g p.val ≠ 0 := by decide +kernel
  refine ⟨fun h => ?_,fun h => congrArg _ h⟩
  by_cases hn : n < 60
  · exact unique k p ⟨n,hn⟩ hp h
  · exact False.elim (nz k p hp (h.symm.trans (overflow k (by omega))))

/-- For each output face there is an input face whose triple maps onto it.
A cyclic offset on that triple induces an offset on the output triple. -/
private theorem triples : ∀ k b f, ∃ g, ∀ a : Trit, ∃ c : Trit, ∀ i, ∃ j,
    Orbit.col k (piece b g j).val = (piece (exchange k b) f i).val ∧
    Orbit.col k (piece b g (j+a)).val = (piece (exchange k b) f (i+c)).val := by
  decide +kernel

theorem mapSame (k : Orbit.Generator) {b s t} (h : Same b s t) :
    Same (exchange k b) (Orbit.act k s) (Orbit.act k t) := by
  obtain ⟨hc,d,hd⟩ := h
  refine ⟨fun i hi => congrArg _ (hc _ ((frames k b i).2.mpr hi)),?_⟩
  have per (f : Face) : ∃ c : Trit, ∀ l, edge l → ∀ i,
      Orbit.act k s l = (piece (exchange k b) f i).val ↔
      Orbit.act k t l = (piece (exchange k b) f (i+c)).val := by
    obtain ⟨g,hg⟩ := triples k b f
    obtain ⟨c,hc⟩ := hg (d g)
    refine ⟨c,fun l hl i => ?_⟩
    obtain ⟨j,hj,hj'⟩ := hc i
    rw [← hj, ← hj',Orbit.act,Orbit.act,inject k _ (cycles _ _ _).1,
      inject k _ (cycles _ _ _).1]
    exact hd _ ((frames k b l).1.mpr hl) g j
  exact ⟨fun f => Classical.choose (per f), fun l hl f => Classical.choose_spec (per f) l hl⟩

private def back (k : Orbit.Generator) (s : State) :=
  if k.val = 0 ∨ k.val = 2 then Orbit.act k (Orbit.act k s) else Orbit.act k s

private def backPos (k : Orbit.Generator) (i : Site) :=
  if k.val = 0 ∨ k.val = 2 then Orbit.pos k (Orbit.pos k i) else Orbit.pos k i

private theorem inversePos : ∀ k i, Orbit.pos k (backPos k i) = i := by decide +kernel

private theorem cancel (k : Orbit.Generator) (s : State) (i : Site) (h : s i < 60) :
    back k (Orbit.act k s) i = s i := by
  have hc : ∀ g : Orbit.Generator, ∀ j : Site, if g.val = 0 ∨ g.val = 2 then
      Orbit.col g (Orbit.col g (Orbit.col g j.val)) = j.val else
      Orbit.col g (Orbit.col g j.val) = j.val := by decide +kernel
  have p := inversePos k i
  have c := hc k ⟨s i,h⟩
  unfold backPos at p
  unfold back
  split <;> rename_i e <;> simp only [e, ↓reduceIte] at p c <;>
    unfold Orbit.act <;> rw [p] <;> exact c

private theorem backSame (k : Orbit.Generator) {b s t} (h : Same (exchange k b) s t) :
    Same b (back k s) (back k t) := by
  have invol : ∀ g b, exchange g (exchange g b) = b := by decide +kernel
  have h' := mapSame k h
  rw [invol] at h'
  unfold back
  split
  · rename_i e
    have eq := (by decide +kernel : ∀ g : Orbit.Generator, ∀ c, g.val = 0 ∨ g.val = 2 → exchange g c = c) k b e
    exact eq ▸ mapSame k h'
  · exact h'

private theorem boundStep (k : Orbit.Generator) {s : State} (hs : ∀ i, s i < 60) :
    ∀ i, Orbit.act k s i < 60 :=
  fun i => (by decide +kernel : ∀ g (j : Site), Orbit.col g j.val < 60)
    k ⟨_,hs (Orbit.pos k i)⟩

theorem undo {s t : State} {n : Nat} (hs : legal s)
    (h : Orbit.From (· = s) t) (ht : within t n) : within s n := by
  suffices (∀ i, t i < 60) ∧ (within t n → within s n) from this.2 ht
  clear ht
  induction h with
  | start he => subst_vars; exact ⟨Symmetry.legal_labels hs,id⟩
  | @change v k _ ih =>
    refine ⟨boundStep k ih.1,fun hv => ih.2 ?_⟩
    have hb : within (back k (Orbit.act k v)) n := by
      unfold back
      split
      · exact Orbit.preserves k (Orbit.preserves k hv)
      · exact Orbit.preserves k hv
    rwa [show back k (Orbit.act k v) = v from funext fun i => cancel k v i (ih.1 i)] at hb

private def Good (s : State) :=
  (∀ j, edge j → ∃ i : Site, edge i ∧ s j = i.val) ∧
  ∀ b j, centre b j → 24 ≤ s j ∧ s j < 60

private theorem goodLegal {s : State} (hs : legal s) : Good s := by
  refine ⟨validEdge hs,?_⟩
  obtain ⟨w,rfl⟩ := hs
  have labels : ∀ b j, centre b j → 24 ≤ solved j ∧ solved j < 60 := by decide +kernel
  intro b j hj
  rw [readPull]
  exact labels b _ ((pullStable b w j).2 hj)

private theorem goodStep (k : Orbit.Generator) {s} (h : Good s) :
    Good (Orbit.act k s) := by
  have range : ∀ g (i : Site), 24 ≤ i.val → 24 ≤ Orbit.col g i.val ∧
      Orbit.col g i.val < 60 := by decide +kernel
  have edgeCol : ∀ g (i : Site), edge i →
      edge (Fin.ofNat 60 (Orbit.col g i.val)) := by decide +kernel
  constructor
  · intro j hj
    obtain ⟨i,hi,he⟩ := h.1 _ ((frames k false j).1.mpr hj)
    refine ⟨_,edgeCol k i hi,?_⟩
    rw [Orbit.act,he]
    exact (Nat.mod_eq_of_lt (range k i hi.1).2).symm
  · intro b j hj
    have inv : ∀ g b, exchange g (exchange g b) = b := by decide +kernel
    have hc := h.2 _ _ ((frames k (exchange k b) j).2.mpr (by rw [inv]; exact hj))
    exact range k ⟨_,hc.2⟩ hc.1

private theorem goodOrbit {s t} (hs : Good s) (h : Orbit.From (· = s) t) : Good t := by
  induction h with
  | start he => exact he.symm ▸ hs
  | change k _ ih => exact goodStep k ih

private theorem nonzero {s t b} (hs : Good s) (h : Same b s t) (j : Site)
    (hj : edge j ∨ centre b j) : t j ≠ 0 := by
  rcases hj with he | hc
  · obtain ⟨i,hi,eq⟩ := hs.1 j he
    obtain ⟨f,a,rfl⟩ := complete b i hi
    obtain ⟨_,d,hd⟩ := h
    rw [(hd j he f a).mp eq]
    have := (cycles b f (a + d f)).1.1
    omega
  · rw [← h.1 j hc]
    have := (hs.2 b j hc).1
    omega

private theorem reverseStep (k : Orbit.Generator) {s t b} (hs : Good s)
    (h : Same (exchange k b) s (Orbit.act k t)) : Same b (back k s) t := by
  have small (j : Site) (hj : edge j ∨ centre b j) : t j < 60 := by
    have p := frames k b (backPos k j)
    rw [inversePos] at p
    have hne := nonzero hs h (backPos k j) (hj.imp p.1.mp p.2.mp)
    rw [Orbit.act,inversePos] at hne
    exact Nat.lt_of_not_ge (fun hh => hne (overflow k hh))
  apply Same.trans (backSame k h)
  refine ⟨fun i hi => cancel k t i (small i (.inr hi)),fun _ => 0,fun j hj f i => ?_⟩
  rw [cancel k t j (small j (.inl hj)),Fin.add_zero]

private def Lifts (x y : Point) := ∀ u, Good u → Same x.1 u x.2 →
    ∃ t, Orbit.From (· = u) t ∧ Same y.1 t y.2

private theorem compose {x y z : Point} (h : Lifts x y) (g : Lifts y z) : Lifts x z := by
  intro u hu hx
  obtain ⟨v,hv,hy⟩ := h u hu hx
  obtain ⟨t,ht,hz⟩ := g v (goodOrbit hu hv) hy
  refine ⟨t,?_,hz⟩
  clear hz
  induction ht with
  | start he => exact he.symm ▸ hv
  | change k _ ih => exact .change k ih

private theorem both {x y : Point} (h : Related x y) : Lifts x y ∧ Lifts y x := by
  induction h with
  | raw h =>
    exact ⟨fun u _ hu => ⟨u,.start rfl,Same.trans hu h⟩,
      fun u _ hu => ⟨u,.start rfl,Same.trans hu (Same.symm h)⟩⟩
  | frame k b s =>
    refine ⟨fun u _ hu => ⟨_,.change k (.start rfl),mapSame k hu⟩,?_⟩
    intro u hgood hu
    refine ⟨back k u,?_,reverseStep k hgood hu⟩
    unfold back
    split
    · exact .change k (.change k (.start rfl))
    · exact .change k (.start rfl)
  | symm _ ih => exact ih.symm
  | trans _ _ i j => exact ⟨compose i.1 j.1,compose j.2 i.2⟩

/-- Any path through raw projections and frame changes starting at a legal
state can be put into a single orbit change followed by one raw equivalence.
Intermediate points need not be legal or have bounded corner labels. -/
theorem lift {x y : Point} (h : Related x y) (hs : legal x.2) :
    ∃ t, Orbit.From (· = x.2) t ∧ Same y.1 t y.2 :=
  (both h).1 x.2 (goodLegal hs) (Same.refl _ _)

end Fto.RawOrbit
