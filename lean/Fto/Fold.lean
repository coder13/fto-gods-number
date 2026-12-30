import Fto.Representatives
import Fto.Canonical
import Fto.CornerKey
import Fto.CornerTable

namespace Fto.Fold
open Fibre Physical

set_option maxHeartbeats 12000000
set_option maxRecDepth 8192

private theorem bounded (k : Orbit.Generator) {s : State} (h : ∀ j, s j < 60) :
    ∀ j, Orbit.act k s j < 60 :=
  fun j => (by decide +kernel : ∀ g (i : Site), Orbit.col g i.val < 60)
    k ⟨_,h (Orbit.pos k j)⟩

private theorem moveBase (k : Orbit.Generator) {s t : State} (h : sameBase s t) :
    sameBase (Orbit.act k s) (Orbit.act k t) :=
  fun i hi => congrArg _ (h _ ((by decide +kernel :
    ∀ g (j : Site), 24 ≤ j.val → 24 ≤ (Orbit.pos g j).val) k i hi))

private theorem rewind (k : Orbit.Generator) {t : State} (h : ∀ j, t j < 60) :
    (if k.val = 0 ∨ k.val = 2 then Orbit.act k (Orbit.act k (Orbit.act k t))
      else Orbit.act k (Orbit.act k t)) = t := by
  have hp : ∀ g : Orbit.Generator, ∀ i, if g.val = 0 ∨ g.val = 2 then
      Orbit.pos g (Orbit.pos g (Orbit.pos g i)) = i else Orbit.pos g (Orbit.pos g i) = i := by
    decide +kernel
  have hc : ∀ g : Orbit.Generator, ∀ i : Site, if g.val = 0 ∨ g.val = 2 then
      Orbit.col g (Orbit.col g (Orbit.col g i.val)) = i.val else
      Orbit.col g (Orbit.col g i.val) = i.val := by decide +kernel
  funext i
  have p := hp k i
  have c := hc k ⟨_,h i⟩
  split <;> rename_i e <;> simp only [e, ↓reduceIte] at p c <;>
    unfold Orbit.act <;> rw [p] <;> exact c

/-- Reverse a sequence of base symmetries on the actual input.
The placeholder corners of the stored row are never used. -/
private theorem align {b t : State} (hb : ∀ j, b j < 60) (h : Orbit.From (· = b) t) :
    (∀ j, t j < 60) ∧ ∀ s, sameBase s t → ∃ u, Orbit.From (· = s) u ∧ sameBase u b := by
  induction h with
  | start eq => subst_vars; exact ⟨hb,fun s hs => ⟨s,.start rfl,hs⟩⟩
  | @change t k _ ih =>
    refine ⟨bounded k ih.1,fun s hs => ?_⟩
    have rev := rewind k ih.1
    split at rev
    · have m := moveBase k (moveBase k hs)
      rw [rev] at m
      obtain ⟨u,hu,he⟩ := ih.2 _ m
      exact ⟨u,compose (.change k (.change k (.start rfl))) hu,he⟩
    · have m := moveBase k hs
      rw [rev] at m
      obtain ⟨u,hu,he⟩ := ih.2 _ m
      exact ⟨u,compose (.change k (.start rfl)) hu,he⟩

private theorem rotateFixed {u : State} (hu : oriented u) :
    ∃ r : Symmetry.Rotation, Canonical.fixed (Symmetry.act (r,0) u) := by
  obtain ⟨w,hw⟩ := framedCorners (toFrame hu)
  obtain ⟨r,hr,_⟩ := Canonical.unique (s := run solved w) ⟨w,rfl⟩ 0
  refine ⟨r,fun i => Eq.trans ?_ (hr i)⟩
  have pos : ∀ (a : Symmetry.Rotation) (j : Fin 4),
      (Symmetry.pos (a,0) (Fin.ofNat 60 j.val)).val < 24 := by decide +kernel
  exact congrArg (Symmetry.col (r,0)) (hw _ (pos r i)).symm

private theorem rowOfFrame {t : State} (h : framed t) :
    ∃ i, sameCorners t (Fibre.corner i) := by
  obtain ⟨r,w,rfl⟩ := h
  obtain ⟨_,⟨i,rfl⟩,hi⟩ := table.frame r
  suffices ∀ (w : List Move) (s : State) i, sameCorners s (Fibre.corner i) →
      ∃ j, sameCorners (run s w) (Fibre.corner j) from this w _ i hi
  intro v
  induction v with
  | nil => exact fun s j hj => ⟨j,hj⟩
  | cons m v ih =>
    intro s j hj
    obtain ⟨_,⟨l,rfl⟩,hl⟩ := table.closed _ ⟨j,rfl⟩ m
    have hc : ∀ a (p : Site), p.val < 24 → (src a p).val < 24 := by decide +kernel
    exact ih (step s m) l fun p hp => (hj _ (hc m p hp)).trans (hl p hp)

