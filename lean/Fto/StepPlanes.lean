import Fto.EdgeStep

namespace Fto.Physical.ProductGraph.StepPlanes
open Projection SingleSide

set_option maxHeartbeats 5000000

/-- Generator 2 acts by three-cycles. The remaining colour maps are involutions
or identities. Leave out-of-range queries unchanged. -/
private def inv (k : Gen) (x : Nat) : Nat :=
  if x < 60 then
    let y := Orbit.col (gen k) x
    if k.val = 2 then Orbit.col (gen k) y else y
  else x

private theorem bounds : ∀ k : Gen, ∀ i : Site, Orbit.col (gen k) i.val < 60 :=
  by decide +kernel

private theorem cancels : ∀ k : Gen, ∀ i : Site,
    inv k (Orbit.col (gen k) i.val) = i.val ∧ Orbit.col (gen k) (inv k i.val) = i.val :=
  by decide +kernel

private theorem lookup (k : Gen) (y x : Nat) (hy : y < 60) :
    y = inv k x ↔ Orbit.col (gen k) y = x := by
  by_cases hx : x < 60
  · constructor
    · intro h
      rw [h]
      exact (cancels k ⟨x,hx⟩).2
    · intro h
      rw [← h]
      exact (cancels k ⟨y,hy⟩).1.symm
  · have hb : Orbit.col (gen k) y < 60 := bounds k ⟨y,hy⟩
    rw [inv, ite_eq_right hx]
    omega

def frame (p : Site → Nat → Nat) (k : Gen) (j : Site) (x : Nat) : Nat :=
  p (Orbit.pos (gen k) j) (inv k x)

theorem frame_read (p : Site → Nat → Nat)
    (hp : ∀ (i : E) (j : Site) (x : Nat), (p j x).testBit i.val = decide (EdgeCodec.state i j = x))
    (k : Gen) (i : E) (j : Site) (x : Nat) :
    (frame p k j x).testBit i.val = decide (act k (EdgeCodec.state i) j = x) := by
  rw [frame,hp]
  simp only [lookup k _ x (EdgeCodec.small i (Orbit.pos (gen k) j))]
  rfl

private theorem small (w : List Gen) (s : State) (hs : Small s) : Small (transform w s) := by
  induction w with
  | nil => exact hs
  | cons k _ ih => exact fun j => bounds k ⟨_,ih (Orbit.pos (gen k) j)⟩

private def pull (p : Site → Nat → Nat) (m : Move) : List Gen → Site → Nat → Nat
  | [], j, x => p (src m j) x
  | k :: w, j, x => pull p m w (Orbit.pos (gen k) j) (inv k x)

def moved (p : Site → Nat → Nat) (c : C) (m : Move) (j : Site) (x : Nat) : Nat :=
  pull p m (CentreGraph.word (CentreGraph.sym (CentreGraph.code c m))) j x

theorem read (p : Site → Nat → Nat)
    (hp : ∀ (i : E) (j : Site) (x : Nat), (p j x).testBit i.val = decide (EdgeCodec.state i j = x))
    (q : Slot) (m : Move) (j : Site) (x : Nat) :
    (moved p (row q) m j x).testBit (col q).val = decide (edgeAfter q m j = x) := by
  unfold moved edgeAfter
  generalize CentreGraph.word _ = w
  induction w generalizing j x with
  | nil => exact hp (col q) (src m j) x
  | cons k w ih =>
    rw [pull, ih]
    have hs := small w (step (EdgeCodec.state (col q)) m)
      (fun i => EdgeCodec.small (col q) (src m i))
    simp only [lookup k _ x (hs (Orbit.pos (gen k) j))]
    rfl

end Fto.Physical.ProductGraph.StepPlanes
