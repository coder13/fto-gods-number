import Fto.Model

/-! Simultaneous replay of many words. Each natural number holds one byte
per lane, with lane zero at the least significant end.

`Rows` stores one packed number per site. Each entry of `Batch.words` gives
one instruction byte for every lane. Each call to `turn` computes all new
sites from the previous sites. The specialization skips fixed sources and
is checked by definitional equality with `slow` at all 60 sites.

`sound` applies to any single lane in a verified batch. See upper/sliced.py
for the generated all-batches theorem and the cache format.
-/
namespace Fto.Sliced

set_option maxHeartbeats 4000000
set_option maxRecDepth 4096

abbrev Rows := Nat → Nat
def byte (x i : Nat) := (x >>> (8*i)) % 256
def lane (s : Rows) (i : Nat) : State := fun p => byte (s p.val) i
def ones (n : Nat) := ((1 <<< (8*n)) - 1) / 255

private theorem ones_spec (n : Nat) : 255 * ones n + 1 = 2 ^ (8*n) := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [Nat.mul_succ, Nat.pow_add, ← ih]
    have he : ones (n+1) = 256 * ones n + 1 := by
      unfold ones at *
      rw [Nat.shiftLeft_eq, Nat.one_mul, Nat.mul_succ, Nat.pow_add, ← ih]
      apply Nat.div_eq_of_eq_mul_left (by decide)
      change _ * 256 - 1 = _
      omega
    rw [he]
    change _ = _ * 256
    omega

private theorem ones_succ (n : Nat) : ones (n+1) = 256 * ones n + 1 := by
  have h := ones_spec (n+1)
  rw [Nat.mul_succ, Nat.pow_add, ← ones_spec] at h
  change _ = _ * 256 at h
  omega

private theorem byte_succ (x i : Nat) : byte x (i+1) = byte (x / 256) i := by
  simp only [byte, Nat.shiftRight_eq_div_pow, Nat.mul_succ, Nat.add_comm (8*i) 8,
    Nat.pow_add, Nat.div_div_eq_div_mul]

private theorem byte_zero (x : Nat) : byte x 0 = x % 256 := by simp [byte]

theorem byte_repeat {n i c : Nat} (hi : i < n) (hc : c < 256) :
    byte (ones n * c) i = c := by
  induction n generalizing i with
  | zero => omega
  | succ n ih =>
    rw [ones_succ, Nat.add_mul, Nat.one_mul, Nat.mul_assoc]
    cases i with
    | zero => rw [byte_zero, Nat.mul_add_mod]; exact Nat.mod_eq_of_lt hc
    | succ i =>
      rw [byte_succ, Nat.mul_add_div (by decide), Nat.div_eq_of_lt hc, Nat.add_zero]
      exact ih (by omega)

def fill (n x : Nat) := (x &&& ones n) * 255

private theorem byte_fill {n i : Nat} (hi : i < n) (x : Nat) :
    byte (fill n x) i = if x.testBit (8*i) then 255 else 0 := by
  induction n generalizing x i with
  | zero => omega
  | succ n ih =>
    have ha : (x &&& ones (n+1)) / 256 = (x / 256 &&& ones n) := by
      rw [show 256 = 2^8 from rfl, Nat.and_div_two_pow, ones_succ]
      change x / 256 &&& ((256 * ones n + 1) / 256) = _
      rw [Nat.mul_add_div (by decide), show 1/256 = 0 from rfl, Nat.add_zero]
    have hb : (x &&& ones (n+1)) % 256 = x % 2 := by
      rw [show 256 = 2^8 from rfl, Nat.and_mod_two_pow, ones_succ]
      change x % 256 &&& ((256 * ones n + 1) % 256) = _
      rw [Nat.mul_add_mod, show 1%256 = 1 from rfl, Nat.and_one_is_mod]
      omega
    have eq : fill (n+1) x = 256 * fill n (x / 256) + x % 2 * 255 := by
      unfold fill
      rw [← Nat.div_add_mod (x &&& ones (n+1)) 256, ha, hb, Nat.add_mul, Nat.mul_assoc]
    rw [eq]
    cases i with
    | zero =>
      rw [byte_zero, Nat.mul_add_mod, Nat.mul_zero, Nat.testBit_zero]
      split <;> simp_all only [decide_eq_true_eq] <;> omega
    | succ i =>
      rw [byte_succ, Nat.mul_add_div (by decide), Nat.div_eq_of_lt (by omega : x%2*255 < 256),
          Nat.add_zero, ih (by omega), Nat.mul_succ, Nat.testBit_add]

theorem byte_xor (a b i : Nat) :
    byte (a ^^^ b) i = byte a i ^^^ byte b i := by
  simp only [byte, Nat.shiftRight_xor_distrib, show 256 = 2^8 from rfl, Nat.xor_mod_two_pow]

