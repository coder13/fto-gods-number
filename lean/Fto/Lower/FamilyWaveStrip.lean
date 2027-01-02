import Fto.Lower.FamilyWaveFold

/-! A single packed evaluation of the shared prefix suffices to certify
both checkerboard entries. The shift consumes no entry budget. -/
namespace Fto.Lower.FamilyWaveStrip
open Sliced FamilyWaveOffsets

structure Pair where
  n : Nat
  frames : Nat
  common : List Nat
  ending : List Nat
  early : List Nat
  shift : List Nat

def base (p : Pair) : Rows := fun j => target p.n p.frames (Fin.ofNat 60 j) 12
def mid (p : Pair) := p.common.foldl (turn p.n) (base p)
def later (p : Pair) := p.ending.foldl (turn p.n) (mid p)
def sooner (p : Pair) := p.early.foldl (turn p.n) (mid p)
def agrees (p : Pair) : Bool :=
  decide (∀ j : Site, later p j.val = p.shift.foldl (turn p.n) (sooner p) j.val)

theorem root (p : Pair) (i : Fin p.n) : within (lane (base p) i.val) 0 := by
  let b : Batch := ⟨p.n,base p,p.frames,[]⟩
  apply replayBound b _ i
  intro j
  change target p.n p.frames (Fin.ofNat 60 j.val) 12 = target p.n p.frames j 12
  rw [show Fin.ofNat 60 j.val = j by apply Fin.ext; exact Nat.mod_eq_of_lt j.isLt]

theorem advanceBound {n i : Nat} (hi : i < n) (s : Rows) (path : List Nat)
    {k : Nat} (h : within (lane s i) k) :
    within (lane (path.foldl (turn n) s) i) (k + path.length) := by
  rw [← eval hi]
  apply prepend (u := undo (decode i path)) (n := k)
  · rwa [run_undo]
  · rw [undo_length]
    have l := length_le i path
    omega

theorem verify (p : Pair) (ok : agrees p = true) (i : Fin p.n) :
    within (lane (later p) i.val) (p.common.length+p.ending.length) ∧
    within (run (lane (later p) i.val) (undo (decode i.val p.shift)))
      (p.common.length+p.early.length) := by
  have m : within (lane (mid p) i.val) p.common.length := by
    simpa only [mid, Nat.zero_add] using advanceBound i.isLt _ p.common (root p i)
  have eq : lane (later p) i.val = run (lane (sooner p) i.val) (decode i.val p.shift) := by
    rw [eval i.isLt]
    funext j
    unfold agrees at ok
    unfold lane
    rw [of_decide_eq_true ok j]
  constructor
  · exact advanceBound i.isLt _ p.ending m
  · rw [eq,run_undo]
    exact advanceBound i.isLt _ p.early m

end Fto.Lower.FamilyWaveStrip
