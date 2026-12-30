import Fto.KeyOrder
import Fto.Scatter

namespace Fto.Physical.KeyBatch
open Sliced Algebra

structure Stream where
  p : Page
  q : Page
  skip : Nat
  stages : List (Nat × Nat)

namespace Stream

private def takeBytes (x n : Nat) := x &&& ((1 <<< (8*n)) - 1)

private def run (v : Stream) (n x : Nat) :=
  v.stages.foldl (Scatter.step n) (x >>> (8*v.skip))

def col (v : Stream) (n : Nat) (j : Tip) : Nat :=
  v.run n (takeBytes (v.p.colours.getD j.val 0) v.p.count |||
    (takeBytes (v.q.colours.getD j.val 0) v.q.count <<< (8*v.p.count)))

def tag (v : Stream) (n : Nat) : Nat :=
  v.run n (ones (v.p.count + v.q.count))

-- Local copies of the private lane lemmas in Scatter and TailGroup.
private theorem shifted (x i k : Nat) :
    byte (x <<< (8*k)) i = if k ≤ i then byte x (i-k) else 0 := by
  unfold byte
  split
  · rw [show 8*i = 8*k + 8*(i-k) by omega, Nat.shiftRight_add, Nat.shiftLeft_shiftRight]
  · rw [show 8*k = (8*k-8*i-8+8) + 8*i by omega, Nat.shiftLeft_add,
      Nat.shiftLeft_shiftRight, Nat.shiftLeft_add, Nat.shiftLeft_eq _ 8]
    exact Nat.mul_mod_left _ _

private theorem traceLane {n i : Nat} (hi : i < n) (xs : List (Nat × Nat)) (tag : Nat)
    (live : byte (xs.foldl (Scatter.step n) tag) i ≠ 0) :
    ∃ j, j < n ∧ byte tag j ≠ 0 ∧ ∀ x, byte (xs.foldl (Scatter.step n) x) i = byte x j := by
  induction xs generalizing tag with
  | nil => exact ⟨i,hi,live,fun _ => rfl⟩
  | cons p ps ih =>
    obtain ⟨j,hj,h,read⟩ := ih (Scatter.step n tag p) live
    simp only [List.foldl_cons,read,Scatter.step,byte_choose hj (by decide : 0 < 256),shifted] at h ⊢
    split at h
    · rename_i e
      exact ⟨j,hj,h,fun x => by simp [e]⟩
    · rename_i e
      split at h
      · rename_i f
        exact ⟨j-p.1,by omega,h,fun x => by simp [e,f]⟩
      · contradiction

private theorem bound {n i : Nat} (h : byte (ones n) i ≠ 0) : i < n := by
  apply Classical.byContradiction
  intro hn
  have a : 0 < 2^(8*n) := Nat.pow_pos (by decide)
  have b := Nat.pow_le_pow_right (n := 2) (by decide) (show 8*n ≤ 8*i by omega)
  apply h
  unfold byte ones
  rw [Nat.shiftLeft_eq,Nat.one_mul,Nat.shiftRight_eq_div_pow,
    Nat.div_eq_of_lt (by omega),Nat.zero_mod]

private theorem block (x y n i : Nat) (hi : i < n) :
    byte ((x &&& ((1 <<< (8*n)) - 1)) ||| (y <<< (8*n))) i = byte x i := by
  rw [Nat.shiftLeft_eq 1, Nat.one_mul, Nat.and_two_pow_sub_one_eq_mod]
  apply Nat.eq_of_testBit_eq
  intro k
  by_cases hk : k < 8
  · have h : 8*i+k < 8*n := by omega
    simp only [byte, show 256 = 2^8 from rfl, Nat.testBit_mod_two_pow,
      Nat.testBit_shiftRight, Nat.testBit_shiftLeft, Nat.testBit_or]
    simp [h, Nat.not_le.mpr h]
  · simp only [byte, show 256 = 2^8 from rfl, Nat.testBit_mod_two_pow,
      Nat.testBit_shiftRight, Nat.testBit_shiftLeft, Nat.testBit_or]
    simp [hk]

private theorem restBlock (x y n i : Nat) :
    byte ((x &&& ((1 <<< (8*n)) - 1)) ||| (y <<< (8*n))) (n+i) = byte y i := by
  rw [Nat.shiftLeft_eq 1, Nat.one_mul, Nat.and_two_pow_sub_one_eq_mod]
  apply Nat.eq_of_testBit_eq
  intro k
  have h : 8*(n+i)+k ≥ 8*n := by omega
  simp only [byte, show 256 = 2^8 from rfl, Nat.testBit_mod_two_pow,
    Nat.testBit_shiftRight, Nat.testBit_shiftLeft, Nat.testBit_or]
  simp [h, Nat.not_lt.mpr h,
    show 8*(n+i)+k-8*n = 8*i+k by omega]

private theorem dropped (x a i : Nat) :
    byte (x >>> (8*a)) i = byte x (a+i) := by
  rw [byte,byte,← Nat.shiftRight_add,Nat.mul_add]

theorem member (v : Stream) {n i : Nat} (hi : i < n) (tag : byte (v.tag n) i ≠ 0)
    (same : v.p.ring = v.q.ring) :
    (v.p.ring, fun j : Tip => byte (v.col n j) i) ∈ v.p.entries ∨
    (v.p.ring, fun j : Tip => byte (v.col n j) i) ∈ v.q.entries := by
  obtain ⟨k,_,live,read⟩ := traceLane hi v.stages
    (ones (v.p.count + v.q.count) >>> (8*v.skip)) tag
  rw [dropped] at live
  have hk := bound live
  by_cases h : v.skip + k < v.p.count
  · left
    refine List.mem_map.mpr ⟨⟨_,h⟩, List.mem_finRange _, Prod.ext rfl ?_⟩
    funext j
    simp only [Page.entry,Page.readKey,col,run,read,dropped,takeBytes,block _ _ _ _ h]
  · right
    let t := v.skip + k - v.p.count
    have ht : t < v.q.count := by unfold t; omega
    refine List.mem_map.mpr ⟨⟨_,ht⟩, List.mem_finRange _, Prod.ext same.symm ?_⟩
    funext j
    simp only [Page.entry,Page.readKey,col,run,read,dropped,takeBytes,
      show v.skip + k = v.p.count + t by unfold t; omega,restBlock]
    simpa using (block (v.q.colours.getD j.val 0) 0 _ _ ht).symm

end Stream
end Fto.Physical.KeyBatch
