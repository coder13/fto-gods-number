import Fto.Fibre
import Fto.CornerRows
import Fto.CornerNetwork

/-! Each corner site is a column of 11520 bytes. For each move a Beneš network
routes those columns to their moved values. The generator supplies only masks.
The same source lane works for all columns because a stage chooses its input
independently of the data. The extra column of ones excludes padding lanes.

The bound 49152 accommodates the largest initial index plus the sum of all
stage distances. It is checked by `good`, so no routing algorithm or permutation
property is assumed. Closure needs only one source per output. -/
namespace Fto.Fibre
open Sliced

private abbrev Stage := Nat × Nat

private def shuffle (x : Nat) (a : Stage) :=
  choose (choose x (x >>> (8*a.1)) (mask 49152 a.2 0))
    (x <<< (8*a.1)) (mask 49152 (a.2 <<< (8*a.1)) 0)

private def cost (w : List Stage) := (w.map Prod.fst).sum

private theorem right (x i d : Nat) :
    byte (x >>> (8*d)) i = byte x (i+d) := by
  simp only [byte, ← Nat.shiftRight_add, Nat.mul_add, Nat.add_comm (8*d)]

private theorem left (x i d : Nat) :
    byte (x <<< (8*d)) i = if d ≤ i then byte x (i-d) else 0 := by
  split
  · obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le ‹d ≤ i›
    simp only [byte, Nat.mul_add, Nat.shiftRight_add, Nat.add_sub_cancel_left]
    simp only [Nat.shiftRight_eq_div_pow,
      Nat.shiftLeft_eq, Nat.mul_div_cancel _ (Nat.two_pow_pos _)]
  · apply Nat.eq_of_testBit_eq
    intro j
    simp only [byte, show 256 = 2^8 from rfl, Nat.testBit_mod_two_pow,
      Nat.testBit_shiftRight, Nat.testBit_shiftLeft, Nat.zero_testBit]
    by_cases h : j < 8
    · simp [h,show ¬ 8*d ≤ 8*i+j by omega]
    · simp [h]

private theorem source (w : List Stage) (i : Nat) (hi : i + cost w < 49152) :
    ∃ j, ∀ x, byte (w.foldr (fun a y => shuffle y a) x) i = byte x j := by
  induction w generalizing i with
  | nil => exact ⟨i,fun _ => rfl⟩
  | cons a w ih =>
    simp only [cost,List.map_cons,List.sum_cons] at hi
    change i + (a.1 + cost w) < 49152 at hi
    have lt : i < 49152 := by omega
    simp only [List.foldr_cons,shuffle,
      byte_choose lt (by decide : 0 < 256),left,right]
    by_cases he : a.1 ≤ i
    · simp only [he, ↓reduceIte]
      split
      · split
        · exact ih i (by omega)
        · exact ih (i+a.1) (by omega)
      · exact ih (i-a.1) (by omega)
    · simp only [he, ↓reduceIte]
      split
      · exact ih i (by omega)
      · exact ih (i+a.1) (by omega)

private def route (w : List Stage) (x : Nat) := w.foldr (fun a y => shuffle y a) x

private def good (w : List Stage) (m : Move) : Prop :=
  cost w ≤ 37632 ∧ route w (ones 11520) = ones 11520 ∧
    ∀ p : Fin 24, route w (cornerRows p.val) =
      cornerRows (src m (Fin.ofNat 60 p.val)).val

private theorem high {x i : Nat} (h : x < 2^(8*i)) : byte x i = 0 := by
  simp [byte,Nat.shiftRight_eq_div_pow,Nat.div_eq_of_lt h]

set_option exponentiation.threshold 100000
private theorem closed {w : List Stage} {m : Move} (h : good w m) (i : Fin 11520) :
    ∃ j, sameCorners (step (corner i) m) (corner j) := by
  obtain ⟨hc,ho,hp⟩ := h
  obtain ⟨j,hj⟩ := source w i.val (by omega)
  change ∀ x, byte (route w x) i.val = byte x j at hj
  have hbound : j < 11520 := by
    have eq := hj (ones 11520)
    rw [ho] at eq
    have hi := byte_repeat i.isLt (by decide : 1 < 256)
    rw [Nat.mul_one,eq] at hi
    apply Classical.byContradiction
    intro hn
    have hlt : ones 11520 < 2^(8*j) := Nat.lt_of_lt_of_le
      (by decide +kernel : ones 11520 < 2^(8*11520))
      (Nat.pow_le_pow_right (by decide) (by omega))
    unfold byte at hi
    exact absurd ((high hlt).symm.trans hi) (by decide)
  refine ⟨⟨j,hbound⟩,fun p hlt => ?_⟩
  have eq := hp ⟨p.val,hlt⟩
  change route w (cornerRows p.val) = cornerRows (src m (Fin.ofNat 60 p.val)).val at eq
  rw [show Fin.ofNat 60 p.val = p from Fin.ext (Nat.mod_eq_of_lt p.isLt)] at eq
  change byte (cornerRows (src m p).val) i.val = byte (cornerRows p.val) j
  rw [←eq,hj]

set_option maxRecDepth 8192
set_option maxHeartbeats 100000000

private def plan (m : Move) := (network m.val).reverse

private theorem frames : ∀ r : Fin 12, ∀ p : Fin 24,
    Orbit.frame r (Fin.ofNat 60 p.val) =
      corner (Fin.ofNat 11520 (frameIndex r.val)) (Fin.ofNat 60 p.val) := by
  decide +kernel

private theorem verified : ∀ m, good (plan m) m := by
  unfold good
  decide +kernel

theorem table : Table (fun s => ∃ i, corner i = s) where
  frame r := by
    refine ⟨_,⟨Fin.ofNat 11520 (frameIndex r.val), rfl⟩,fun p h => ?_⟩
    have e := frames r ⟨p.val,h⟩
    change Orbit.frame r (Fin.ofNat 60 p.val) =
      corner (Fin.ofNat 11520 (frameIndex r.val)) (Fin.ofNat 60 p.val) at e
    rwa [show Fin.ofNat 60 p.val = p from Fin.ext (Nat.mod_eq_of_lt p.isLt)] at e
  closed c hc m := by
    obtain ⟨i,rfl⟩ := hc
    obtain ⟨j,hj⟩ := closed (verified m) i
    exact ⟨_,⟨j,rfl⟩,hj⟩

end Fto.Fibre
