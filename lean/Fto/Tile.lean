import Fto.Fibre
import Fto.CornerRows

namespace Fto.Fibre
open Sliced

/-- One fixed assignment of the 36 edge and centre labels, with an
    independently chosen word and final frame for every corner lane.
    One byte stores two consecutive four-bit moves in the same lane. -/
structure Tile where
  base : Nat
  frames : Nat
  pairs : List Nat

namespace Tile
def state (t : Tile) : State := readSite t.base

def start (t : Tile) : Rows := fun j =>
  if j < 24 then cornerRows j
  else ones 11520 * t.state (Fin.ofNat 60 j)

def moves : List Nat → List Nat
  | [] => []
  | p :: ps =>
    let mask := ones 11520 * 15
    (p &&& mask) :: ((p >>> 4) &&& mask) :: moves ps

def batch (t : Tile) : Batch := ⟨11520, t.start, t.frames, moves t.pairs⟩
def good (t : Tile) := Sliced.good t.batch

theorem lane_start (t : Tile) (i : Fin 11520) :
    lane t.batch.start i.val = join t.state (corner i) := by
  funext j
  change byte (t.start j.val) i.val = _
  unfold start join
  split
  · rfl
  · rw [show Fin.ofNat 60 j.val = j from Fin.ext (Nat.mod_eq_of_lt j.isLt)]
    exact byte_repeat i.isLt (Nat.mod_lt _ (by decide))

theorem sound (t : Tile) (h : t.good = true) (i : Fin 11520) :
    within (join t.state (corner i)) 32 := by
  rw [← lane_start]
  exact Sliced.sound t.batch h i
end Tile
end Fto.Fibre
