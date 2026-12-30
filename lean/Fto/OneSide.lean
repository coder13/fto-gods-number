import Fto.BaseCover

namespace Fto.OneSide
open Projection Fibre

set_option maxHeartbeats 6000000

/-- Exact edge arrangement with the given four independent trit offsets.
Other sites are copied from the representative. -/
def shift (u : State) (e : Algebra.Edge) : State := fun j =>
  if edge j then
    let n := ((0x2b584a931706 : Nat) >>> (4 * (u j - 24))) % 16
    let f := Fin.ofNat 4 (n / 3)
    (piece false f (Fin.ofNat 3 n + Algebra.offset e f)).val
  else u j

private theorem readShift (u : State) (e : Algebra.Edge) (j : Site) (hj : edge j)
    (f : Face) (i : Trit) (h : u j = (piece false f i).val) :
    shift u e j = (piece false f (i + Algebra.offset e f)).val := by
  have inv : ∀ f i, let n := ((0x2b584a931706 : Nat) >>>
      (4 * ((piece false f i).val - 24))) % 16
      Fin.ofNat 4 (n / 3) = f ∧ Fin.ofNat 3 n = i := by decide +kernel
  simp only [shift, hj, ↓reduceIte, h, (inv f i).1, (inv f i).2]

section
variable {ts : List Tile}
variable (ranges : ∀ t ∈ ts, ∀ i, t.state i < 60)
include ranges

private theorem forward (k : Orbit.Generator) {s : State}
    (h : matchesRows ts s) : matchesRows ts (Orbit.act k s) := by
  obtain ⟨t,ht,a,ha⟩ := h
  have stable : ∀ g j, 24 ≤ j.val → 24 ≤ (Orbit.pos g j).val := by decide +kernel
  refine ⟨t,ht,Symmetry.next a k,?_⟩
  rw [Symmetry.next_act (ranges t ht)]
  exact fun i hi => congrArg _ (ha _ (stable k i hi))

private theorem backward (k : Orbit.Generator) {s : State}
    (hs : ∀ i, s i < 60) (h : matchesRows ts (Orbit.act k s)) : matchesRows ts s := by
  have hp : ∀ g : Orbit.Generator, ∀ i, if g.val = 0 ∨ g.val = 2 then
      Orbit.pos g (Orbit.pos g (Orbit.pos g i)) = i else Orbit.pos g (Orbit.pos g i) = i := by
    decide +kernel
  have hc : ∀ g : Orbit.Generator, ∀ i : Site, if g.val = 0 ∨ g.val = 2 then
      Orbit.col g (Orbit.col g (Orbit.col g i.val)) = i.val else
      Orbit.col g (Orbit.col g i.val) = i.val := by decide +kernel
  have he : (if k.val = 0 ∨ k.val = 2 then Orbit.act k (Orbit.act k (Orbit.act k s))
      else Orbit.act k (Orbit.act k s)) = s := by
    funext i
    have p := hp k i
    have c := hc k ⟨s i,hs i⟩
    split <;> rename_i e <;> simp only [e, ↓reduceIte] at p c <;>
      unfold Orbit.act <;> rw [p] <;> exact c
  rw [← he]
  split
  · exact forward ranges k (forward ranges k h)
  · exact forward ranges k h

/-- A change of frame may send the solved state to a different solved
orientation. Keep only the properties used by the joint filter. -/
theorem normalizeRows (P : Projection.Class → Prop)
    {s t : State} (hs : legal s) (hn : ¬ ∃ b, P (canon (b,s)))
    (ht : Orbit.From (· = s) t) :
    (∀ j, t j < 60) ∧
    (∀ j, edge j → ∃ i : Site, edge i ∧ t j = i.val) ∧
    (¬ ∃ b, P (canon (b,t))) ∧ (matchesRows ts t → matchesRows ts s) := by
  induction ht with
  | start h =>
    subst_vars
    exact ⟨Symmetry.legal_labels hs,validEdge hs,hn,id⟩
  | @change v k _ ih =>
    obtain ⟨small,valid,miss,back⟩ := ih
    have range : ∀ g (j : Site), Orbit.col g j.val < 60 := by decide +kernel
    have edgeCol : ∀ g (i : Site), edge i →
        edge (Fin.ofNat 60 (Orbit.col g i.val)) := by decide +kernel
    refine ⟨fun i => range k ⟨_,small (Orbit.pos k i)⟩,?_,?_,fun h => back (backward ranges k small h)⟩
    · intro j hj
      obtain ⟨i,hi,he⟩ := valid _ ((frames k false j).1.mpr hj)
      refine ⟨_,edgeCol k i hi,?_⟩
      rw [Orbit.act,he]
      exact (Nat.mod_eq_of_lt (range k i)).symm
    · rintro ⟨b,hb⟩
      have inv : ∀ g b, exchange g (exchange g b) = b := by decide +kernel
      have eq := sameClass.mpr (Related.frame k (exchange k b) v)
      rw [inv] at eq
      exact miss ⟨_,eq.symm ▸ hb⟩

