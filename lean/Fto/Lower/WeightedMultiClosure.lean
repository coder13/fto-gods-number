import Fto.Lower.CheckerSymmetry
import Fto.Lower.WeightedMultiConcrete

namespace Fto.Lower.WeightedMultiClosure
open Fto Fto.Orbit Fto.Lower.CheckerSymmetry Fto.Lower.WeightedMultiConcrete

inductive Seed : State → Prop where
  | seed0 : Seed (run (Fto.Orbit.frame 0) a0)
  | seed1 : Seed (run (Fto.Orbit.frame 0) a1)
  | seed2 : Seed (run (Fto.Orbit.frame 0) a2)
  | seed3 : Seed (run (Fto.Orbit.frame 1) a3)
  | seed4 : Seed (run (Fto.Orbit.frame 2) a4)
  | seed5 : Seed (run (Fto.Orbit.frame 2) a5)
  | seed6 : Seed (run (Fto.Orbit.frame 2) a6)
  | seed7 : Seed (run (Fto.Orbit.frame 3) a7)
  | seed8 : Seed (run (Fto.Orbit.frame 4) a8)
  | seed9 : Seed (run (Fto.Orbit.frame 4) a9)
  | seed10 : Seed (run (Fto.Orbit.frame 4) a10)
  | seed11 : Seed (run (Fto.Orbit.frame 4) a11)
  | seed12 : Seed (run (Fto.Orbit.frame 4) a12)
  | seed13 : Seed (run (Fto.Orbit.frame 4) a13)
  | seed14 : Seed (run (Fto.Orbit.frame 5) a14)
  | seed15 : Seed (run (Fto.Orbit.frame 5) a15)
  | seed16 : Seed (run (Fto.Orbit.frame 6) a16)
  | seed17 : Seed (run (Fto.Orbit.frame 7) a17)
  | seed18 : Seed (run (Fto.Orbit.frame 7) a18)
  | seed19 : Seed (run (Fto.Orbit.frame 9) a19)
  | seed20 : Seed (run (Fto.Orbit.frame 10) a20)

theorem seedCovered {s : State} (h : Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s := by
  cases h with
  | seed0 => exact ⟨false, covered0⟩
  | seed1 => exact ⟨false, covered1⟩
  | seed2 => exact ⟨false, covered2⟩
  | seed3 => exact ⟨false, covered3⟩
  | seed4 => exact ⟨false, covered4⟩
  | seed5 => exact ⟨false, covered5⟩
  | seed6 => exact ⟨false, covered6⟩
  | seed7 => exact ⟨false, covered7⟩
  | seed8 => exact ⟨false, covered8⟩
  | seed9 => exact ⟨false, covered9⟩
  | seed10 => exact ⟨false, covered10⟩
  | seed11 => exact ⟨false, covered11⟩
  | seed12 => exact ⟨false, covered12⟩
  | seed13 => exact ⟨false, covered13⟩
  | seed14 => exact ⟨false, covered14⟩
  | seed15 => exact ⟨false, covered15⟩
  | seed16 => exact ⟨false, covered16⟩
  | seed17 => exact ⟨false, covered17⟩
  | seed18 => exact ⟨false, covered18⟩
  | seed19 => exact ⟨false, covered19⟩
  | seed20 => exact ⟨false, covered20⟩

theorem closureCovered {s : State} (h : From Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s :=
  coveredFrom (fun _ hs => seedCovered hs) h

end Fto.Lower.WeightedMultiClosure