open Sliced
private def chosen := choose (choose (ones 11520) 0 (mask 11520 (cornerRows 1) 4))
    0 (mask 11520 (cornerRows 0) 0)

private theorem selection : chosen = ones 1920 ^^^ ones 960 := by decide +kernel

private theorem repeatByte {i n : Nat} (hi : i < n) : byte (ones n) i = 1 := by
  simpa only [Nat.mul_one] using byte_repeat hi (by decide : 1 < 256)

set_option exponentiation.threshold 100000 in
private theorem interval : ∀ i : Fin 11520,
    (∀ j : Fin 4, Fibre.corner i (Fin.ofNat 60 j.val) = solved (Fin.ofNat 60 j.val)) →
    960 ≤ i.val ∧ i.val < 1920 := by
  intro i fixed
  have a : byte (cornerRows 0) i.val = 0 := fixed 0
  have b : byte (cornerRows 1) i.val = 4 := fixed 1
  have h : byte chosen i.val = 1 := by
    rw [chosen, byte_choose i.isLt (by decide), ite_eq_left a,
      byte_choose i.isLt (by decide), ite_eq_left b, repeatByte i.isLt]
  rw [selection] at h
  constructor
  · apply Nat.le_of_not_lt
    intro hi
    rw [byte_xor, repeatByte (by omega), repeatByte (by omega)] at h
    exact absurd h (by decide)
  · apply Nat.lt_of_not_ge
    intro hi
    have high : ones 1920 ^^^ ones 960 < 2^(8*i.val) :=
      Nat.lt_of_lt_of_le (by decide +kernel : ones 1920 ^^^ ones 960 < 2^(8*1920))
        (Nat.pow_le_pow_right (by decide) (by omega))
    rw [byte,Nat.shiftRight_eq_div_pow,Nat.div_eq_of_lt high] at h
    exact absurd h (by decide)

def canonicalCorner (i : Fin 960) := Fibre.corner ⟨960+i.val,by omega⟩

def Retained (b : State) (n : Nat) :=
  ∀ r : Symmetry.Rotation, ∀ i : Fin 960,
    within (join (Symmetry.act (r,0) b) (canonicalCorner i)) n

/-- For any bound, check just twelve rotations of a noncorner representative,
with 960 corner assignments per rotation. Every matching legal input in all
576 frames inherits the bound, including rows with a nontrivial stabilizer. -/
theorem expand {s b : State} {n : Nat} (hs : legal s) (hb : ∀ j, b j < 60)
    (done : Retained b n) (a : Symmetry.Index) (matchBase : sameBase s (Symmetry.act a b)) :
    within s n := by
  obtain ⟨u,hu,m⟩ := (align hb (Symmetry.generated hb a)).2 s matchBase
  obtain ⟨r,hr⟩ := rotateFixed ⟨s,hs,hu⟩
  have small := (OneSide.normalizeFor (fun _ => False) hs (fun ⟨_,h⟩ => h) hu).1
  have ho := compose hu (Symmetry.generated small (r,0))
  apply RawOrbit.undo hs ho
  obtain ⟨i,hi⟩ := rowOfFrame (toFrame ⟨s,hs,ho⟩)
  have limits := interval i fun j =>
    (hi (Fin.ofNat 60 j.val) (by rw [Fin.val_ofNat, Nat.mod_eq_of_lt (by omega)]; omega)).symm.trans (hr j)
  let k : Fin 960 := ⟨i.val-960,by omega⟩
  have eq : canonicalCorner k = Fibre.corner i := by
    unfold canonicalCorner
    exact congrArg Fibre.corner (Fin.ext (by dsimp [k]; omega))
  have base : ∀ (r : Symmetry.Rotation) (p : Site),
      24 ≤ p.val → 24 ≤ (Symmetry.pos (r,0) p).val := by decide +kernel
  have he : join (Symmetry.act (r,0) b) (canonicalCorner k) = Symmetry.act (r,0) u := by
    funext p
    rw [eq]
    unfold join
    split
    · exact (hi _ ‹_›).symm
    · exact congrArg (Symmetry.col (r,0)) (m _ (base r p (by omega))).symm
  rw [← he]
  exact done r k

end Fto.Fold
