import Fto.TailSlice

namespace Fto.Physical.KeyBatch
open Sliced Algebra

structure TailGroup where
  main : Page
  offsets : List Multi.Coord
  frames : Nat
  pairs : List Nat
  marked : Nat

namespace TailGroup

private def slice (p : Page) (a : Multi.Coord) : TailSlice := ⟨p,a,0,[],0⟩

private def pack (p : Page) (q : Nat) : List Multi.Coord → Nat
  | [] => 0
  | a :: rest =>
    ((slice p a).shifted q &&& ((1 <<< (8*p.count)) - 1)) |||
      (pack p q rest <<< (8*p.count))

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

private theorem packed (p : Page) (q : Nat) (i : Fin p.count)
    (as : List Multi.Coord) (j : Fin as.length) :
    byte (pack p q as) (p.count*j.val+i.val) = byte ((slice p (as.get j)).shifted q) i.val := by
  induction as with
  | nil => exact Fin.elim0 j
  | cons a as ih =>
    cases j using Fin.cases with
    | zero => simpa [pack] using block ((slice p a).shifted q) (pack p q as) _ _ i.isLt
    | succ j =>
      rw [pack, Fin.val_succ, Nat.mul_succ, Nat.add_comm (p.count*j.val), Nat.add_assoc, restBlock]
      exact ih j

def count (t : TailGroup) := t.main.count * t.offsets.length
def start (t : TailGroup) : Rows := fun q => pack t.main q t.offsets
def words (t : TailGroup) : List Nat :=
  let m := ones t.count * 15
  t.pairs.flatMap fun x => [x &&& m, (x >>> 4) &&& m]

def ok (t : TailGroup) : Bool :=
  decide (t.words.length ≤ 22) && decide (∀ q : Site,
    let expected := Sliced.target t.count t.frames q 12
    choose expected (t.words.foldl (Sliced.turn t.count) t.start q.val)
      (mask t.count t.marked 0) = expected)

private theorem rewind {n i : Nat} (hi : i < n) (s : Rows) (ws : List Nat)
    (h : within (lane (ws.foldl (Sliced.turn n) s) i) 0) :
    within (lane s i) ws.length := by
  induction ws generalizing s with
  | nil => exact h
  | cons x xs ih =>
    have prev := ih (Sliced.turn n s x) h
    rw [advance hi] at prev
    split at prev
    · exact prepend (u := [Fin.ofNat 16 (byte x i)]) prev (by simp; omega)
    · exact weaken prev (Nat.le.step (Nat.le_refl _))

theorem solve {t : TailGroup} (h : t.ok = true) (i : Fin t.main.count)
    (j : Fin t.offsets.length) (hm : byte t.marked (t.main.count * j.val + i.val) ≠ 0)
    (s : State) (hs : Multi.AtShift (lane t.main.batch.start i.val) (t.offsets.get j) s) :
    within s 22 := by
  simp only [ok, Bool.and_eq_true, decide_eq_true_eq] at h
  let k : Fin t.count := ⟨t.main.count * j.val + i.val, by
    apply Nat.lt_of_lt_of_le _ (Nat.mul_le_mul_left t.main.count j.isLt)
    rw [Nat.mul_succ]
    exact Nat.add_lt_add_left i.isLt _⟩
  have heq : lane t.start k.val = lane (slice t.main (t.offsets.get j)).shifted i.val := by
    funext q
    exact packed t.main q.val i t.offsets j
  rw [Multi.unique hs ((slice t.main (t.offsets.get j)).atShift i.val), ← heq]
  apply weaken _ h.1
  apply rewind k.isLt
  let dst : Rows := fun j => Sliced.target t.count t.frames (Fin.ofNat 60 j) 12
  have eq : lane (t.words.foldl (Sliced.turn t.count) t.start) k.val = lane dst k.val := by
    funext q
    have he := congrArg (fun x => byte x k.val) (h.2 q)
    rw [byte_choose k.isLt (by decide), ite_eq_right hm] at he
    simp only [lane, dst, show Fin.ofNat 60 q.val = q from Fin.ext (Nat.mod_eq_of_lt q.isLt)]
    exact he
  rw [eq]
  exact replayBound ⟨t.count, dst, t.frames, []⟩ (by
    intro q
    change dst q.val = Sliced.target t.count t.frames q 12
    unfold dst
    rw [show Fin.ofNat 60 q.val = q from Fin.ext (Nat.mod_eq_of_lt q.isLt)]) k

end TailGroup
end Fto.Physical.KeyBatch
