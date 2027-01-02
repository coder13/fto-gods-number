import Fto.Lower.GlobalFrontier
import Fto.Sliced

/-! Certificate for transporting a distinct list of short solutions
back along an arbitrary setup. The state count is for one such list.
Counting the projected shells remains a separate native calculation. -/
namespace Fto.Lower.GlobalFrontierLift
open GlobalPalette Orbit Sliced

/- Compare all adjacent states in parallel. Each bit plane stores the
comparison for one chosen bit of one site. A more significant difference
overwrites the result for all the less significant planes. -/
abbrev Plane := Site × Fin 8
def atBit (x : State) (b : Plane) := (x b.1).testBit b.2.val

def earlier : List Plane → State → State → Prop
  | [], _, _ => False
  | b::bs, x, y => (atBit x b = false ∧ atBit y b = true) ∨
      (atBit x b = atBit y b ∧ earlier bs x y)

private theorem strict (bs : List Plane) (x : State) : ¬ earlier bs x x := by
  induction bs with
  | nil => simp [earlier]
  | cons b bs ih => simp [earlier,ih]

private theorem trans {bs : List Plane} {x y z : State}
    (xy : earlier bs x y) (yz : earlier bs y z) : earlier bs x z := by
  induction bs with
  | nil => exact xy.elim
  | cons b bs ih =>
    rw [earlier] at xy yz ⊢
    rcases xy with ⟨a,b'⟩|⟨e,h⟩ <;> rcases yz with ⟨c,d⟩|⟨f,g⟩
    · simp [b'] at c
    · exact Or.inl ⟨a,f.symm.trans b'⟩
    · exact Or.inl ⟨e.trans c,d⟩
    · exact Or.inr ⟨e.trans f,ih h g⟩

def compareRows (n : Nat) (rows : Rows) : List Plane → Nat
  | [] => 0
  | b::bs =>
    let x := rows b.1.val >>> b.2.val
    let y := x >>> 8
    let diff := x ^^^ y
    (diff &&& y) ||| ((ones n ^^^ diff) &&& compareRows n rows bs)

private theorem bit_lane (rows : Rows) (p : Plane) (i : Nat) :
    (rows p.1.val >>> p.2.val).testBit (8*i) = atBit (lane rows i) p := by
  simp only [atBit,lane,byte,show 256 = 2^8 from rfl,Nat.testBit_mod_two_pow,
    p.2.isLt,decide_true,Bool.true_and,Nat.testBit_shiftRight]
  rw [Nat.add_comm]

private theorem bit_one {n i : Nat} (hi : i < n) :
    (ones n).testBit (8*i) = true := by
  have h := congrArg (fun k : Nat => k.testBit 0) (byte_repeat hi (by decide : 1 < 256))
  simpa only [byte,show 256 = 2^8 from rfl,Nat.testBit_mod_two_pow,
    Nat.testBit_shiftRight,Nat.mul_one,Nat.add_zero,show decide (0 < 8) = true from rfl,
    show Nat.testBit 1 0 = true from rfl,Bool.true_and] using h

private theorem cmp {n i : Nat} (hi : i < n) (rows : Rows) (bs : List Plane) :
    (compareRows n rows bs).testBit (8*i) = true ↔
      earlier bs (lane rows i) (lane rows (i+1)) := by
  induction bs with
  | nil => simp [earlier,compareRows]
  | cons b bs ih =>
    have next : ((rows b.1.val >>> b.2.val) >>> 8).testBit (8*i) =
        atBit (lane rows (i+1)) b := by
      rw [Nat.testBit_shiftRight,← bit_lane, Nat.mul_succ, Nat.add_comm 8]
    simp only [compareRows,earlier,Nat.testBit_or,Nat.testBit_and,Nat.testBit_xor,
      next,bit_lane,bit_one hi]
    cases atBit (lane rows i) b <;> cases atBit (lane rows (i+1)) b <;> simp [ih]

def sorted (n : Nat) (rows : Rows) (bs : List Plane) : Bool :=
  (compareRows (n-1) rows bs &&& ones (n-1)) == ones (n-1)

theorem distinct {n : Nat} {rows : Rows} {bs : List Plane}
    (good : sorted n rows bs = true)
    (i j : Fin n) (e : lane rows i.val = lane rows j.val) : i = j := by
  have next (k : Nat) (h : k < n-1) : earlier bs (lane rows k) (lane rows (k+1)) := by
    apply (cmp h rows bs).mp
    have hbit := congrArg (fun x : Nat => x.testBit (8*k)) (eq_of_beq good)
    simpa only [Nat.testBit_and,bit_one h,Bool.and_true] using hbit
  have less (a b : Nat) (lt : a < b) (lim : b < n) : earlier bs (lane rows a) (lane rows b) := by
    induction b with
    | zero => omega
    | succ b ih =>
      have h := next b (by omega)
      by_cases he : a = b
      · rwa [he]
      exact trans (ih (by omega) (by omega)) h
  apply Fin.ext
  rcases Nat.lt_trichotomy i.val j.val with lt|same|gt
  · have h := less _ _ lt j.isLt
    rw [e] at h
    exact False.elim (strict _ _ h)
  · exact same
  · have h := less _ _ gt i.isLt
    rw [e] at h
    exact False.elim (strict _ _ h)

/-- All these lanes have the same unnamed projection after turn 8. -/
theorem regroup {rows : Rows} {n : Nat}
    (edges : ∀ p : Site, 24 ≤ p.val → p.val < 36 →
      rows (src 8 p).val = ones n * frame 0 p)
    (centres : ∀ p : Site, 36 ≤ p.val →
      rows (src 8 p).val = rows (src 8 (triple p)).val)
    (i : Fin n) : Passes (step (lane rows i.val) 8) 0 := by
  have low : ∀ p : Site, frame 0 p < 256 := by decide +kernel
  constructor
  · intro p l u
    unfold step lane
    rw [edges p l u,byte_repeat i.isLt (low p)]
  · intro p l
    unfold step lane
    rw [centres p l]

/-- A common setup preserves distinctness, even when the corner and
centre assignments in the certificate differ. -/
theorem pullback {n : Nat} (x : Fin n → State)
    (unique : ∀ i j, x i = x j → i = j) (short : ∀ i, within (x i) 13)
    (p : List Move) (budget : p.length ≤ 10) :
    (∀ i j, run (x i) (undo p) = run (x j) (undo p) → i = j) ∧
    (∀ i, within (run (x i) (undo p)) 23) := by
  constructor
  · intro i j e
    apply unique
    have a : run (run (x i) (undo p)) p = x i := (run_eq _ _ _).mpr rfl
    have b : run (run (x j) (undo p)) p = x j := (run_eq _ _ _).mpr rfl
    rw [e,b] at a
    exact a.symm
  · intro i
    apply prepend (u:=p) (n:=13) _ (by omega)
    rw [show run (run (x i) (undo p)) p = x i from (run_eq _ _ _).mpr rfl]
    exact short i

end Fto.Lower.GlobalFrontierLift
