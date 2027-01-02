import Fto.Lower.GlobalCheckerBatch
namespace Fto.Lower.PaletteExamples
open Fto Fto.Algebra Fto.Lower.GlobalCheckerBBridge
set_option maxHeartbeats 2000000000

def u0 : List Move := ([4, 3, 4, 14, 11, 6, 7, 12, 3, 0, 1, 2, 5] : List Nat).map (Fin.ofNat 16)
def v0 : List Move := ([3, 12, 14, 4, 6, 7, 11, 4, 3, 0, 1, 2, 5] : List Nat).map (Fin.ofNat 16)
def d0 : List Shift := ([6, 7, 6, 3, 6] : List Nat).map (Fin.ofNat 8)
theorem covered0 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u0) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u0) (d0.map bMove) =
      run (Fto.Orbit.frame 0) v0 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u0) (d0.map bMove) j =
        run (Fto.Orbit.frame 0) v0 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u0 v0 d0 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d0 (by decide +kernel))
#print axioms covered0

def u1 : List Move := ([11, 7, 12, 6, 7, 4, 14, 7, 11, 8, 1, 2, 5] : List Nat).map (Fin.ofNat 16)
def v1 : List Move := ([3, 12, 11, 14, 15, 6, 3, 7, 4, 8, 1, 2, 5] : List Nat).map (Fin.ofNat 16)
def d1 : List Shift := ([6, 1, 0, 1, 2, 1, 4] : List Nat).map (Fin.ofNat 8)
theorem covered1 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u1) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u1) (d1.map bMove) =
      run (Fto.Orbit.frame 0) v1 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u1) (d1.map bMove) j =
        run (Fto.Orbit.frame 0) v1 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u1 v1 d1 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d1 (by decide +kernel))
#print axioms covered1

def u2 : List Move := ([4, 6, 15, 6, 3, 12, 11, 7, 4, 0, 9, 2, 5] : List Nat).map (Fin.ofNat 16)
def v2 : List Move := ([3, 7, 3, 15, 4, 15, 3, 7, 14, 0, 9, 2, 5] : List Nat).map (Fin.ofNat 16)
def d2 : List Shift := ([7, 6, 7, 1, 2, 5, 7] : List Nat).map (Fin.ofNat 8)
theorem covered2 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u2) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u2) (d2.map bMove) =
      run (Fto.Orbit.frame 0) v2 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u2) (d2.map bMove) j =
        run (Fto.Orbit.frame 0) v2 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u2 v2 d2 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d2 (by decide +kernel))
#print axioms covered2

def u3 : List Move := ([3, 6, 3, 14, 3, 14, 7, 14, 3, 8, 9, 2, 5] : List Nat).map (Fin.ofNat 16)
def v3 : List Move := ([11, 14, 3, 12, 14, 4, 11, 7, 11, 8, 9, 2, 5] : List Nat).map (Fin.ofNat 16)
def d3 : List Shift := ([0, 6, 1, 7, 4, 6, 5, 6, 3] : List Nat).map (Fin.ofNat 8)
theorem covered3 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u3) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u3) (d3.map bMove) =
      run (Fto.Orbit.frame 0) v3 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u3) (d3.map bMove) j =
        run (Fto.Orbit.frame 0) v3 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u3 v3 d3 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d3 (by decide +kernel))
#print axioms covered3

def u4 : List Move := ([6, 7, 6, 12, 6, 3, 6, 7, 14, 0, 1, 10, 5] : List Nat).map (Fin.ofNat 16)
def v4 : List Move := ([3, 12, 14, 12, 3, 15, 6, 11, 4, 0, 1, 10, 5] : List Nat).map (Fin.ofNat 16)
def d4 : List Shift := ([1, 0, 7, 2, 4, 5, 3, 6] : List Nat).map (Fin.ofNat 8)
theorem covered4 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u4) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u4) (d4.map bMove) =
      run (Fto.Orbit.frame 0) v4 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u4) (d4.map bMove) j =
        run (Fto.Orbit.frame 0) v4 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u4 v4 d4 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d4 (by decide +kernel))
#print axioms covered4

