import Fto.KeyBatch
import Fto.Multi

namespace Fto.Physical.KeyBatch
open Sliced Algebra

structure TailSlice where
  main : Page
  offset : Multi.Coord
  frames : Nat
  words : List Nat
  marked : Nat

namespace TailSlice

/-- Inverse of the three tip rows followed by the two ring rows. -/
private def slot (j : Nat) : (Fin 3 × Tip) ⊕ (Fin 2 × Fin 4 × Fin 3) :=
  let k := byte 0x232221201f1e3a3b391d1c1b1a1918373836343533313230262f292c282e2d27252b242a050e02110b14081713070d01160a1004090c0015060f0312 j
  if k < 36 then .inl (Fin.ofNat 3 (k / 12), Fin.ofNat 12 k)
  else .inr (Fin.ofNat 2 ((k - 36) / 12), Fin.ofNat 4 (k / 3), Fin.ofNat 3 k)

private theorem tipSlot : ∀ r i, slot (tipSite r i).val = .inl (r,i) := by decide +kernel
private theorem ringSlot : ∀ r f i, slot (ringSite r f i).val = .inr (r,f,i) := by decide +kernel

def shifted (t : TailSlice) : Rows := fun j =>
  t.main.batch.start (match slot j with
    | .inl (r,i) => tipSite r (Shell.perm t.offset.1 i)
    | .inr (r,f,i) => ringSite r f (i + Algebra.offset t.offset.2 f)).val

theorem atShift (t : TailSlice) (k : Nat) :
    Multi.AtShift (lane t.main.batch.start k) t.offset (lane t.shifted k) := by
  constructor
  · intro r i
    simp only [lane, shifted, tipSlot]
  · intro r f i
    simp only [lane, shifted, ringSlot]

def batch (t : TailSlice) : Batch := ⟨t.main.count, t.shifted, t.frames, t.words⟩

/-- Zero marker bytes bypass the comparison. All other bytes select the
replay result, regardless of which bits of the marker are set. -/
def ok (t : TailSlice) : Bool :=
  decide (t.words.length ≤ 22) && decide (∀ q : Site,
    let expected := Sliced.target t.main.count t.frames q 12
    choose expected (t.words.foldl (Sliced.turn t.main.count) t.shifted q.val)
      (mask t.main.count t.marked 0) = expected)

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

theorem solve {t : TailSlice} (h : t.ok = true) (i : Fin t.main.count)
    (hm : byte t.marked i.val ≠ 0) (s : State)
    (hs : Multi.AtShift (lane t.main.batch.start i.val) t.offset s) : within s 22 := by
  simp only [ok, Bool.and_eq_true, decide_eq_true_eq] at h
  rw [Multi.unique hs (t.atShift i.val)]
  apply weaken _ h.1
  apply rewind i.isLt
  let dst : Rows := fun j => Sliced.target t.main.count t.frames (Fin.ofNat 60 j) 12
  have eq : lane (t.words.foldl (Sliced.turn t.main.count) t.shifted) i.val = lane dst i.val := by
    funext q
    have he := congrArg (fun x => byte x i.val) (h.2 q)
    rw [byte_choose i.isLt (by decide), ite_eq_right hm] at he
    simp only [lane, dst, show Fin.ofNat 60 q.val = q from Fin.ext (Nat.mod_eq_of_lt q.isLt)]
    exact he
  rw [eq]
  exact replayBound ⟨t.main.count, dst, t.frames, []⟩ (by
    intro q
    change dst q.val = Sliced.target t.main.count t.frames q 12
    unfold dst
    rw [show Fin.ofNat 60 q.val = q from Fin.ext (Nat.mod_eq_of_lt q.isLt)]) i

end TailSlice
end Fto.Physical.KeyBatch