theorem byte_and (a b i : Nat) :
    byte (a &&& b) i = byte a i &&& byte b i := by
  simp only [byte, Nat.shiftRight_and_distrib, show 256 = 2^8 from rfl, Nat.and_mod_two_pow]

-- Fold the eight bits of each byte onto its least significant bit.
-- Other output bits can span lanes and are discarded by `fill`.
def smear (x : Nat) :=
  let u := x ||| (x >>> 1)
  let v := u ||| (u >>> 2)
  v ||| (v >>> 4)

private theorem bit_byte (x i j : Nat) (hj : j < 8) :
    (byte x i).testBit j = x.testBit (8*i + j) := by
  simp only [byte, show 256 = 2^8 from rfl, Nat.testBit_mod_two_pow, hj, decide_true,
    Bool.true_and, Nat.testBit_shiftRight]

private theorem smear_zero (x i : Nat) :
    (smear x).testBit (8*i) = false ↔ byte x i = 0 := by
  simp only [smear, Nat.testBit_or, Nat.testBit_shiftRight, Bool.or_eq_false_iff,
    ← Nat.add_assoc, Nat.reduceAdd]
  constructor
  · intro h
    apply Nat.eq_of_testBit_eq
    intro j
    by_cases hj : j < 8
    · rw [bit_byte x i j hj]
      have hcases : j=0 ∨ j=1 ∨ j=2 ∨ j=3 ∨ j=4 ∨ j=5 ∨ j=6 ∨ j=7 := by omega
      rcases hcases with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;>
        simp [Nat.add_comm (8*i), h]
    · rw [Nat.testBit_lt_two_pow (by
        have hh : byte x i < 256 := Nat.mod_lt _ (by decide)
        exact Nat.lt_of_lt_of_le hh (Nat.pow_le_pow_right (by decide : 0 < 2) (by omega : 8 ≤ j)))]
      simp
  · intro h
    have z (j : Nat) (hj : j < 8) : x.testBit (j + 8*i) = false := by
      rw [Nat.add_comm, ← bit_byte x i j hj, h]; simp
    simp [z 1 (by decide), z 2 (by decide), z 3 (by decide), z 4 (by decide), z 5 (by decide), z 6 (by decide), z 7 (by decide), show x.testBit (8*i) = false from by simpa using z 0 (by decide)]

-- A matching instruction yields a zero mask byte, selecting the new
-- source. Every mismatch yields 255, retaining the earlier selection.
def mask (n w j : Nat) := fill n (smear (w ^^^ (ones n * j)))
def choose (a b m : Nat) := a ^^^ ((a ^^^ b) &&& m)

theorem byte_choose {n i j : Nat} (hi : i < n) (hj : j < 256) (w a b : Nat) :
    byte (choose a b (mask n w j)) i = if byte w i = j then byte a i else byte b i := by
  simp only [choose, mask, byte_xor, byte_and, byte_fill hi]
  have hm := smear_zero (w ^^^ (ones n * j)) i
  have hx (a b : Nat) : a ^^^ b = 0 ↔ a = b := by
    constructor
    · intro h
      simpa [Nat.xor_assoc] using congrArg (fun x => x ^^^ b) h
    · rintro rfl; simp
  rw [byte_xor, byte_repeat hi hj, hx] at hm
  cases h : (smear (w ^^^ (ones n * j))).testBit (8*i) with
  | false => simp [hm.mp h]
  | true =>
    have hn : byte w i ≠ j := fun he => by have hf := hm.mpr he; rw [h] at hf; contradiction
    have hl : byte a i ^^^ byte b i < 2 ^ 8 := Nat.xor_lt_two_pow
      (Nat.mod_lt _ (by decide : 0 < 256)) (Nat.mod_lt _ (by decide : 0 < 256))
    rw [ite_eq_left rfl, ite_eq_right hn, show 255 = 2^8-1 from rfl, Nat.and_two_pow_sub_one_of_lt_two_pow hl,
      ← Nat.xor_assoc, Nat.xor_self, Nat.zero_xor]

/-- Try moves numbered below k. Any other instruction leaves this lane unchanged. -/
def slow (n : Nat) (s : Rows) (w : Nat) (p : Site) : Nat → Nat
  | 0 => s p.val
  | k + 1 =>
    let b := slow n s w p k
    let q := src (Fin.ofNat 16 k) p
    if q.val == p.val then b else choose (s q.val) b (mask n w k)

