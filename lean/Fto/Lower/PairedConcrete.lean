import Fto.Lower.GlobalCheckerSwap
namespace Fto.Lower.PairedConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerSwap Fto.Lower.GlobalCheckerBBridge
set_option maxHeartbeats 2000000000

def u0 : List Move := ([0,9,10,1,3,2,9,13,14,8,10,9,9] : List Nat).map (Fin.ofNat 16)
def v0 : List Move := ([0,9,10,1,3,2,9,13,14,8,10,1,1] : List Nat).map (Fin.ofNat 16)
def d0 : List Shift := ([1] : List Nat).map (Fin.ofNat 8)
theorem aligned0 : run (run (Fto.Orbit.frame 7) u0) ((d0).map move) =
    run (Fto.Orbit.frame 7) v0 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u0) ((d0).map move) j =
      run (Fto.Orbit.frame 7) v0 j := by decide +kernel
  exact h j
theorem covered0 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u0) (w.map move)) 23 := by
  exact coverAlignedA 7 7 u0 v0 d0 w (by decide) (by decide)
    aligned0 (Fto.Lower.GlobalCheckerBatch.fromTests d0 (by decide +kernel))

def u1 : List Move := ([2,14,11,12,1,3,9,8,15,2,5,12,13] : List Nat).map (Fin.ofNat 16)
def v1 : List Move := ([2,14,11,12,1,3,9,8,15,2,5,12,5] : List Nat).map (Fin.ofNat 16)
def d1 : List Shift := ([7] : List Nat).map (Fin.ofNat 8)
theorem aligned1 : run (run (Fto.Orbit.frame 11) u1) ((d1).map move) =
    run (Fto.Orbit.frame 11) v1 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u1) ((d1).map move) j =
      run (Fto.Orbit.frame 11) v1 j := by decide +kernel
  exact h j
theorem covered1 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u1) (w.map move)) 23 := by
  exact coverAlignedA 11 11 u1 v1 d1 w (by decide) (by decide)
    aligned1 (Fto.Lower.GlobalCheckerBatch.fromTests d1 (by decide +kernel))

def u2 : List Move := ([0,14,13,6,7,4,2,7,2,0,11,7,0] : List Nat).map (Fin.ofNat 16)
def v2 : List Move := ([0,14,13,6,7,4,2,7,2,0,11,7,8] : List Nat).map (Fin.ofNat 16)
def d2 : List Shift := ([0] : List Nat).map (Fin.ofNat 8)
theorem aligned2 : run (run (Fto.Orbit.frame 1) u2) ((d2).map move) =
    run (Fto.Orbit.frame 1) v2 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 1) u2) ((d2).map move) j =
      run (Fto.Orbit.frame 1) v2 j := by decide +kernel
  exact h j
theorem covered2 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) u2) (w.map move)) 23 := by
  exact coverAlignedA 1 1 u2 v2 d2 w (by decide) (by decide)
    aligned2 (Fto.Lower.GlobalCheckerBatch.fromTests d2 (by decide +kernel))

def u3 : List Move := ([6,15,1,0,15,6,4,10,3,4,1,15,8] : List Nat).map (Fin.ofNat 16)
def v3 : List Move := ([6,15,1,0,15,6,4,10,3,4,1,15,0] : List Nat).map (Fin.ofNat 16)
def d3 : List Shift := ([4] : List Nat).map (Fin.ofNat 8)
theorem aligned3 : run (run (Fto.Orbit.frame 11) u3) ((d3).map move) =
    run (Fto.Orbit.frame 11) v3 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u3) ((d3).map move) j =
      run (Fto.Orbit.frame 11) v3 j := by decide +kernel
  exact h j
theorem covered3 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u3) (w.map move)) 23 := by
  exact coverAlignedA 11 11 u3 v3 d3 w (by decide) (by decide)
    aligned3 (Fto.Lower.GlobalCheckerBatch.fromTests d3 (by decide +kernel))

def u4 : List Move := ([1,11,15,5,8,14,3,6,5,9,11,1,1] : List Nat).map (Fin.ofNat 16)
def v4 : List Move := ([1,11,15,5,8,14,3,6,5,9,11,9,9] : List Nat).map (Fin.ofNat 16)
def d4 : List Shift := ([5] : List Nat).map (Fin.ofNat 8)
theorem aligned4 : run (run (Fto.Orbit.frame 0) u4) ((d4).map move) =
    run (Fto.Orbit.frame 0) v4 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u4) ((d4).map move) j =
      run (Fto.Orbit.frame 0) v4 j := by decide +kernel
  exact h j
theorem covered4 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u4) (w.map move)) 23 := by
  exact coverAlignedA 0 0 u4 v4 d4 w (by decide) (by decide)
    aligned4 (Fto.Lower.GlobalCheckerBatch.fromTests d4 (by decide +kernel))

def u5 : List Move := ([4,0,2,15,5,1,4,7,7,0,6,3,10] : List Nat).map (Fin.ofNat 16)
def v5 : List Move := ([4,0,2,15,5,1,4,7,7,0,6,3,2] : List Nat).map (Fin.ofNat 16)
def d5 : List Shift := ([6] : List Nat).map (Fin.ofNat 8)
theorem aligned5 : run (run (Fto.Orbit.frame 10) u5) ((d5).map move) =
    run (Fto.Orbit.frame 10) v5 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u5) ((d5).map move) j =
      run (Fto.Orbit.frame 10) v5 j := by decide +kernel
  exact h j
theorem covered5 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u5) (w.map move)) 23 := by
  exact coverAlignedA 10 10 u5 v5 d5 w (by decide) (by decide)
    aligned5 (Fto.Lower.GlobalCheckerBatch.fromTests d5 (by decide +kernel))

def u6 : List Move := ([1,2,8,6,10,7,6,4,15,5,9,11,10] : List Nat).map (Fin.ofNat 16)
def v6 : List Move := ([1,2,8,6,10,7,6,4,15,5,9,11,2] : List Nat).map (Fin.ofNat 16)
def d6 : List Shift := ([6] : List Nat).map (Fin.ofNat 8)
theorem aligned6 : run (run (Fto.Orbit.frame 2) u6) ((d6).map move) =
    run (Fto.Orbit.frame 2) v6 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u6) ((d6).map move) j =
      run (Fto.Orbit.frame 2) v6 j := by decide +kernel
  exact h j
theorem covered6 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u6) (w.map move)) 23 := by
  exact coverAlignedA 2 2 u6 v6 d6 w (by decide) (by decide)
    aligned6 (Fto.Lower.GlobalCheckerBatch.fromTests d6 (by decide +kernel))

def u7 : List Move := ([12,1,12,0,12,3,5,6,12,5,3,2,2] : List Nat).map (Fin.ofNat 16)
def v7 : List Move := ([12,1,12,0,12,3,5,6,12,5,3,10,10] : List Nat).map (Fin.ofNat 16)
def d7 : List Shift := ([6] : List Nat).map (Fin.ofNat 8)
theorem aligned7 : run (run (Fto.Orbit.frame 10) u7) ((d7).map move) =
    run (Fto.Orbit.frame 10) v7 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u7) ((d7).map move) j =
      run (Fto.Orbit.frame 10) v7 j := by decide +kernel
  exact h j
theorem covered7 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u7) (w.map move)) 23 := by
  exact coverAlignedA 10 10 u7 v7 d7 w (by decide) (by decide)
    aligned7 (Fto.Lower.GlobalCheckerBatch.fromTests d7 (by decide +kernel))

end Fto.Lower.PairedConcrete
