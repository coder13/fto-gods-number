import Std

namespace Fto.RepeatPlane

private def build (w x : Nat) : Nat → Nat → Nat
  | 0, _ => 0
  | fuel + 1, n =>
    if n = 0 then 0 else
      let half := build w x fuel (n / 2)
      let both := half ||| (half <<< (n / 2 * w))
      if n % 2 = 0 then both else both ||| (x <<< ((n / 2 + n / 2) * w))

/-- Repeat the low w bits of x with one doubling per binary digit of n. -/
def repeatBits (n w x : Nat) : Nat := build w (x % 2^w) n n

private def Copies (w x n y : Nat) : Prop :=
  ∀ i, y.testBit i = (decide (i < n*w) && x.testBit (i%w))

private theorem append {w x n m a b : Nat} (ha : Copies w x n a) (hb : Copies w x m b) :
    Copies w x (n+m) (a ||| (b <<< (n*w))) := by
  intro i
  rw [Nat.testBit_or, Nat.testBit_shiftLeft, ha, hb, Nat.add_mul]
  by_cases h : i < n*w
  · simp [h, show ¬ i ≥ n*w by omega, show i < n*w + m*w by omega]
  · have he : (i-n*w)%w = i%w := by
      exact (Nat.add_mul_mod_self_right (i-n*w) n w).symm.trans
        (by rw [Nat.sub_add_cancel (by omega)])
    simp [h, show i ≥ n*w by omega, he, show i-n*w < m*w ↔ i < n*w + m*w by omega]

private theorem build_spec (w x fuel n : Nat) (hn : n ≤ fuel) :
    Copies w x n (build w (x % 2^w) fuel n) := by
  induction fuel generalizing n with
  | zero =>
    have : n = 0 := by omega
    simp [this, Copies, build]
  | succ fuel ih =>
    rw [build]
    split
    · subst n
      simp [Copies]
    · have hh := ih (n/2) (by omega)
      have hd := append hh hh
      split
      · rw [show n/2 + n/2 = n by omega] at hd
        exact hd
      · have ho : Copies w x 1 (x % 2^w) := by
          intro i
          rw [Nat.testBit_mod_two_pow, Nat.one_mul]
          by_cases h : i < w
          · rw [Nat.mod_eq_of_lt h]
          · simp [h]
        have h := append hd ho
        rw [show n/2 + n/2 + 1 = n by omega] at h
        exact h

theorem testBit_repeatBits (n w x i : Nat) (hi : i < n*w) :
    (repeatBits n w x).testBit i = x.testBit (i%w) := by
  simpa [repeatBits, hi] using build_spec w x n n (Nat.le_refl n) i

private def runs (stride : Nat) (f : Nat → Bool) : Nat → Nat
  | 0 => 0
  | k+1 => runs stride f k ||| ((if f k then 2^stride - 1 else 0) <<< (k*stride))

private theorem runs_spec (s : Nat) (hs : 0 < s) (f : Nat → Bool) (k i : Nat) :
    (runs s f k).testBit i = (decide (i < k*s) && f (i/s)) := by
  induction k with
  | zero => simp [runs]
  | succ k ih =>
    rw [runs, Nat.testBit_or, Nat.testBit_shiftLeft, ih, Nat.succ_mul]
    by_cases h : i < k*s
    · simp [h, show ¬ i ≥ k*s by omega, show i < k*s+s by omega]
    by_cases h' : i < k*s+s
    · have he : i/s = k := Nat.div_eq_of_lt_le (by omega) (by rw [Nat.succ_mul]; omega)
      cases hf : f k <;> simp [h, h', he, hf, show i ≥ k*s by omega, show i-k*s < s by omega]
    · cases hf : f k <;> simp [h, h', show ¬ i-k*s < s by omega]

/-- Repeat a table of bits, expanding each bit into a run of length stride. -/
def periodic (r stride repeats : Nat) [NeZero r] (f : Fin r → Bool) : Nat :=
  repeatBits repeats (r*stride) (runs stride (fun j => f (Fin.ofNat r j)) r)

theorem testBit_periodic (r stride repeats : Nat) [NeZero r] (f : Fin r → Bool)
    (i : Nat) (hs : 0 < stride) (hi : i < repeats*(r*stride)) :
    (periodic r stride repeats f).testBit i = f (Fin.ofNat r (i/stride)) := by
  have h := Nat.mod_lt i (Nat.mul_pos (Nat.pos_of_ne_zero (NeZero.ne r)) hs)
  rw [periodic, testBit_repeatBits _ _ _ _ hi, runs_spec _ hs, Nat.mod_mul_left_div_self]
  simp [h, Fin.ofNat]

end Fto.RepeatPlane