private theorem byte_slow {n i k : Nat} (hi : i < n) (hk : k ≤ 16)
    (s : Rows) (w : Nat) (p : Site) :
    byte (slow n s w p k) i =
      if byte w i < k then step (lane s i) (Fin.ofNat 16 (byte w i)) p else lane s i p := by
  induction k with
  | zero => simp [slow, lane]
  | succ k ih =>
    rw [slow]
    dsimp only
    have prev := ih (by omega)
    by_cases he : byte w i = k
    · rw [ite_eq_left (by omega : byte w i < k + 1), he]
      rw [ite_eq_right (by omega : ¬ byte w i < k)] at prev
      split
      · next h => rw [prev]; simp [step, lane, beq_iff_eq.mp h]
      · rw [byte_choose hi (by omega), ite_eq_left he]; rfl
    · have hh : byte w i < k + 1 ↔ byte w i < k := by omega
      simp only [hh]
      split
      · exact prev
      · rw [byte_choose hi (by omega), ite_eq_right he, prev]

-- Generated specialization. Literal indices let the kernel share each site
-- across all lookups in the following step.
def turn (n : Nat) (s : Rows) (w : Nat) : Rows
  | 0 => choose (s 15) (choose (s 11) (choose (s 9) (choose (s 13) (choose (s 18) (choose (s 22) (choose (s 16) (choose (s 20) (s 0) (mask n w 0)) (mask n w 2)) (mask n w 4)) (mask n w 6)) (mask n w 8)) (mask n w 10)) (mask n w 12)) (mask n w 14)
  | 1 => choose (s 12) (choose (s 8) (choose (s 10) (choose (s 14) (choose (s 19) (choose (s 23) (choose (s 17) (choose (s 21) (s 1) (mask n w 0)) (mask n w 2)) (mask n w 4)) (mask n w 6)) (mask n w 8)) (mask n w 10)) (mask n w 12)) (mask n w 14)
  | 2 => choose (s 13) (choose (s 9) (choose (s 11) (choose (s 15) (choose (s 16) (choose (s 20) (choose (s 18) (choose (s 22) (s 2) (mask n w 0)) (mask n w 2)) (mask n w 4)) (mask n w 6)) (mask n w 8)) (mask n w 10)) (mask n w 12)) (mask n w 14)
  | 3 => choose (s 14) (choose (s 10) (choose (s 8) (choose (s 12) (choose (s 17) (choose (s 21) (choose (s 19) (choose (s 23) (s 3) (mask n w 0)) (mask n w 2)) (mask n w 4)) (mask n w 6)) (mask n w 8)) (mask n w 10)) (mask n w 12)) (mask n w 14)
  | 4 => choose (s 11) (choose (s 13) (choose (s 15) (choose (s 9) (choose (s 16) (choose (s 18) (choose (s 20) (choose (s 22) (s 4) (mask n w 1)) (mask n w 3)) (mask n w 5)) (mask n w 7)) (mask n w 9)) (mask n w 11)) (mask n w 13)) (mask n w 15)
  | 5 => choose (s 8) (choose (s 14) (choose (s 12) (choose (s 10) (choose (s 17) (choose (s 19) (choose (s 21) (choose (s 23) (s 5) (mask n w 1)) (mask n w 3)) (mask n w 5)) (mask n w 7)) (mask n w 9)) (mask n w 11)) (mask n w 13)) (mask n w 15)
  | 6 => choose (s 9) (choose (s 15) (choose (s 13) (choose (s 11) (choose (s 18) (choose (s 16) (choose (s 22) (choose (s 20) (s 6) (mask n w 1)) (mask n w 3)) (mask n w 5)) (mask n w 7)) (mask n w 9)) (mask n w 11)) (mask n w 13)) (mask n w 15)
  | 7 => choose (s 10) (choose (s 12) (choose (s 14) (choose (s 8) (choose (s 19) (choose (s 17) (choose (s 23) (choose (s 21) (s 7) (mask n w 1)) (mask n w 3)) (mask n w 5)) (mask n w 7)) (mask n w 9)) (mask n w 11)) (mask n w 13)) (mask n w 15)
  | 8 => choose (s 17) (choose (s 23) (choose (s 19) (choose (s 21) (choose (s 5) (choose (s 1) (choose (s 3) (choose (s 7) (s 8) (mask n w 1)) (mask n w 2)) (mask n w 4)) (mask n w 7)) (mask n w 9)) (mask n w 10)) (mask n w 12)) (mask n w 15)
  | 9 => choose (s 18) (choose (s 20) (choose (s 16) (choose (s 22) (choose (s 6) (choose (s 2) (choose (s 0) (choose (s 4) (s 9) (mask n w 1)) (mask n w 2)) (mask n w 4)) (mask n w 7)) (mask n w 9)) (mask n w 10)) (mask n w 12)) (mask n w 15)
  | 10 => choose (s 19) (choose (s 21) (choose (s 17) (choose (s 23) (choose (s 7) (choose (s 3) (choose (s 1) (choose (s 5) (s 10) (mask n w 1)) (mask n w 2)) (mask n w 4)) (mask n w 7)) (mask n w 9)) (mask n w 10)) (mask n w 12)) (mask n w 15)
  | 11 => choose (s 16) (choose (s 22) (choose (s 18) (choose (s 20) (choose (s 4) (choose (s 0) (choose (s 2) (choose (s 6) (s 11) (mask n w 1)) (mask n w 2)) (mask n w 4)) (mask n w 7)) (mask n w 9)) (mask n w 10)) (mask n w 12)) (mask n w 15)
  | 12 => choose (s 19) (choose (s 17) (choose (s 21) (choose (s 23) (choose (s 1) (choose (s 7) (choose (s 5) (choose (s 3) (s 12) (mask n w 0)) (mask n w 3)) (mask n w 5)) (mask n w 6)) (mask n w 8)) (mask n w 11)) (mask n w 13)) (mask n w 14)
  | 13 => choose (s 16) (choose (s 18) (choose (s 22) (choose (s 20) (choose (s 2) (choose (s 4) (choose (s 6) (choose (s 0) (s 13) (mask n w 0)) (mask n w 3)) (mask n w 5)) (mask n w 6)) (mask n w 8)) (mask n w 11)) (mask n w 13)) (mask n w 14)
  | 14 => choose (s 17) (choose (s 19) (choose (s 23) (choose (s 21) (choose (s 3) (choose (s 5) (choose (s 7) (choose (s 1) (s 14) (mask n w 0)) (mask n w 3)) (mask n w 5)) (mask n w 6)) (mask n w 8)) (mask n w 11)) (mask n w 13)) (mask n w 14)
  | 15 => choose (s 18) (choose (s 16) (choose (s 20) (choose (s 22) (choose (s 0) (choose (s 6) (choose (s 4) (choose (s 2) (s 15) (mask n w 0)) (mask n w 3)) (mask n w 5)) (mask n w 6)) (mask n w 8)) (mask n w 11)) (mask n w 13)) (mask n w 14)
  | 16 => choose (s 4) (choose (s 2) (choose (s 6) (choose (s 0) (choose (s 11) (choose (s 13) (choose (s 15) (choose (s 9) (s 16) (mask n w 2)) (mask n w 5)) (mask n w 6)) (mask n w 7)) (mask n w 10)) (mask n w 13)) (mask n w 14)) (mask n w 15)
  | 17 => choose (s 5) (choose (s 3) (choose (s 7) (choose (s 1) (choose (s 8) (choose (s 14) (choose (s 12) (choose (s 10) (s 17) (mask n w 2)) (mask n w 5)) (mask n w 6)) (mask n w 7)) (mask n w 10)) (mask n w 13)) (mask n w 14)) (mask n w 15)
  | 18 => choose (s 6) (choose (s 0) (choose (s 4) (choose (s 2) (choose (s 9) (choose (s 15) (choose (s 13) (choose (s 11) (s 18) (mask n w 2)) (mask n w 5)) (mask n w 6)) (mask n w 7)) (mask n w 10)) (mask n w 13)) (mask n w 14)) (mask n w 15)
  | 19 => choose (s 7) (choose (s 1) (choose (s 5) (choose (s 3) (choose (s 10) (choose (s 12) (choose (s 14) (choose (s 8) (s 19) (mask n w 2)) (mask n w 5)) (mask n w 6)) (mask n w 7)) (mask n w 10)) (mask n w 13)) (mask n w 14)) (mask n w 15)
  | 20 => choose (s 2) (choose (s 4) (choose (s 6) (choose (s 0) (choose (s 9) (choose (s 15) (choose (s 11) (choose (s 13) (s 20) (mask n w 0)) (mask n w 1)) (mask n w 3)) (mask n w 4)) (mask n w 8)) (mask n w 9)) (mask n w 11)) (mask n w 12)
  | 21 => choose (s 3) (choose (s 5) (choose (s 7) (choose (s 1) (choose (s 10) (choose (s 12) (choose (s 8) (choose (s 14) (s 21) (mask n w 0)) (mask n w 1)) (mask n w 3)) (mask n w 4)) (mask n w 8)) (mask n w 9)) (mask n w 11)) (mask n w 12)
  | 22 => choose (s 0) (choose (s 6) (choose (s 4) (choose (s 2) (choose (s 11) (choose (s 13) (choose (s 9) (choose (s 15) (s 22) (mask n w 0)) (mask n w 1)) (mask n w 3)) (mask n w 4)) (mask n w 8)) (mask n w 9)) (mask n w 11)) (mask n w 12)
  | 23 => choose (s 1) (choose (s 7) (choose (s 5) (choose (s 3) (choose (s 8) (choose (s 14) (choose (s 10) (choose (s 12) (s 23) (mask n w 0)) (mask n w 1)) (mask n w 3)) (mask n w 4)) (mask n w 8)) (mask n w 9)) (mask n w 11)) (mask n w 12)
  | 24 => choose (s 33) (choose (s 32) (choose (s 27) (choose (s 26) (s 24) (mask n w 2)) (mask n w 4)) (mask n w 10)) (mask n w 12)
  | 25 => choose (s 34) (choose (s 35) (choose (s 26) (choose (s 27) (s 25) (mask n w 0)) (mask n w 6)) (mask n w 8)) (mask n w 14)
  | 26 => choose (s 25) (choose (s 24) (choose (s 34) (choose (s 32) (s 26) (mask n w 2)) (mask n w 6)) (mask n w 10)) (mask n w 14)
  | 27 => choose (s 24) (choose (s 25) (choose (s 33) (choose (s 35) (s 27) (mask n w 0)) (mask n w 4)) (mask n w 8)) (mask n w 12)
  | 28 => choose (s 32) (choose (s 33) (choose (s 30) (choose (s 31) (s 28) (mask n w 1)) (mask n w 7)) (mask n w 9)) (mask n w 15)
  | 29 => choose (s 34) (choose (s 35) (choose (s 30) (choose (s 31) (s 29) (mask n w 3)) (mask n w 5)) (mask n w 11)) (mask n w 13)
  | 30 => choose (s 28) (choose (s 29) (choose (s 32) (choose (s 34) (s 30) (mask n w 5)) (mask n w 7)) (mask n w 13)) (mask n w 15)
  | 31 => choose (s 29) (choose (s 28) (choose (s 35) (choose (s 33) (s 31) (mask n w 1)) (mask n w 3)) (mask n w 9)) (mask n w 11)
  | 32 => choose (s 30) (choose (s 26) (choose (s 28) (choose (s 24) (s 32) (mask n w 2)) (mask n w 7)) (mask n w 10)) (mask n w 15)
  | 33 => choose (s 27) (choose (s 31) (choose (s 24) (choose (s 28) (s 33) (mask n w 1)) (mask n w 4)) (mask n w 9)) (mask n w 12)
  | 34 => choose (s 26) (choose (s 30) (choose (s 25) (choose (s 29) (s 34) (mask n w 5)) (mask n w 6)) (mask n w 13)) (mask n w 14)
  | 35 => choose (s 31) (choose (s 27) (choose (s 29) (choose (s 25) (s 35) (mask n w 0)) (mask n w 3)) (mask n w 8)) (mask n w 11)
  | 36 => choose (s 52) (choose (s 43) (choose (s 37) (choose (s 44) (choose (s 41) (choose (s 38) (s 36) (mask n w 0)) (mask n w 4)) (mask n w 6)) (mask n w 8)) (mask n w 12)) (mask n w 14)
  | 37 => choose (s 53) (choose (s 41) (choose (s 38) (choose (s 42) (choose (s 51) (choose (s 36) (s 37) (mask n w 0)) (mask n w 3)) (mask n w 6)) (mask n w 8)) (mask n w 11)) (mask n w 14)
  | 38 => choose (s 42) (choose (s 39) (choose (s 36) (choose (s 40) (choose (s 52) (choose (s 37) (s 38) (mask n w 0)) (mask n w 3)) (mask n w 4)) (mask n w 8)) (mask n w 11)) (mask n w 12)
  | 39 => choose (s 43) (choose (s 52) (choose (s 40) (choose (s 53) (choose (s 38) (choose (s 41) (s 39) (mask n w 1)) (mask n w 3)) (mask n w 7)) (mask n w 9)) (mask n w 11)) (mask n w 15)
  | 40 => choose (s 44) (choose (s 38) (choose (s 41) (choose (s 51) (choose (s 42) (choose (s 39) (s 40) (mask n w 1)) (mask n w 4)) (mask n w 7)) (mask n w 9)) (mask n w 12)) (mask n w 15)
  | 41 => choose (s 36) (choose (s 51) (choose (s 39) (choose (s 43) (choose (s 37) (choose (s 40) (s 41) (mask n w 1)) (mask n w 3)) (mask n w 4)) (mask n w 9)) (mask n w 11)) (mask n w 12)
  | 42 => choose (s 37) (choose (s 40) (choose (s 43) (choose (s 53) (choose (s 38) (choose (s 44) (s 42) (mask n w 2)) (mask n w 4)) (mask n w 6)) (mask n w 10)) (mask n w 12)) (mask n w 14)
  | 43 => choose (s 53) (choose (s 41) (choose (s 44) (choose (s 39) (choose (s 36) (choose (s 42) (s 43) (mask n w 2)) (mask n w 4)) (mask n w 7)) (mask n w 10)) (mask n w 12)) (mask n w 15)
  | 44 => choose (s 51) (choose (s 36) (choose (s 42) (choose (s 40) (choose (s 52) (choose (s 43) (s 44) (mask n w 2)) (mask n w 6)) (mask n w 7)) (mask n w 10)) (mask n w 14)) (mask n w 15)
  | 45 => choose (s 55) (choose (s 46) (choose (s 58) (choose (s 59) (choose (s 47) (choose (s 50) (s 45) (mask n w 1)) (mask n w 3)) (mask n w 5)) (mask n w 9)) (mask n w 11)) (mask n w 13)
  | 46 => choose (s 56) (choose (s 47) (choose (s 50) (choose (s 57) (choose (s 45) (choose (s 54) (s 46) (mask n w 0)) (mask n w 3)) (mask n w 5)) (mask n w 8)) (mask n w 11)) (mask n w 13)
  | 47 => choose (s 45) (choose (s 57) (choose (s 48) (choose (s 46) (choose (s 49) (choose (s 55) (s 47) (mask n w 0)) (mask n w 1)) (mask n w 3)) (mask n w 8)) (mask n w 9)) (mask n w 11)
  | 48 => choose (s 49) (choose (s 58) (choose (s 55) (choose (s 50) (choose (s 56) (choose (s 47) (s 48) (mask n w 0)) (mask n w 2)) (mask n w 4)) (mask n w 8)) (mask n w 10)) (mask n w 12)
  | 49 => choose (s 50) (choose (s 59) (choose (s 47) (choose (s 48) (choose (s 54) (choose (s 57) (s 49) (mask n w 1)) (mask n w 2)) (mask n w 4)) (mask n w 9)) (mask n w 10)) (mask n w 12)
  | 50 => choose (s 48) (choose (s 45) (choose (s 54) (choose (s 49) (choose (s 58) (choose (s 46) (s 50) (mask n w 0)) (mask n w 1)) (mask n w 4)) (mask n w 8)) (mask n w 9)) (mask n w 12)
  | 51 => choose (s 40) (choose (s 52) (choose (s 37) (choose (s 44) (choose (s 53) (choose (s 41) (s 51) (mask n w 3)) (mask n w 5)) (mask n w 7)) (mask n w 11)) (mask n w 13)) (mask n w 15)
  | 52 => choose (s 44) (choose (s 53) (choose (s 38) (choose (s 36) (choose (s 51) (choose (s 39) (s 52) (mask n w 3)) (mask n w 5)) (mask n w 6)) (mask n w 11)) (mask n w 13)) (mask n w 14)
  | 53 => choose (s 39) (choose (s 42) (choose (s 51) (choose (s 43) (choose (s 37) (choose (s 52) (s 53) (mask n w 5)) (mask n w 6)) (mask n w 7)) (mask n w 13)) (mask n w 14)) (mask n w 15)
  | 54 => choose (s 55) (choose (s 49) (choose (s 46) (choose (s 56) (choose (s 59) (choose (s 50) (s 54) (mask n w 0)) (mask n w 2)) (mask n w 6)) (mask n w 8)) (mask n w 10)) (mask n w 14)
  | 55 => choose (s 56) (choose (s 59) (choose (s 47) (choose (s 54) (choose (s 45) (choose (s 48) (s 55) (mask n w 0)) (mask n w 5)) (mask n w 6)) (mask n w 8)) (mask n w 13)) (mask n w 14)
  | 56 => choose (s 54) (choose (s 57) (choose (s 48) (choose (s 55) (choose (s 46) (choose (s 58) (s 56) (mask n w 2)) (mask n w 5)) (mask n w 6)) (mask n w 10)) (mask n w 13)) (mask n w 14)
  | 57 => choose (s 58) (choose (s 46) (choose (s 49) (choose (s 59) (choose (s 56) (choose (s 47) (s 57) (mask n w 1)) (mask n w 5)) (mask n w 7)) (mask n w 9)) (mask n w 13)) (mask n w 15)
  | 58 => choose (s 59) (choose (s 56) (choose (s 50) (choose (s 57) (choose (s 48) (choose (s 45) (s 58) (mask n w 1)) (mask n w 2)) (mask n w 7)) (mask n w 9)) (mask n w 10)) (mask n w 15)
  | 59 => choose (s 57) (choose (s 45) (choose (s 54) (choose (s 58) (choose (s 55) (choose (s 49) (s 59) (mask n w 2)) (mask n w 5)) (mask n w 7)) (mask n w 10)) (mask n w 13)) (mask n w 15)
  | _ => 0

