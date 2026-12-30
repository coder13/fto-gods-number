import Fto.EntranceChecks
import Fto.FamilyJoined
import Fto.RawOrbit

namespace Fto.Physical.Family
open Projection
set_option maxHeartbeats 60000000
set_option maxRecDepth 8192

-- Same expression as Join.key, factored to expose the three cyclic offsets.
private def loc (s : State) (n : Nat) :=
  if s 24 = n then 0 else if s 25 = n then 1 else if s 26 = n then 2 else
  if s 27 = n then 3 else if s 28 = n then 4 else if s 29 = n then 5 else
  if s 30 = n then 6 else if s 31 = n then 7 else if s 32 = n then 8 else
  if s 33 = n then 9 else if s 34 = n then 10 else if s 35 = n then 11 else 12

private def code (a b c : Nat) :=
  if a < b ∧ a < c then 256*a+16*b+c else
  if b < c then 256*b+16*c+a else 256*c+16*a+b

private def slots (s : State) (f : Face) (i : Trit) := loc s (piece true f i).val
private def tri (s : State) (f : Face) :=
  code (slots s f 0) (slots s f 1) (slots s f 2)

private theorem formula (s : State) : Join.key s =
    ((tri s 0 * 4096 + tri s 1)*4096 + tri s 2)*4096 + tri s 3 := by rfl