end

theorem normalizeFor (P : Projection.Class → Prop)
    {s t : State} (hs : legal s) (hn : ¬ ∃ b, P (canon (b,s)))
    (ht : Orbit.From (· = s) t) :
    (∀ j, t j < 60) ∧
    (∀ j, edge j → ∃ i : Site, edge i ∧ t j = i.val) ∧
    (¬ ∃ b, P (canon (b,t))) ∧ (matchesBase t → matchesBase s) := by
  have small : ∀ t ∈ tiles, ∀ i, t.state i < 60 := by decide +kernel
  exact normalizeRows small P hs hn ht

theorem normalize {a : Atlas} (r : Slots.Map a) (choose : Label → Prop)
    {s t : State} (hs : legal s) (hn : ¬ Slots.entrance r choose s)
    (ht : Orbit.From (· = s) t) :
    (∀ j, t j < 60) ∧
    (∀ j, edge j → ∃ i : Site, edge i ∧ t j = i.val) ∧
    (¬ Slots.entrance r choose t) ∧ (matchesBase t → matchesBase s) := by
  exact normalizeFor (fun p => ∃ q j, p = r.atSlot q ∧ a.marked q j ∧
    (a.depth q ≤ 9 ∨ (a.depth q = 10 ∧ choose j))) hs hn ht

theorem exactEdges {u t : State} (h : Same false u t)
    (valid : ∀ j, edge j → ∃ i : Site, edge i ∧ t j = i.val) :
    ∃ e, sameEdges (shift u e) t := by
  obtain ⟨_,d,hd⟩ := h
  refine ⟨encode d,fun j hj => ?_⟩
  obtain ⟨p,hp,he⟩ := valid j hj
  obtain ⟨f,i,rfl⟩ := Projection.complete false p hp
  have sub : ∀ i a : Trit, i - a + a = i := by decide +kernel
  have hu := (hd j hj f (i - d f)).mpr (by rw [sub]; exact he)
  rw [readShift _ _ _ hj _ _ hu,decoded,sub,he]

/-- Normalize one missing projection and enumerate its 81 exact edge
arrangements. The second projection may now be indexed by the exact edges. -/
theorem filter {a : Atlas} (r : Slots.Map a) (choose : Label → Prop)
    (reps badRight : State → Prop)
    (left : ∀ s, legal s → ¬ Slots.entrance r choose s →
      ∃ a : Symmetry.Index, ∃ u, reps u ∧ Same false u (Symmetry.act a s))
    (right : ∀ t, (∃ v, legal v ∧ Orbit.From (· = v) t) →
      ¬ Slots.entrance r choose t → badRight t)
    (check : ∀ u, reps u → ∀ e : Algebra.Edge, ∀ t,
      sameCentre false u t → sameEdges (shift u e) t → badRight t → matchesBase t) :
    ∀ s, legal s → ¬ Slots.entrance r choose s → matchesBase s := by
  intro s hs hn
  obtain ⟨g,u,hu,h⟩ := left s hs hn
  have hg := Symmetry.generated (Symmetry.legal_labels hs) g
  obtain ⟨_,valid,miss,back⟩ := normalize r choose hs hn hg
  obtain ⟨e,he⟩ := exactEdges h valid
  exact back (check u hu e _ h.1 he (right _ ⟨s,hs,hg⟩ miss))

end Fto.OneSide