private theorem turn_spec (n : Nat) (s : Rows) (w : Nat) :
    ∀ p : Site, turn n s w p.val = slow n s w p 16
  | ⟨0, _⟩ => show turn n s w 0 = slow n s w 0 16 from rfl
  | ⟨1, _⟩ => show turn n s w 1 = slow n s w 1 16 from rfl
  | ⟨2, _⟩ => show turn n s w 2 = slow n s w 2 16 from rfl
  | ⟨3, _⟩ => show turn n s w 3 = slow n s w 3 16 from rfl
  | ⟨4, _⟩ => show turn n s w 4 = slow n s w 4 16 from rfl
  | ⟨5, _⟩ => show turn n s w 5 = slow n s w 5 16 from rfl
  | ⟨6, _⟩ => show turn n s w 6 = slow n s w 6 16 from rfl
  | ⟨7, _⟩ => show turn n s w 7 = slow n s w 7 16 from rfl
  | ⟨8, _⟩ => show turn n s w 8 = slow n s w 8 16 from rfl
  | ⟨9, _⟩ => show turn n s w 9 = slow n s w 9 16 from rfl
  | ⟨10, _⟩ => show turn n s w 10 = slow n s w 10 16 from rfl
  | ⟨11, _⟩ => show turn n s w 11 = slow n s w 11 16 from rfl
  | ⟨12, _⟩ => show turn n s w 12 = slow n s w 12 16 from rfl
  | ⟨13, _⟩ => show turn n s w 13 = slow n s w 13 16 from rfl
  | ⟨14, _⟩ => show turn n s w 14 = slow n s w 14 16 from rfl
  | ⟨15, _⟩ => show turn n s w 15 = slow n s w 15 16 from rfl
  | ⟨16, _⟩ => show turn n s w 16 = slow n s w 16 16 from rfl
  | ⟨17, _⟩ => show turn n s w 17 = slow n s w 17 16 from rfl
  | ⟨18, _⟩ => show turn n s w 18 = slow n s w 18 16 from rfl
  | ⟨19, _⟩ => show turn n s w 19 = slow n s w 19 16 from rfl
  | ⟨20, _⟩ => show turn n s w 20 = slow n s w 20 16 from rfl
  | ⟨21, _⟩ => show turn n s w 21 = slow n s w 21 16 from rfl
  | ⟨22, _⟩ => show turn n s w 22 = slow n s w 22 16 from rfl
  | ⟨23, _⟩ => show turn n s w 23 = slow n s w 23 16 from rfl
  | ⟨24, _⟩ => show turn n s w 24 = slow n s w 24 16 from rfl
  | ⟨25, _⟩ => show turn n s w 25 = slow n s w 25 16 from rfl
  | ⟨26, _⟩ => show turn n s w 26 = slow n s w 26 16 from rfl
  | ⟨27, _⟩ => show turn n s w 27 = slow n s w 27 16 from rfl
  | ⟨28, _⟩ => show turn n s w 28 = slow n s w 28 16 from rfl
  | ⟨29, _⟩ => show turn n s w 29 = slow n s w 29 16 from rfl
  | ⟨30, _⟩ => show turn n s w 30 = slow n s w 30 16 from rfl
  | ⟨31, _⟩ => show turn n s w 31 = slow n s w 31 16 from rfl
  | ⟨32, _⟩ => show turn n s w 32 = slow n s w 32 16 from rfl
  | ⟨33, _⟩ => show turn n s w 33 = slow n s w 33 16 from rfl
  | ⟨34, _⟩ => show turn n s w 34 = slow n s w 34 16 from rfl
  | ⟨35, _⟩ => show turn n s w 35 = slow n s w 35 16 from rfl
  | ⟨36, _⟩ => show turn n s w 36 = slow n s w 36 16 from rfl
  | ⟨37, _⟩ => show turn n s w 37 = slow n s w 37 16 from rfl
  | ⟨38, _⟩ => show turn n s w 38 = slow n s w 38 16 from rfl
  | ⟨39, _⟩ => show turn n s w 39 = slow n s w 39 16 from rfl
  | ⟨40, _⟩ => show turn n s w 40 = slow n s w 40 16 from rfl
  | ⟨41, _⟩ => show turn n s w 41 = slow n s w 41 16 from rfl
  | ⟨42, _⟩ => show turn n s w 42 = slow n s w 42 16 from rfl
  | ⟨43, _⟩ => show turn n s w 43 = slow n s w 43 16 from rfl
  | ⟨44, _⟩ => show turn n s w 44 = slow n s w 44 16 from rfl
  | ⟨45, _⟩ => show turn n s w 45 = slow n s w 45 16 from rfl
  | ⟨46, _⟩ => show turn n s w 46 = slow n s w 46 16 from rfl
  | ⟨47, _⟩ => show turn n s w 47 = slow n s w 47 16 from rfl
  | ⟨48, _⟩ => show turn n s w 48 = slow n s w 48 16 from rfl
  | ⟨49, _⟩ => show turn n s w 49 = slow n s w 49 16 from rfl
  | ⟨50, _⟩ => show turn n s w 50 = slow n s w 50 16 from rfl
  | ⟨51, _⟩ => show turn n s w 51 = slow n s w 51 16 from rfl
  | ⟨52, _⟩ => show turn n s w 52 = slow n s w 52 16 from rfl
  | ⟨53, _⟩ => show turn n s w 53 = slow n s w 53 16 from rfl
  | ⟨54, _⟩ => show turn n s w 54 = slow n s w 54 16 from rfl
  | ⟨55, _⟩ => show turn n s w 55 = slow n s w 55 16 from rfl
  | ⟨56, _⟩ => show turn n s w 56 = slow n s w 56 16 from rfl
  | ⟨57, _⟩ => show turn n s w 57 = slow n s w 57 16 from rfl
  | ⟨58, _⟩ => show turn n s w 58 = slow n s w 58 16 from rfl
  | ⟨59, _⟩ => show turn n s w 59 = slow n s w 59 16 from rfl
  | ⟨k+60,h⟩ => by omega

