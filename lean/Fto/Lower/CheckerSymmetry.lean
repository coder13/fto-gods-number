import Fto.Lower.GlobalCheckerSwap
import Fto.Orbit

/-! Transport checkerboard coverage using the puzzle's verified symmetry generators. -/
namespace Fto.Lower.CheckerSymmetry
open Fto Fto.Algebra Fto.Orbit Fto.Lower.GlobalCheckerBBridge

def side (b : Bool) : Shift → Move := if b then bMove else move

-- Each generator sends each entire face class to a face class.
theorem classAction : ∀ (k : Generator) (a : Bool),
    ∃ b : Bool, ∀ m : Shift, ∃ n : Shift, mv k (side a n) = side b m := by
  decide +kernel

theorem transport {k : Generator} {a b : Bool} {s : State} {n : Nat}
    (h : ∀ w : List Shift, within (run s (w.map (side a))) n)
    (onto : ∀ m : Shift, ∃ x : Shift, mv k (side a x) = side b m) :
    ∀ w : List Shift, within (run (act k s) (w.map (side b))) n := by
  classical
  let pull : Shift → Shift := fun m => (onto m).choose
  have hp (m : Shift) : mv k (side a (pull m)) = side b m := (onto m).choose_spec
  intro w
  have he : run (act k s) (w.map (side b)) =
      act k (run s ((w.map pull).map (side a))) := by
    rw [equiv]
    have hw : (((w.map pull).map (side a)).map (mv k)) = w.map (side b) := by
      simp only [List.map_map]
      exact List.map_congr_left (fun x _ => hp x)
    rw [hw]
  rw [he]
  exact preserves k (h (w.map pull))

theorem transportClass {s : State} {n : Nat} (k : Generator) (a : Bool)
    (h : ∀ w : List Shift, within (run s (w.map (side a))) n) :
    ∃ b : Bool, ∀ w : List Shift, within (run (act k s) (w.map (side b))) n := by
  obtain ⟨b,hb⟩ := classAction k a
  exact ⟨b, transport h hb⟩

-- The predicate records which checkerboard class is covered, allowing
-- exchanging generators without duplicating the concrete certificates.
def covered (n : Nat) (s : State) : Prop :=
  ∃ b : Bool, ∀ w : List Shift, within (run s (w.map (side b))) n

theorem coveredAct {n : Nat} {s : State} (k : Generator)
    (h : covered n s) : covered n (act k s) := by
  obtain ⟨a,ha⟩ := h
  exact transportClass k a ha

theorem coveredFrom {P : State → Prop} {n : Nat}
    (h : ∀ s, P s → covered n s) {s : State} (hs : From P s) :
    covered n s := by
  induction hs with
  | start hp => exact h _ hp
  | change k _ ih => exact coveredAct k ih

-- A covered anchor certifies the entire selected checkerboard block,
-- including free rotations. The side is kept explicit for census adapters.
def sideBlock (b : Bool) (s t : State) : Prop :=
  ∃ (w : List Shift) (r : Fin 12),
    t = Fto.Lower.GlobalCheckerOrbit.rotate r (run s (w.map (side b)))

theorem coverSideBlock {b : Bool} {s t : State} {n : Nat}
    (h : ∀ w : List Shift, within (run s (w.map (side b))) n)
    (ht : sideBlock b s t) : within t n := by
  obtain ⟨w,r,rfl⟩ := ht
  exact Fto.Lower.GlobalCheckerOrbit.withinRotate r (h w)

theorem coveredBlock {s t : State} {n : Nat} (h : covered n s)
    (ht : ∀ b : Bool, (∀ w : List Shift, within (run s (w.map (side b))) n) →
      sideBlock b s t) : within t n := by
  obtain ⟨b,hb⟩ := h
  exact coverSideBlock hb (ht b hb)

end Fto.Lower.CheckerSymmetry
