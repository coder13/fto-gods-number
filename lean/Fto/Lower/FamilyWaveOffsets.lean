import Fto.Lower.FamilyWaveDual
import Fto.Sliced

/-! Packed verification of conditional replacements for every edge
offset. A lane stores the proposed shortcut followed by the inverse
of the original continuation. Its last 24 labels are the colour test. -/
namespace Fto.Lower.FamilyWaveOffsets
open Sliced FamilyWaveDual

def decode (i : Nat) : List Nat → List Move
  | [] => []
  | w :: ws =>
    if byte w i < 16 then Fin.ofNat 16 (byte w i) :: decode i ws else decode i ws

theorem length_le (i : Nat) (ws : List Nat) : (decode i ws).length ≤ ws.length := by
  induction ws with
  | nil => exact Nat.le_refl _
  | cons w ws ih =>
    rw [decode]
    split
    · exact Nat.succ_le_succ ih
    · exact Nat.le.step ih

theorem eval {n i : Nat} (hi : i < n) (r : Rows) (ws : List Nat) :
    run (lane r i) (decode i ws) = lane (ws.foldl (turn n) r) i := by
  induction ws generalizing r with
  | nil => rfl
  | cons w ws ih =>
    rw [List.foldl_cons, ← ih (turn n r w), advance hi, decode]
    split <;> rfl

structure Book where
  n : Nat
  short : List Nat
  reverseOriginal : List Nat

def initialRows (n : Nat) : Rows := fun j => ones n * j
def output (b : Book) : Rows :=
  b.reverseOriginal.foldl (turn b.n) (b.short.foldl (turn b.n) (initialRows b.n))
def checked (b : Book) : Bool :=
  decide (∀ p : Site, p.val < 36 → output b p.val = initialRows b.n p.val)

def rule (b : Book) (i : Nat) : Rule :=
  ⟨undo (decode i b.reverseOriginal),decode i b.short⟩

theorem symbols (b : Book) (i : Fin b.n) (p : Site) :
    (source (difference (rule b i.val)) p).val = lane (output b) i.val p := by
  let labels : State := fun q => q.val
  have e : labels = lane (initialRows b.n) i.val := by
    funext j
    exact (byte_repeat i.isLt (show j.val < 256 by omega)).symm
  change labels _ = _
  rw [← run_source labels (difference (rule b i.val)) p, e]
  unfold difference rule
  simp only [undo_undo,run_append,eval i.isLt]
  rfl

/-- Both prefix budgets use the same theorem. Each target may select
a different rule depending on the colours at its intermediate state. -/
theorem shortcut (b : Book) (ok : checked b = true) (i : Fin b.n) (s : State)
    (budget : b.short.length ≤ 23)
    (prefixCost : within s (23 - b.short.length))
    (test : agrees (rule b i.val) s) :
    within (run s (rule b i.val).original) 23 := by
  let r := rule b i.val
  have same : run s (difference r) = s := by
    funext p
    rw [run_source]
    by_cases hp : p.val < 36
    · apply congrArg s
      apply Fin.ext
      rw [symbols b i p]
      unfold lane
      unfold checked at ok
      have q := of_decide_eq_true ok
      rw [q p hp]
      exact byte_repeat i.isLt (by omega)
    · exact test p (by omega)
  rw [difference, run_append] at same
  have eq := (run_eq _ _ _).mp same
  rw [undo_undo] at eq
  change within (run s r.original) 23
  rw [← eq]
  apply prepend (u := undo r.shortcut) (n := 23 - b.short.length)
  · rwa [run_undo]
  · rw [undo_length]
    have h : r.shortcut.length ≤ b.short.length := length_le i.val b.short
    omega

end Fto.Lower.FamilyWaveOffsets