def finish (r : Fin 12) (p : Site) :=
  solved (Fin.ofNat 60 (readSite (frameRow r.val) p))

-- Codes outside the 12 frames use frame zero.
def target (n f : Nat) (p : Site) : Nat → Nat
  | 0 => ones n * finish 0 p
  | k+1 => choose (ones n * finish (Fin.ofNat 12 k) p) (target n f p k) (mask n f k)

private theorem finish_lt (r : Fin 12) (p : Site) : finish r p < 256 :=
  Nat.mod_lt _ (by decide)

private theorem byte_target {n i k : Nat} (hi : i < n) (hk : k ≤ 12)
    (f : Nat) (p : Site) :
    byte (target n f p k) i =
      finish (if byte f i < k then Fin.ofNat 12 (byte f i) else 0) p := by
  induction k with
  | zero => simp [target, byte_repeat hi (finish_lt _ _)]
  | succ k ih =>
    rw [target, byte_choose hi (by omega), byte_repeat hi (finish_lt _ _), ih (by omega)]
    by_cases he : byte f i = k
    · simp [he]
    · simp [he, show byte f i < k+1 ↔ byte f i < k by omega]

/-- A single packed instruction can advance different lanes by different moves.
All codes 16 through 255 stand for a skipped step. -/
theorem advance {n i : Nat} (hi : i < n) (s : Rows) (w : Nat) :
    lane (turn n s w) i =
      if byte w i < 16 then step (lane s i) (Fin.ofNat 16 (byte w i)) else lane s i := by
  funext p
  change byte (turn n s w p.val) i = _
  rw [turn_spec, byte_slow hi (by decide)]
  split <;> rfl

