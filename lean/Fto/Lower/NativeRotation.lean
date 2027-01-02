import Fto.Lower.FTOSymmetryTransport

namespace Fto.Lower.NativeRotation
open Fto
open Fto.Lower.FTOSymmetryTransport

def rot (r : Fin 12) (i : Site) : Site :=
  Fin.ofNat 60 (readSite (frameRow r.val) i)

private def inverses : Array Nat := #[0, 1, 2, 3, 8, 11, 9, 10, 4, 6, 7, 5]
private def turns : Array (Array Nat) := #[
  #[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
  #[5, 2, 1, 6, 7, 0, 3, 4, 13, 10, 9, 14, 15, 8, 11, 12],
  #[2, 5, 0, 7, 6, 1, 4, 3, 10, 13, 8, 15, 14, 9, 12, 11],
  #[1, 0, 5, 4, 3, 2, 7, 6, 9, 8, 13, 12, 11, 10, 15, 14],
  #[5, 0, 2, 3, 6, 1, 7, 4, 13, 8, 10, 11, 14, 9, 15, 12],
  #[0, 5, 1, 6, 3, 2, 4, 7, 8, 13, 9, 14, 11, 10, 12, 15],
  #[1, 2, 0, 7, 4, 5, 3, 6, 9, 10, 8, 15, 12, 13, 11, 14],
  #[2, 1, 5, 4, 7, 0, 6, 3, 10, 9, 13, 12, 15, 8, 14, 11],
  #[1, 5, 2, 3, 7, 0, 4, 6, 9, 13, 10, 11, 15, 8, 12, 14],
  #[2, 0, 1, 6, 4, 5, 7, 3, 10, 8, 9, 14, 12, 13, 15, 11],
  #[5, 1, 0, 7, 3, 2, 6, 4, 13, 9, 8, 15, 11, 10, 14, 12],
  #[0, 2, 5, 4, 6, 1, 3, 7, 8, 10, 13, 12, 14, 9, 11, 15]]
private def compositions : Array (Array Nat) := #[
  #[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
  #[1, 0, 3, 2, 5, 4, 7, 6, 9, 8, 11, 10],
  #[2, 3, 0, 1, 6, 7, 4, 5, 10, 11, 8, 9],
  #[3, 2, 1, 0, 7, 6, 5, 4, 11, 10, 9, 8],
  #[4, 6, 7, 5, 8, 10, 11, 9, 0, 2, 3, 1],
  #[5, 7, 6, 4, 9, 11, 10, 8, 1, 3, 2, 0],
  #[6, 4, 5, 7, 10, 8, 9, 11, 2, 0, 1, 3],
  #[7, 5, 4, 6, 11, 9, 8, 10, 3, 1, 0, 2],
  #[8, 11, 9, 10, 0, 3, 1, 2, 4, 7, 5, 6],
  #[9, 10, 8, 11, 1, 2, 0, 3, 5, 6, 4, 7],
  #[10, 9, 11, 8, 2, 1, 3, 0, 6, 5, 7, 4],
  #[11, 8, 10, 9, 3, 0, 2, 1, 7, 4, 6, 5]]

def inv (r : Fin 12) : Fin 12 := Fin.ofNat 12 inverses[r.val]!
def turn (r : Fin 12) (m : Move) : Move := Fin.ofNat 16 turns[r.val]![m.val]!
def next (f r : Fin 12) : Fin 12 := Fin.ofNat 12 compositions[r.val]![f.val]!
def image (r : Fin 12) (s : State) : State := fun i => s (rot r i)

set_option maxHeartbeats 0

theorem rot_turn : ∀ r : Fin 12, ∀ m : Move, ∀ i : Site,
    src m (rot r i) = rot r (src (turn r m) i) := by decide +kernel
theorem rot_inverse : ∀ r : Fin 12, ∀ i : Site, rot r (rot (inv r) i) = i := by
  decide +kernel
theorem rot_comp : ∀ f r : Fin 12, ∀ i : Site,
    rot f (rot r i) = rot (next f r) i := by decide +kernel

theorem commute (r : Fin 12) (s : State) (m : Move) :
    image r (step s m) = step (image r s) (turn r m) := by
  funext i
  exact congrArg s (rot_turn r m i)

theorem goals (r : Fin 12) (s : State) (h : goal s) : goal (image r s) := by
  obtain ⟨f, hf⟩ := h
  refine ⟨next f r, ?_⟩
  funext i
  change s (rot r i) = solved (rot (next f r) i)
  rw [hf]
  exact congrArg solved (rot_comp f r i)

theorem roundTrip (r : Fin 12) (s : State) : image (inv r) (image r s) = s := by
  funext i
  exact congrArg s (rot_inverse r i)

theorem within_rotation (r : Fin 12) (s : State) (n : Nat) :
    within (image r s) n ↔ within s n :=
  within_iff (image r) (image (inv r)) (turn r) (turn (inv r))
    (commute r) (commute (inv r)) (roundTrip r) (goals r) (goals (inv r)) s n

#print axioms within_rotation
end Fto.Lower.NativeRotation