private theorem tie (s : State) (a b : Nat) (h : loc s a = loc s b) (hne : a ≠ b) :
    loc s a = 12 := by
  have get (x : Nat) : loc s x = 12 ∨ s (Fin.ofNat 60 (24 + loc s x)) = x := by
    unfold loc
    (repeat' split) <;> first | apply Or.inr; assumption | exact Or.inl rfl
  rcases get a with ha|ha
  · exact ha
  rw [h] at ha ⊢
  exact (get b).resolve_right fun hb => hne (ha.symm.trans hb)

private theorem cyc (s : State) (f : Face) (i j k : Trit)
    (a : i ≠ j) (b : j ≠ k) (c : k ≠ i) :
    code (slots s f i) (slots s f j) (slots s f k) =
    code (slots s f j) (slots s f k) (slots s f i) := by
  have bound (x : Trit) : slots s f x ≤ 12 := by
    unfold slots loc
    (repeat' split) <;> decide
  have eq (x y : Trit) (h : x ≠ y) : slots s f x = slots s f y → slots s f x = 12 :=
    fun he => tie s _ _ he fun e => h (distinct _ _ _ _ _ (Fin.ext e)).2
  have rotate (x y z : Nat) (hx : x ≤ 12) (hy : y ≤ 12) (hz : z ≤ 12)
      (h : x = y → x = 12) (h' : y = z → y = 12) (h'' : z = x → z = 12) :
      code x y z = code y z x := by
    unfold code
    (repeat' split) <;> omega
  exact rotate _ _ _ (bound i) (bound j) (bound k) (eq i j a) (eq j k b) (eq k i c)

theorem key_same {s t : State} (h : Same true s t) : Join.key s = Join.key t := by
  obtain ⟨_,d,hd⟩ := h
  have agree (f : Face) (i : Trit) : slots s f i = slots t f (i + d f) := by
    unfold slots loc
    simp only [hd 24 (by decide),hd 25 (by decide),hd 26 (by decide),hd 27 (by decide),
      hd 28 (by decide),hd 29 (by decide),hd 30 (by decide),hd 31 (by decide),
      hd 32 (by decide),hd 33 (by decide),hd 34 (by decide),hd 35 (by decide)]
  have each (f : Face) : tri s f = tri t f := by
    unfold tri
    rw [agree,agree,agree]
    have cases3 : ∀ i : Trit, i = 0 ∨ i = 1 ∨ i = 2 := by decide
    rcases cases3 (d f) with h|h|h <;> rw [h]
    · rfl
    · exact (cyc t f 0 1 2 (by decide) (by decide) (by decide)).symm
    · exact cyc t f 2 0 1 (by decide) (by decide) (by decide)
  simp only [formula, each]

/-- One raw projection inclusion. The comparison has no B hash lookup,
corner restriction, or simultaneous condition on the other checkerboard. -/
def OneEntrance : Prop :=
  ∀ s, oriented s → ¬ route .eleven (canon (false,s)) →
    ∃ u, Join.J11.index.first u ∧ ∃ a, Same false (Symmetry.act a u) s

private theorem smallPad : ∀ r ∈ Join.J11.index.reps, ∀ j,
    readSite r.raw j < 60 ∧ (centre true j → readSite r.raw j < 24) := by decide +kernel

private theorem large {s} (hs : oriented s) (b j) (hj : centre b j) : 24 ≤ s j := by
  obtain ⟨r,w,rfl⟩ := toFrame hs
  rw [readPull]
  have frame : ∀ (r : Fin 12) b j, centre b j → 24 ≤ Orbit.frame r j := by decide +kernel
  exact frame r b _ ((pullStable b w j).2 hj)

private theorem track {u z} (hu : ∀ j, centre true j → u j < 24)
    (h : Orbit.From (· = u) z) :
    ∃ b, Related (false,u) (b,z) ∧ ∀ j, centre (!b) j → z j < 24 := by
  induction h with
  | start he => subst_vars; exact ⟨false,.refl _,hu⟩
  | change k _ ih =>
    obtain ⟨b,hb,pad⟩ := ih
    refine ⟨_,hb.trans (.frame k b _),fun j hj => ?_⟩
    have flip : ∀ k b, exchange k (!b) = !(exchange k b) := by decide +kernel
    have hc : ∀ (k : Orbit.Generator) (i : Fin 24), Orbit.col k i.val < 24 := by decide +kernel
    exact hc k ⟨_,pad _ ((frames k (!b) j).2.mpr (by rw [flip]; exact hj))⟩

theorem missing_of_one (h : OneEntrance) : Missing .eleven := by
  constructor
  · intro s hs hn
    have ho : oriented s := ⟨s,hs,.start rfl⟩
    obtain ⟨_,⟨r,hr,rfl⟩,a,ha⟩ := h s ho hn
    obtain ⟨b,rel,pad⟩ := track (fun j => (smallPad r hr j).2)
      (Symmetry.generated (fun j => (smallPad r hr j).1) a)
    cases b
    · obtain ⟨z,hz,hraw⟩ := RawOrbit.lift ((rel.trans (.raw ha)).symm) hs
      obtain ⟨g,rfl⟩ := (Symmetry.orbit_iff (Symmetry.legal_labels hs)).mp hz
      exact ⟨g,_,⟨r,hr,rfl⟩,hraw.symm⟩
    · have low := pad 36 (by decide)
      rw [ha.1 _ (by decide)] at low
      exact False.elim ((Nat.not_lt_of_le (large ho false 36 (by decide))) low)
  · intro t ht hn
    have swap : oriented (Orbit.act 5 t) := by
      obtain ⟨s,hs,ho⟩ := ht
      exact ⟨s,hs,.change 5 ho⟩
    have eq : canon (true,t) = canon (false,Orbit.act 5 t) :=
      sameClass.mpr (.frame 5 true t)
    obtain ⟨_,⟨r,hr,rfl⟩,a,ha⟩ := h _ swap (eq ▸ hn)
    have back : Orbit.act 5 (Orbit.act 5 t) = t := by
      obtain ⟨s,hs,ho⟩ := ht
      have small := (OneSide.normalizeFor (fun _ => False) hs (fun ⟨_,h⟩ => h) ho).1
      have pos : ∀ i, Orbit.pos 5 (Orbit.pos 5 i) = i := by decide +kernel
      have col : ∀ i : Site, Orbit.col 5 (Orbit.col 5 i.val) = i.val := by decide +kernel
      funext i
      unfold Orbit.act
      rw [pos]
      exact col ⟨_,small i⟩
    have hb := RawOrbit.mapSame 5 ha
    rw [back, ← Symmetry.next_act (fun j => (smallPad r hr j).1)] at hb
    let g := Symmetry.next a 5
    change Same true (Symmetry.act g (readSite r.raw)) t at hb
    obtain ⟨v,hv,hc⟩ := second_of_act r hr g (by
      change 24 ≤ Symmetry.act g (readSite r.raw) 45
      rw [hb.1 _ (by decide)]
      exact large ht true _ (by decide))
    refine ⟨v,?_,fun j hj => (hc j hj).trans (hb.1 j hj)⟩
    change v ∈ Join.J11.index.find (Join.key t)
    rw [← key_same hb]
    exact hv

/-- Only one checkerboard census is needed in the eleven-ring reduction. -/
theorem one32 (entrance : OneEntrance) (short : Short .eleven)
    (long : Long .eleven) : upper 32 :=
  joined32 .eleven (missing_of_one entrance) short long

end Fto.Physical.Family
