import Fto.Thin
import Fto.TwinList

namespace Fto.Physical.KeyBatch.Sparse
open Sliced

private def hits (n x : Nat) :=
  ((List.finRange n).filter fun i => byte x i.val != 0).length

private theorem nextByte (x i : Nat) : byte x (i+1) = byte (x / 256) i := by
  simp only [byte, Nat.shiftRight_eq_div_pow, Nat.mul_succ, Nat.add_comm (8*i) 8,
    Nat.pow_add, Nat.div_div_eq_div_mul]

private theorem step (n x : Nat) (h : x % 256 ≤ 1) :
    hits (n+1) x = x % 256 + hits n (x / 256) := by
  unfold hits
  simp only [List.finRange_succ, List.filter_cons, List.filter_map, Function.comp_def,
    Fin.val_zero, Fin.val_succ, nextByte, show byte x 0 = x % 256 by simp [byte]]
  rcases show x % 256 = 0 ∨ x % 256 = 1 by omega with e | e <;> simp [e, Nat.add_comm]

-- For at most 240 binary bytes the residue modulo 255 is their exact sum.
private theorem chunk (k n x : Nat) (hk : k ≤ 240) (hkn : k ≤ n)
    (h : ∀ i, i < n → byte x i ≤ 1) :
    x % 256^k % 255 ≤ k ∧
    hits n x = x % 256^k % 255 + hits (n-k) (x / 256^k) ∧
    ∀ i, i < n-k → byte (x / 256^k) i ≤ 1 := by
  induction k generalizing n x with
  | zero => simp [Nat.mod_one]; exact h
  | succ k ih =>
    cases n with
    | zero => omega
    | succ n =>
      have hx : x % 256 ≤ 1 := by simpa [byte] using h 0 (by omega)
      obtain ⟨a,b,c⟩ := ih n (x / 256) (by omega) (by omega)
        (fun i hi => by rw [← nextByte]; exact h _ (by omega))
      have e : x % 256^(k+1) % 255 = x % 256 + x / 256 % 256^k % 255 := by
        have d := Nat.div_add_mod (x % 256^(k+1)) 256
        rw [Nat.pow_succ, Nat.mod_mul_left_div_self, Nat.mod_mul_left_mod] at d
        rw [Nat.pow_succ, ← d]
        omega
      rw [step n x hx, b, e, Nat.add_assoc, Nat.succ_sub_succ, Nat.pow_succ',
        ← Nat.div_div_eq_div_mul]
      exact ⟨by omega, rfl, c⟩

private def blocks : Nat → Nat → Nat → Nat
  | 0, _, _ => 0
  | f+1, n, x =>
    let k := min n 240
    x % 256^k % 255 + blocks f (n-k) (x / 256^k)

private theorem blocksEq (f n x : Nat) (hf : n ≤ f*240)
    (h : ∀ i, i < n → byte x i ≤ 1) : hits n x = blocks f n x := by
  induction f generalizing n x with
  | zero =>
    have : n = 0 := by omega
    subst n; rfl
  | succ f ih =>
    obtain ⟨_,b,c⟩ := chunk (min n 240) n x (by omega) (by omega) h
    rw [b, blocks, ih _ _ (by omega) c]

def markedBytes (t : Twin) :=
  let n := t.main.count
  let x := t.marked
  if x &&& ones n = x then blocks (n / 240 + 1) n x else hits n x

theorem markedBytesEq (t : Twin) :
    ((List.finRange t.main.count).filter fun i => byte t.marked i.val != 0).length =
    markedBytes t := by
  unfold markedBytes
  dsimp only
  split
  · rename_i h
    apply blocksEq _ _ _ (by omega)
    intro i hi
    have e := congrArg (fun y => byte y i) h
    have r := byte_repeat (c := 1) hi (by decide)
    rw [Nat.mul_one] at r
    rw [byte_and, r, Nat.and_one_is_mod] at e
    omega
  · rfl

set_option maxHeartbeats 10000000
set_option maxRecDepth 4096

theorem markedCount :
    (twins.map fun t =>
      ((List.finRange t.main.count).filter fun i => byte t.marked i.val != 0).length).sum =
      346389 := by
  simp only [markedBytesEq]
  decide +kernel

theorem laneCount : (twins.map fun t => t.main.count).sum = 576206 := by
  decide +kernel

theorem unmarkedBound :
    ((twins.map fun t => t.main.count).sum -
     (twins.map fun t =>
        ((List.finRange t.main.count).filter fun i => byte t.marked i.val != 0).length).sum)
       * Shell.tails.length = 7354144 := by
  rw [markedCount,laneCount,Shell.tail_size]

end Fto.Physical.KeyBatch.Sparse