def u5 : List Move := ([4, 6, 15, 4, 15, 14, 12, 3, 6, 8, 1, 10, 5] : List Nat).map (Fin.ofNat 16)
def v5 : List Move := ([3, 14, 3, 4, 6, 3, 6, 3, 7, 8, 1, 10, 5] : List Nat).map (Fin.ofNat 16)
def d5 : List Shift := ([0, 7, 1, 2, 4, 1, 3, 6, 1] : List Nat).map (Fin.ofNat 8)
theorem covered5 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u5) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u5) (d5.map bMove) =
      run (Fto.Orbit.frame 0) v5 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u5) (d5.map bMove) j =
        run (Fto.Orbit.frame 0) v5 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u5 v5 d5 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d5 (by decide +kernel))
#print axioms covered5

def u6 : List Move := ([11, 7, 11, 4, 15, 3, 12, 7, 4, 0, 9, 10, 5] : List Nat).map (Fin.ofNat 16)
def v6 : List Move := ([3, 7, 12, 14, 11, 4, 11, 6, 4, 0, 9, 10, 5] : List Nat).map (Fin.ofNat 16)
def d6 : List Shift := ([7, 1, 4, 7, 5, 0, 7] : List Nat).map (Fin.ofNat 8)
theorem covered6 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u6) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u6) (d6.map bMove) =
      run (Fto.Orbit.frame 0) v6 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u6) (d6.map bMove) j =
        run (Fto.Orbit.frame 0) v6 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u6 v6 d6 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d6 (by decide +kernel))
#print axioms covered6

def u7 : List Move := ([11, 4, 14, 7, 4, 6, 15, 4, 11, 8, 9, 10, 5] : List Nat).map (Fin.ofNat 16)
def v7 : List Move := ([3, 4, 11, 7, 6, 15, 12, 3, 14, 8, 9, 10, 5] : List Nat).map (Fin.ofNat 16)
def d7 : List Shift := ([5, 3, 6, 1, 2, 7] : List Nat).map (Fin.ofNat 8)
theorem covered7 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u7) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u7) (d7.map bMove) =
      run (Fto.Orbit.frame 0) v7 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u7) (d7.map bMove) j =
        run (Fto.Orbit.frame 0) v7 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u7 v7 d7 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d7 (by decide +kernel))
#print axioms covered7

def u8 : List Move := ([4, 7, 4, 11, 4, 6, 4, 7, 12, 0, 1, 2, 13] : List Nat).map (Fin.ofNat 16)
def v8 : List Move := ([12, 7, 11, 12, 15, 6, 4, 15, 4, 0, 1, 2, 13] : List Nat).map (Fin.ofNat 16)
def d8 : List Shift := ([2, 7, 6, 7, 6, 7, 2] : List Nat).map (Fin.ofNat 8)
theorem covered8 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u8) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u8) (d8.map bMove) =
      run (Fto.Orbit.frame 0) v8 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u8) (d8.map bMove) j =
        run (Fto.Orbit.frame 0) v8 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u8 v8 d8 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d8 (by decide +kernel))
#print axioms covered8

def u9 : List Move := ([3, 12, 14, 7, 6, 11, 7, 6, 15, 8, 1, 2, 13] : List Nat).map (Fin.ofNat 16)
def v9 : List Move := ([3, 14, 7, 3, 14, 12, 7, 3, 15, 8, 1, 2, 13] : List Nat).map (Fin.ofNat 16)
def d9 : List Shift := ([5, 0, 7, 2, 4, 1, 3, 6] : List Nat).map (Fin.ofNat 8)
theorem covered9 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u9) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u9) (d9.map bMove) =
      run (Fto.Orbit.frame 0) v9 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u9) (d9.map bMove) j =
        run (Fto.Orbit.frame 0) v9 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u9 v9 d9 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d9 (by decide +kernel))
#print axioms covered9

def u10 : List Move := ([3, 4, 7, 6, 12, 11, 7, 4, 15, 0, 9, 2, 13] : List Nat).map (Fin.ofNat 16)
def v10 : List Move := ([3, 4, 6, 7, 12, 11, 7, 4, 15, 0, 9, 2, 13] : List Nat).map (Fin.ofNat 16)
def d10 : List Shift := ([3, 6, 3, 2, 3] : List Nat).map (Fin.ofNat 8)
theorem covered10 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u10) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u10) (d10.map bMove) =
      run (Fto.Orbit.frame 0) v10 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u10) (d10.map bMove) j =
        run (Fto.Orbit.frame 0) v10 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u10 v10 d10 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d10 (by decide +kernel))