private theorem replay {n i : Nat} (hi : i < n) (s : Rows) (ws : List Nat) :
    ∃ w : List Move, w.length ≤ ws.length ∧
      run (lane s i) w = lane (ws.foldl (turn n) s) i := by
  induction ws generalizing s with
  | nil => exact ⟨[], Nat.le_refl _, rfl⟩
  | cons x xs ih =>
    obtain ⟨w, hw, he⟩ := ih (turn n s x)
    rw [advance hi] at he
    split at he
    · exact ⟨Fin.ofNat 16 (byte x i) :: w, Nat.succ_le_succ hw, he⟩
    · exact ⟨w, Nat.le.step hw, he⟩

structure Batch where
  count : Nat
  start : Rows
  frames : Nat
  words : List Nat

def good (b : Batch) : Bool :=
  decide (b.words.length ≤ 32) && decide (∀ p : Site,
    b.words.foldl (turn b.count) b.start p.val = target b.count b.frames p 12)

/-- Reuse the same replay at a smaller budget, including a starting
state obtained by a packed sequence of subgroup moves. -/
theorem replayBound (b : Batch) (h : ∀ p : Site,
    b.words.foldl (turn b.count) b.start p.val = target b.count b.frames p 12)
    (i : Fin b.count) : within (lane b.start i.val) b.words.length := by
  obtain ⟨w,hw,he⟩ := replay i.isLt b.start b.words
  refine ⟨w, hw, ?_⟩
  rw [he]
  refine ⟨if byte b.frames i.val < 12 then Fin.ofNat 12 (byte b.frames i.val) else 0, ?_⟩
  funext p
  unfold lane
  rw [h p, byte_target i.isLt (by decide)]
  rfl

theorem sound (b : Batch) (h : good b = true) (i : Fin b.count) :
    within (lane b.start i.val) 32 := by
  simp only [good, Bool.and_eq_true, decide_eq_true_eq] at h
  exact weaken (replayBound b h.2 i) h.1
end Fto.Sliced
