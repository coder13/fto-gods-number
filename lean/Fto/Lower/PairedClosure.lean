import Fto.Lower.CheckerSymmetry
import Fto.Lower.PairedConcrete

namespace Fto.Lower.PairedClosure
open Fto Fto.Orbit Fto.Lower.CheckerSymmetry Fto.Lower.PairedConcrete

inductive Seed : State → Prop where
  | seed0 : Seed (run (Fto.Orbit.frame 7) u0)
  | seed1 : Seed (run (Fto.Orbit.frame 11) u1)
  | seed2 : Seed (run (Fto.Orbit.frame 1) u2)
  | seed3 : Seed (run (Fto.Orbit.frame 11) u3)
  | seed4 : Seed (run (Fto.Orbit.frame 0) u4)
  | seed5 : Seed (run (Fto.Orbit.frame 10) u5)
  | seed6 : Seed (run (Fto.Orbit.frame 2) u6)
  | seed7 : Seed (run (Fto.Orbit.frame 10) u7)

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

theorem closureCovered {s : State} (h : From Seed s) : Fto.Lower.CheckerSymmetry.covered 23 s :=
  coveredFrom (fun _ hs => seedCovered hs) h

end Fto.Lower.PairedClosure