#print axioms covered10

def u11 : List Move := ([3, 12, 11, 14, 7, 3, 14, 15, 12, 8, 9, 2, 13] : List Nat).map (Fin.ofNat 16)
def v11 : List Move := ([11, 14, 12, 3, 14, 4, 11, 4, 11, 8, 9, 2, 13] : List Nat).map (Fin.ofNat 16)
def d11 : List Shift := ([1, 0, 1, 3, 0, 7, 0, 1] : List Nat).map (Fin.ofNat 8)
theorem covered11 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u11) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u11) (d11.map bMove) =
      run (Fto.Orbit.frame 0) v11 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u11) (d11.map bMove) j =
        run (Fto.Orbit.frame 0) v11 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u11 v11 d11 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d11 (by decide +kernel))
#print axioms covered11

def u12 : List Move := ([3, 7, 6, 4, 15, 14, 4, 6, 11, 0, 1, 10, 13] : List Nat).map (Fin.ofNat 16)
def v12 : List Move := ([6, 4, 15, 14, 12, 7, 14, 12, 14, 0, 1, 10, 13] : List Nat).map (Fin.ofNat 16)
def d12 : List Shift := ([7, 0, 3, 4] : List Nat).map (Fin.ofNat 8)
theorem covered12 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u12) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u12) (d12.map bMove) =
      run (Fto.Orbit.frame 0) v12 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u12) (d12.map bMove) j =
        run (Fto.Orbit.frame 0) v12 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u12 v12 d12 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d12 (by decide +kernel))
#print axioms covered12

def u13 : List Move := ([3, 4, 6, 12, 15, 6, 4, 7, 14, 8, 1, 10, 13] : List Nat).map (Fin.ofNat 16)
def v13 : List Move := ([11, 15, 4, 3, 4, 3, 12, 7, 6, 8, 1, 10, 13] : List Nat).map (Fin.ofNat 16)
def d13 : List Shift := ([4, 7, 5, 4, 1, 3, 4] : List Nat).map (Fin.ofNat 8)
theorem covered13 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u13) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u13) (d13.map bMove) =
      run (Fto.Orbit.frame 0) v13 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u13) (d13.map bMove) j =
        run (Fto.Orbit.frame 0) v13 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u13 v13 d13 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d13 (by decide +kernel))
#print axioms covered13

def u14 : List Move := ([3, 6, 7, 12, 15, 3, 4, 14, 15, 0, 9, 10, 13] : List Nat).map (Fin.ofNat 16)
def v14 : List Move := ([3, 14, 4, 14, 3, 15, 6, 12, 6, 0, 9, 10, 13] : List Nat).map (Fin.ofNat 16)
def d14 : List Shift := ([1, 6, 1, 6, 0, 6, 4, 1] : List Nat).map (Fin.ofNat 8)
theorem covered14 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u14) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u14) (d14.map bMove) =
      run (Fto.Orbit.frame 0) v14 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u14) (d14.map bMove) j =
        run (Fto.Orbit.frame 0) v14 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u14 v14 d14 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d14 (by decide +kernel))
#print axioms covered14

def u15 : List Move := ([12, 11, 15, 3, 6, 11, 7, 12, 3, 8, 9, 10, 13] : List Nat).map (Fin.ofNat 16)
def v15 : List Move := ([3, 4, 11, 4, 3, 12, 14, 11, 14, 8, 9, 10, 13] : List Nat).map (Fin.ofNat 16)
def d15 : List Shift := ([5, 3, 1, 3, 1, 3, 5] : List Nat).map (Fin.ofNat 8)
theorem covered15 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u15) (w.map bMove)) 23 := by
  have aligned : run (run (Fto.Orbit.frame 0) u15) (d15.map bMove) =
      run (Fto.Orbit.frame 0) v15 := by
    funext j
    have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u15) (d15.map bMove) j =
        run (Fto.Orbit.frame 0) v15 j := by decide +kernel
    exact h j
  exact coverAligned 0 0 u15 v15 d15 w (by decide) (by decide)
    aligned (Fto.Lower.GlobalCheckerBatch.fromTests d15 (by decide +kernel))
#print axioms covered15
end Fto.Lower.PaletteExamples
