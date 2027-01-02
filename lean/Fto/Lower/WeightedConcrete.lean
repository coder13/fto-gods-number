import Fto.Lower.GlobalCheckerWeighted
namespace Fto.Lower.WeightedConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerWeighted
set_option maxHeartbeats 2000000000

def u0 : List Move := ([0,12,14,10,1,10,6,15,13,9,4,5,5] : List Nat).map (Fin.ofNat 16)
def v0 : List Move := ([0,12,14,10,1,10,6,15,13,9,4,2,13,10] : List Nat).map (Fin.ofNat 16)
def d0 : List Shift := ([3,2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq0 : run (run (Fto.Orbit.frame 0) u0) ((d0).map move) =
    run (Fto.Orbit.frame 0) v0 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u0) ((d0).map move) j =
      run (Fto.Orbit.frame 0) v0 j := by decide +kernel
  exact h j
theorem clear0 : clears d0 := by unfold clears; decide +kernel
theorem covered0 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u0) (w.map move)) 23 :=
  aligned 0 0 u0 v0 d0 w (by decide) (by decide) eq0 clear0

def u1 : List Move := ([1,4,15,4,13,11,1,4,2,0,10,9,9] : List Nat).map (Fin.ofNat 16)
def v1 : List Move := ([1,4,15,4,13,11,1,4,2,0,10,0,1,0] : List Nat).map (Fin.ofNat 16)
def d1 : List Shift := ([5,0,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq1 : run (run (Fto.Orbit.frame 0) u1) ((d1).map move) =
    run (Fto.Orbit.frame 0) v1 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u1) ((d1).map move) j =
      run (Fto.Orbit.frame 0) v1 j := by decide +kernel
  exact h j
theorem clear1 : clears d1 := by unfold clears; decide +kernel
theorem covered1 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u1) (w.map move)) 23 :=
  aligned 0 0 u1 v1 d1 w (by decide) (by decide) eq1 clear1

def u2 : List Move := ([8,6,9,12,3,4,1,4,10,7,11,0,0] : List Nat).map (Fin.ofNat 16)
def v2 : List Move := ([8,6,9,12,3,4,1,4,10,7,11,5,0,13] : List Nat).map (Fin.ofNat 16)
def d2 : List Shift := ([0,3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq2 : run (run (Fto.Orbit.frame 0) u2) ((d2).map move) =
    run (Fto.Orbit.frame 0) v2 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u2) ((d2).map move) j =
      run (Fto.Orbit.frame 0) v2 j := by decide +kernel
  exact h j
theorem clear2 : clears d2 := by unfold clears; decide +kernel
theorem covered2 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u2) (w.map move)) 23 :=
  aligned 0 0 u2 v2 d2 w (by decide) (by decide) eq2 clear2

def u3 : List Move := ([8,7,9,3,15,1,4,14,14,10,11,10,10] : List Nat).map (Fin.ofNat 16)
def v3 : List Move := ([8,7,9,3,15,1,4,14,14,10,11,8,10,0] : List Nat).map (Fin.ofNat 16)
def d3 : List Shift := ([6,4,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq3 : run (run (Fto.Orbit.frame 0) u3) ((d3).map move) =
    run (Fto.Orbit.frame 0) v3 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u3) ((d3).map move) j =
      run (Fto.Orbit.frame 0) v3 j := by decide +kernel
  exact h j
theorem clear3 : clears d3 := by unfold clears; decide +kernel
theorem covered3 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u3) (w.map move)) 23 :=
  aligned 0 0 u3 v3 d3 w (by decide) (by decide) eq3 clear3

def u4 : List Move := ([8,14,0,4,13,14,2,12,15,13,0,5,5] : List Nat).map (Fin.ofNat 16)
def v4 : List Move := ([8,14,0,4,13,14,2,12,15,13,0,1,13,9] : List Nat).map (Fin.ofNat 16)
def d4 : List Shift := ([3,1,7,5] : List Nat).map (Fin.ofNat 8)
theorem eq4 : run (run (Fto.Orbit.frame 0) u4) ((d4).map move) =
    run (Fto.Orbit.frame 0) v4 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u4) ((d4).map move) j =
      run (Fto.Orbit.frame 0) v4 j := by decide +kernel
  exact h j
theorem clear4 : clears d4 := by unfold clears; decide +kernel
theorem covered4 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u4) (w.map move)) 23 :=
  aligned 0 0 u4 v4 d4 w (by decide) (by decide) eq4 clear4

def u5 : List Move := ([10,14,1,8,9,5,15,9,11,6,11,13,13] : List Nat).map (Fin.ofNat 16)
def v5 : List Move := ([10,14,1,8,9,5,15,9,11,6,11,1,5,1] : List Nat).map (Fin.ofNat 16)
def d5 : List Shift := ([7,1,3,1] : List Nat).map (Fin.ofNat 8)
theorem eq5 : run (run (Fto.Orbit.frame 0) u5) ((d5).map move) =
    run (Fto.Orbit.frame 0) v5 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u5) ((d5).map move) j =
      run (Fto.Orbit.frame 0) v5 j := by decide +kernel
  exact h j
theorem clear5 : clears d5 := by unfold clears; decide +kernel
theorem covered5 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u5) (w.map move)) 23 :=
  aligned 0 0 u5 v5 d5 w (by decide) (by decide) eq5 clear5

def u6 : List Move := ([11,1,13,4,11,12,10,12,0,5,8,8,8] : List Nat).map (Fin.ofNat 16)
def v6 : List Move := ([11,1,13,4,11,12,10,12,0,5,8,2,8,10] : List Nat).map (Fin.ofNat 16)
def d6 : List Shift := ([4,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq6 : run (run (Fto.Orbit.frame 0) u6) ((d6).map move) =
    run (Fto.Orbit.frame 0) v6 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u6) ((d6).map move) j =
      run (Fto.Orbit.frame 0) v6 j := by decide +kernel
  exact h j
theorem clear6 : clears d6 := by unfold clears; decide +kernel
theorem covered6 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u6) (w.map move)) 23 :=
  aligned 0 0 u6 v6 d6 w (by decide) (by decide) eq6 clear6

def u7 : List Move := ([13,10,1,12,1,8,9,2,5,15,0,8,8] : List Nat).map (Fin.ofNat 16)
def v7 : List Move := ([13,10,1,12,1,8,9,2,5,15,0,13,0,13] : List Nat).map (Fin.ofNat 16)
def d7 : List Shift := ([4,7,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq7 : run (run (Fto.Orbit.frame 0) u7) ((d7).map move) =
    run (Fto.Orbit.frame 0) v7 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u7) ((d7).map move) j =
      run (Fto.Orbit.frame 0) v7 j := by decide +kernel
  exact h j
theorem clear7 : clears d7 := by unfold clears; decide +kernel
theorem covered7 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u7) (w.map move)) 23 :=
  aligned 0 0 u7 v7 d7 w (by decide) (by decide) eq7 clear7

def u8 : List Move := ([13,11,6,0,4,8,11,4,12,10,14,8,8] : List Nat).map (Fin.ofNat 16)
def v8 : List Move := ([13,11,6,0,4,8,11,4,12,10,14,5,0,5] : List Nat).map (Fin.ofNat 16)
def d8 : List Shift := ([4,3,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq8 : run (run (Fto.Orbit.frame 0) u8) ((d8).map move) =
    run (Fto.Orbit.frame 0) v8 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u8) ((d8).map move) j =
      run (Fto.Orbit.frame 0) v8 j := by decide +kernel
  exact h j
theorem clear8 : clears d8 := by unfold clears; decide +kernel
theorem covered8 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u8) (w.map move)) 23 :=
  aligned 0 0 u8 v8 d8 w (by decide) (by decide) eq8 clear8

def u9 : List Move := ([14,0,13,2,14,8,10,13,8,5,6,10,10] : List Nat).map (Fin.ofNat 16)
def v9 : List Move := ([14,0,13,2,14,8,10,13,8,5,6,0,10,8] : List Nat).map (Fin.ofNat 16)
def d9 : List Shift := ([6,0,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq9 : run (run (Fto.Orbit.frame 0) u9) ((d9).map move) =
    run (Fto.Orbit.frame 0) v9 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u9) ((d9).map move) j =
      run (Fto.Orbit.frame 0) v9 j := by decide +kernel
  exact h j
theorem clear9 : clears d9 := by unfold clears; decide +kernel
theorem covered9 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u9) (w.map move)) 23 :=
  aligned 0 0 u9 v9 d9 w (by decide) (by decide) eq9 clear9

def u10 : List Move := ([14,1,15,4,11,6,3,1,12,9,13,8,8] : List Nat).map (Fin.ofNat 16)
def v10 : List Move := ([14,1,15,4,11,6,3,1,12,9,13,1,0,1] : List Nat).map (Fin.ofNat 16)
def d10 : List Shift := ([4,1,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq10 : run (run (Fto.Orbit.frame 0) u10) ((d10).map move) =
    run (Fto.Orbit.frame 0) v10 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u10) ((d10).map move) j =
      run (Fto.Orbit.frame 0) v10 j := by decide +kernel
  exact h j
theorem clear10 : clears d10 := by unfold clears; decide +kernel
theorem covered10 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u10) (w.map move)) 23 :=
  aligned 0 0 u10 v10 d10 w (by decide) (by decide) eq10 clear10

def u11 : List Move := ([4,2,9,2,0,12,3,7,8,1,13,0,0] : List Nat).map (Fin.ofNat 16)
def v11 : List Move := ([4,2,9,2,0,12,3,7,8,1,13,1,8,1] : List Nat).map (Fin.ofNat 16)
def d11 : List Shift := ([0,1,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq11 : run (run (Fto.Orbit.frame 1) u11) ((d11).map move) =
    run (Fto.Orbit.frame 1) v11 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 1) u11) ((d11).map move) j =
      run (Fto.Orbit.frame 1) v11 j := by decide +kernel
  exact h j
theorem clear11 : clears d11 := by unfold clears; decide +kernel
theorem covered11 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) u11) (w.map move)) 23 :=
  aligned 1 1 u11 v11 d11 w (by decide) (by decide) eq11 clear11

def u12 : List Move := ([4,7,2,9,2,6,7,9,15,5,0,2,2] : List Nat).map (Fin.ofNat 16)
def v12 : List Move := ([4,7,2,9,2,6,7,9,15,5,0,13,2,5] : List Nat).map (Fin.ofNat 16)
def d12 : List Shift := ([2,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq12 : run (run (Fto.Orbit.frame 1) u12) ((d12).map move) =
    run (Fto.Orbit.frame 1) v12 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 1) u12) ((d12).map move) j =
      run (Fto.Orbit.frame 1) v12 j := by decide +kernel
  exact h j
theorem clear12 : clears d12 := by unfold clears; decide +kernel
theorem covered12 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) u12) (w.map move)) 23 :=
  aligned 1 1 u12 v12 d12 w (by decide) (by decide) eq12 clear12

def u13 : List Move := ([5,4,8,11,0,4,3,1,6,13,12,0,0] : List Nat).map (Fin.ofNat 16)
def v13 : List Move := ([5,4,8,11,0,4,3,1,6,13,12,2,0,10] : List Nat).map (Fin.ofNat 16)
def d13 : List Shift := ([0,2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq13 : run (run (Fto.Orbit.frame 1) u13) ((d13).map move) =
    run (Fto.Orbit.frame 1) v13 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 1) u13) ((d13).map move) j =
      run (Fto.Orbit.frame 1) v13 j := by decide +kernel
  exact h j
theorem clear13 : clears d13 := by unfold clears; decide +kernel
theorem covered13 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) u13) (w.map move)) 23 :=
  aligned 1 1 u13 v13 d13 w (by decide) (by decide) eq13 clear13

def u14 : List Move := ([7,10,0,3,0,2,7,6,5,3,0,9,9] : List Nat).map (Fin.ofNat 16)
def v14 : List Move := ([7,10,0,3,0,2,7,6,5,3,0,2,1,10] : List Nat).map (Fin.ofNat 16)
def d14 : List Shift := ([5,2,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq14 : run (run (Fto.Orbit.frame 1) u14) ((d14).map move) =
    run (Fto.Orbit.frame 1) v14 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 1) u14) ((d14).map move) j =
      run (Fto.Orbit.frame 1) v14 j := by decide +kernel
  exact h j
theorem clear14 : clears d14 := by unfold clears; decide +kernel
theorem covered14 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) u14) (w.map move)) 23 :=
  aligned 1 1 u14 v14 d14 w (by decide) (by decide) eq14 clear14

def u15 : List Move := ([15,10,14,8,1,15,4,11,8,3,10,8,8] : List Nat).map (Fin.ofNat 16)
def v15 : List Move := ([15,10,14,8,1,15,4,11,8,3,10,13,8,5] : List Nat).map (Fin.ofNat 16)
def d15 : List Shift := ([4,7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq15 : run (run (Fto.Orbit.frame 1) u15) ((d15).map move) =
    run (Fto.Orbit.frame 1) v15 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 1) u15) ((d15).map move) j =
      run (Fto.Orbit.frame 1) v15 j := by decide +kernel
  exact h j
theorem clear15 : clears d15 := by unfold clears; decide +kernel
theorem covered15 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) u15) (w.map move)) 23 :=
  aligned 1 1 u15 v15 d15 w (by decide) (by decide) eq15 clear15

def u16 : List Move := ([0,2,7,2,13,8,10,7,8,15,14,2,2] : List Nat).map (Fin.ofNat 16)
def v16 : List Move := ([0,2,7,2,13,8,10,7,8,15,14,0,10,0] : List Nat).map (Fin.ofNat 16)
def d16 : List Shift := ([2,0,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq16 : run (run (Fto.Orbit.frame 2) u16) ((d16).map move) =
    run (Fto.Orbit.frame 2) v16 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u16) ((d16).map move) j =
      run (Fto.Orbit.frame 2) v16 j := by decide +kernel
  exact h j
theorem clear16 : clears d16 := by unfold clears; decide +kernel
theorem covered16 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u16) (w.map move)) 23 :=
  aligned 2 2 u16 v16 d16 w (by decide) (by decide) eq16 clear16

def u17 : List Move := ([0,2,7,5,2,5,0,3,10,12,14,9,9] : List Nat).map (Fin.ofNat 16)
def v17 : List Move := ([0,2,7,5,2,5,0,3,10,12,14,5,1,5] : List Nat).map (Fin.ofNat 16)
def d17 : List Shift := ([5,3,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq17 : run (run (Fto.Orbit.frame 2) u17) ((d17).map move) =
    run (Fto.Orbit.frame 2) v17 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u17) ((d17).map move) j =
      run (Fto.Orbit.frame 2) v17 j := by decide +kernel
  exact h j
theorem clear17 : clears d17 := by unfold clears; decide +kernel
theorem covered17 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u17) (w.map move)) 23 :=
  aligned 2 2 u17 v17 d17 w (by decide) (by decide) eq17 clear17

def u18 : List Move := ([0,4,7,4,2,0,13,11,12,10,3,0,0] : List Nat).map (Fin.ofNat 16)
def v18 : List Move := ([0,4,7,4,2,0,13,11,12,10,3,1,0,9] : List Nat).map (Fin.ofNat 16)
def d18 : List Shift := ([0,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq18 : run (run (Fto.Orbit.frame 2) u18) ((d18).map move) =
    run (Fto.Orbit.frame 2) v18 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u18) ((d18).map move) j =
      run (Fto.Orbit.frame 2) v18 j := by decide +kernel
  exact h j
theorem clear18 : clears d18 := by unfold clears; decide +kernel
theorem covered18 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u18) (w.map move)) 23 :=
  aligned 2 2 u18 v18 d18 w (by decide) (by decide) eq18 clear18

def u19 : List Move := ([2,0,5,0,4,9,4,14,2,8,12,5,5] : List Nat).map (Fin.ofNat 16)
def v19 : List Move := ([2,0,5,0,4,9,4,14,2,8,12,9,13,9] : List Nat).map (Fin.ofNat 16)
def d19 : List Shift := ([3,5,7,5] : List Nat).map (Fin.ofNat 8)
theorem eq19 : run (run (Fto.Orbit.frame 2) u19) ((d19).map move) =
    run (Fto.Orbit.frame 2) v19 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u19) ((d19).map move) j =
      run (Fto.Orbit.frame 2) v19 j := by decide +kernel
  exact h j
theorem clear19 : clears d19 := by unfold clears; decide +kernel
theorem covered19 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u19) (w.map move)) 23 :=
  aligned 2 2 u19 v19 d19 w (by decide) (by decide) eq19 clear19

def u20 : List Move := ([2,7,0,9,5,1,5,0,15,4,14,9,9] : List Nat).map (Fin.ofNat 16)
def v20 : List Move := ([2,7,0,9,5,1,5,0,15,4,14,13,1,13] : List Nat).map (Fin.ofNat 16)
def d20 : List Shift := ([5,7,1,7] : List Nat).map (Fin.ofNat 8)
theorem eq20 : run (run (Fto.Orbit.frame 2) u20) ((d20).map move) =
    run (Fto.Orbit.frame 2) v20 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u20) ((d20).map move) j =
      run (Fto.Orbit.frame 2) v20 j := by decide +kernel
  exact h j
theorem clear20 : clears d20 := by unfold clears; decide +kernel
theorem covered20 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u20) (w.map move)) 23 :=
  aligned 2 2 u20 v20 d20 w (by decide) (by decide) eq20 clear20

def u21 : List Move := ([2,7,8,13,12,3,12,7,14,12,3,9,9] : List Nat).map (Fin.ofNat 16)
def v21 : List Move := ([2,7,8,13,12,3,12,7,14,12,3,5,1,13] : List Nat).map (Fin.ofNat 16)
def d21 : List Shift := ([5,3,1,7] : List Nat).map (Fin.ofNat 8)
theorem eq21 : run (run (Fto.Orbit.frame 2) u21) ((d21).map move) =
    run (Fto.Orbit.frame 2) v21 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u21) ((d21).map move) j =
      run (Fto.Orbit.frame 2) v21 j := by decide +kernel
  exact h j
theorem clear21 : clears d21 := by unfold clears; decide +kernel
theorem covered21 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u21) (w.map move)) 23 :=
  aligned 2 2 u21 v21 d21 w (by decide) (by decide) eq21 clear21

def u22 : List Move := ([2,7,13,2,8,10,7,0,8,14,11,9,9] : List Nat).map (Fin.ofNat 16)
def v22 : List Move := ([2,7,13,2,8,10,7,0,8,14,11,8,1,0] : List Nat).map (Fin.ofNat 16)
def d22 : List Shift := ([5,4,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq22 : run (run (Fto.Orbit.frame 2) u22) ((d22).map move) =
    run (Fto.Orbit.frame 2) v22 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u22) ((d22).map move) j =
      run (Fto.Orbit.frame 2) v22 j := by decide +kernel
  exact h j
theorem clear22 : clears d22 := by unfold clears; decide +kernel
theorem covered22 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u22) (w.map move)) 23 :=
  aligned 2 2 u22 v22 d22 w (by decide) (by decide) eq22 clear22

def u23 : List Move := ([2,8,11,12,6,2,4,15,1,12,6,5,5] : List Nat).map (Fin.ofNat 16)
def v23 : List Move := ([2,8,11,12,6,2,4,15,1,12,6,10,5,2] : List Nat).map (Fin.ofNat 16)
def d23 : List Shift := ([3,6,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq23 : run (run (Fto.Orbit.frame 2) u23) ((d23).map move) =
    run (Fto.Orbit.frame 2) v23 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u23) ((d23).map move) j =
      run (Fto.Orbit.frame 2) v23 j := by decide +kernel
  exact h j
theorem clear23 : clears d23 := by unfold clears; decide +kernel
theorem covered23 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u23) (w.map move)) 23 :=
  aligned 2 2 u23 v23 d23 w (by decide) (by decide) eq23 clear23

def u24 : List Move := ([2,15,8,3,15,11,13,7,11,12,14,5,5] : List Nat).map (Fin.ofNat 16)
def v24 : List Move := ([2,15,8,3,15,11,13,7,11,12,14,10,5,2] : List Nat).map (Fin.ofNat 16)
def d24 : List Shift := ([3,6,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq24 : run (run (Fto.Orbit.frame 2) u24) ((d24).map move) =
    run (Fto.Orbit.frame 2) v24 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u24) ((d24).map move) j =
      run (Fto.Orbit.frame 2) v24 j := by decide +kernel
  exact h j
theorem clear24 : clears d24 := by unfold clears; decide +kernel
theorem covered24 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u24) (w.map move)) 23 :=
  aligned 2 2 u24 v24 d24 w (by decide) (by decide) eq24 clear24

def u25 : List Move := ([7,1,13,9,0,2,11,4,5,2,6,0,0] : List Nat).map (Fin.ofNat 16)
def v25 : List Move := ([7,1,13,9,0,2,11,4,5,2,6,5,8,5] : List Nat).map (Fin.ofNat 16)
def d25 : List Shift := ([0,3,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq25 : run (run (Fto.Orbit.frame 2) u25) ((d25).map move) =
    run (Fto.Orbit.frame 2) v25 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u25) ((d25).map move) j =
      run (Fto.Orbit.frame 2) v25 j := by decide +kernel
  exact h j
theorem clear25 : clears d25 := by unfold clears; decide +kernel
theorem covered25 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u25) (w.map move)) 23 :=
  aligned 2 2 u25 v25 d25 w (by decide) (by decide) eq25 clear25

def u26 : List Move := ([7,5,15,2,7,8,13,14,13,6,4,10,10] : List Nat).map (Fin.ofNat 16)
def v26 : List Move := ([7,5,15,2,7,8,13,14,13,6,4,13,10,5] : List Nat).map (Fin.ofNat 16)
def d26 : List Shift := ([6,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq26 : run (run (Fto.Orbit.frame 2) u26) ((d26).map move) =
    run (Fto.Orbit.frame 2) v26 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u26) ((d26).map move) j =
      run (Fto.Orbit.frame 2) v26 j := by decide +kernel
  exact h j
theorem clear26 : clears d26 := by unfold clears; decide +kernel
theorem covered26 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u26) (w.map move)) 23 :=
  aligned 2 2 u26 v26 d26 w (by decide) (by decide) eq26 clear26

def u27 : List Move := ([7,8,5,2,14,4,2,14,14,13,10,8,8] : List Nat).map (Fin.ofNat 16)
def v27 : List Move := ([7,8,5,2,14,4,2,14,14,13,10,5,0,5] : List Nat).map (Fin.ofNat 16)
def d27 : List Shift := ([4,3,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq27 : run (run (Fto.Orbit.frame 2) u27) ((d27).map move) =
    run (Fto.Orbit.frame 2) v27 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u27) ((d27).map move) j =
      run (Fto.Orbit.frame 2) v27 j := by decide +kernel
  exact h j
theorem clear27 : clears d27 := by unfold clears; decide +kernel
theorem covered27 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u27) (w.map move)) 23 :=
  aligned 2 2 u27 v27 d27 w (by decide) (by decide) eq27 clear27

def u28 : List Move := ([7,14,2,6,9,12,11,5,4,11,0,10,10] : List Nat).map (Fin.ofNat 16)
def v28 : List Move := ([7,14,2,6,9,12,11,5,4,11,0,9,2,1] : List Nat).map (Fin.ofNat 16)
def d28 : List Shift := ([6,5,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq28 : run (run (Fto.Orbit.frame 2) u28) ((d28).map move) =
    run (Fto.Orbit.frame 2) v28 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u28) ((d28).map move) j =
      run (Fto.Orbit.frame 2) v28 j := by decide +kernel
  exact h j
theorem clear28 : clears d28 := by unfold clears; decide +kernel
theorem covered28 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u28) (w.map move)) 23 :=
  aligned 2 2 u28 v28 d28 w (by decide) (by decide) eq28 clear28

def u29 : List Move := ([8,2,4,7,2,9,0,1,10,8,13,2,2] : List Nat).map (Fin.ofNat 16)
def v29 : List Move := ([8,2,4,7,2,9,0,1,10,8,13,8,2,0] : List Nat).map (Fin.ofNat 16)
def d29 : List Shift := ([2,4,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq29 : run (run (Fto.Orbit.frame 2) u29) ((d29).map move) =
    run (Fto.Orbit.frame 2) v29 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u29) ((d29).map move) j =
      run (Fto.Orbit.frame 2) v29 j := by decide +kernel
  exact h j
theorem clear29 : clears d29 := by unfold clears; decide +kernel
theorem covered29 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u29) (w.map move)) 23 :=
  aligned 2 2 u29 v29 d29 w (by decide) (by decide) eq29 clear29

def u30 : List Move := ([8,2,7,4,5,10,5,4,3,12,2,2,2] : List Nat).map (Fin.ofNat 16)
def v30 : List Move := ([8,2,7,4,5,10,5,4,3,12,2,5,2,13] : List Nat).map (Fin.ofNat 16)
def d30 : List Shift := ([2,3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq30 : run (run (Fto.Orbit.frame 2) u30) ((d30).map move) =
    run (Fto.Orbit.frame 2) v30 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u30) ((d30).map move) j =
      run (Fto.Orbit.frame 2) v30 j := by decide +kernel
  exact h j
theorem clear30 : clears d30 := by unfold clears; decide +kernel
theorem covered30 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u30) (w.map move)) 23 :=
  aligned 2 2 u30 v30 d30 w (by decide) (by decide) eq30 clear30

def u31 : List Move := ([8,2,12,15,4,15,5,15,4,7,5,1,1] : List Nat).map (Fin.ofNat 16)
def v31 : List Move := ([8,2,12,15,4,15,5,15,4,7,5,0,1,8] : List Nat).map (Fin.ofNat 16)
def d31 : List Shift := ([1,0,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq31 : run (run (Fto.Orbit.frame 2) u31) ((d31).map move) =
    run (Fto.Orbit.frame 2) v31 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u31) ((d31).map move) j =
      run (Fto.Orbit.frame 2) v31 j := by decide +kernel
  exact h j
theorem clear31 : clears d31 := by unfold clears; decide +kernel
theorem covered31 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u31) (w.map move)) 23 :=
  aligned 2 2 u31 v31 d31 w (by decide) (by decide) eq31 clear31

def u32 : List Move := ([8,2,15,14,15,3,6,3,3,13,4,0,0] : List Nat).map (Fin.ofNat 16)
def v32 : List Move := ([8,2,15,14,15,3,6,3,3,13,4,2,0,10] : List Nat).map (Fin.ofNat 16)
def d32 : List Shift := ([0,2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq32 : run (run (Fto.Orbit.frame 2) u32) ((d32).map move) =
    run (Fto.Orbit.frame 2) v32 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u32) ((d32).map move) j =
      run (Fto.Orbit.frame 2) v32 j := by decide +kernel
  exact h j
theorem clear32 : clears d32 := by unfold clears; decide +kernel
theorem covered32 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u32) (w.map move)) 23 :=
  aligned 2 2 u32 v32 d32 w (by decide) (by decide) eq32 clear32

def u33 : List Move := ([8,10,4,11,12,10,12,7,12,3,13,1,1] : List Nat).map (Fin.ofNat 16)
def v33 : List Move := ([8,10,4,11,12,10,12,7,12,3,13,0,1,8] : List Nat).map (Fin.ofNat 16)
def d33 : List Shift := ([1,0,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq33 : run (run (Fto.Orbit.frame 2) u33) ((d33).map move) =
    run (Fto.Orbit.frame 2) v33 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u33) ((d33).map move) j =
      run (Fto.Orbit.frame 2) v33 j := by decide +kernel
  exact h j
theorem clear33 : clears d33 := by unfold clears; decide +kernel
theorem covered33 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u33) (w.map move)) 23 :=
  aligned 2 2 u33 v33 d33 w (by decide) (by decide) eq33 clear33

def u34 : List Move := ([10,15,14,2,7,0,6,15,1,13,7,2,2] : List Nat).map (Fin.ofNat 16)
def v34 : List Move := ([10,15,14,2,7,0,6,15,1,13,7,9,10,9] : List Nat).map (Fin.ofNat 16)
def d34 : List Shift := ([2,5,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq34 : run (run (Fto.Orbit.frame 2) u34) ((d34).map move) =
    run (Fto.Orbit.frame 2) v34 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u34) ((d34).map move) j =
      run (Fto.Orbit.frame 2) v34 j := by decide +kernel
  exact h j
theorem clear34 : clears d34 := by unfold clears; decide +kernel
theorem covered34 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u34) (w.map move)) 23 :=
  aligned 2 2 u34 v34 d34 w (by decide) (by decide) eq34 clear34

def u35 : List Move := ([11,7,11,0,11,13,8,2,15,5,6,13,13] : List Nat).map (Fin.ofNat 16)
def v35 : List Move := ([11,7,11,0,11,13,8,2,15,5,6,8,13,0] : List Nat).map (Fin.ofNat 16)
def d35 : List Shift := ([7,4,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq35 : run (run (Fto.Orbit.frame 2) u35) ((d35).map move) =
    run (Fto.Orbit.frame 2) v35 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u35) ((d35).map move) j =
      run (Fto.Orbit.frame 2) v35 j := by decide +kernel
  exact h j
theorem clear35 : clears d35 := by unfold clears; decide +kernel
theorem covered35 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u35) (w.map move)) 23 :=
  aligned 2 2 u35 v35 d35 w (by decide) (by decide) eq35 clear35

def u36 : List Move := ([12,3,8,1,11,0,13,15,13,8,15,0,0] : List Nat).map (Fin.ofNat 16)
def v36 : List Move := ([12,3,8,1,11,0,13,15,13,8,15,10,0,2] : List Nat).map (Fin.ofNat 16)
def d36 : List Shift := ([0,6,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq36 : run (run (Fto.Orbit.frame 2) u36) ((d36).map move) =
    run (Fto.Orbit.frame 2) v36 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u36) ((d36).map move) j =
      run (Fto.Orbit.frame 2) v36 j := by decide +kernel
  exact h j
theorem clear36 : clears d36 := by unfold clears; decide +kernel
theorem covered36 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u36) (w.map move)) 23 :=
  aligned 2 2 u36 v36 d36 w (by decide) (by decide) eq36 clear36

def u37 : List Move := ([12,7,10,5,8,5,10,4,8,4,10,0,0] : List Nat).map (Fin.ofNat 16)
def v37 : List Move := ([12,7,10,5,8,5,10,4,8,4,10,1,0,9] : List Nat).map (Fin.ofNat 16)
def d37 : List Shift := ([0,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq37 : run (run (Fto.Orbit.frame 2) u37) ((d37).map move) =
    run (Fto.Orbit.frame 2) v37 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u37) ((d37).map move) j =
      run (Fto.Orbit.frame 2) v37 j := by decide +kernel
  exact h j
theorem clear37 : clears d37 := by unfold clears; decide +kernel
theorem covered37 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u37) (w.map move)) 23 :=
  aligned 2 2 u37 v37 d37 w (by decide) (by decide) eq37 clear37

def u38 : List Move := ([13,1,7,9,5,11,8,1,5,15,4,5,5] : List Nat).map (Fin.ofNat 16)
def v38 : List Move := ([13,1,7,9,5,11,8,1,5,15,4,0,5,8] : List Nat).map (Fin.ofNat 16)
def d38 : List Shift := ([3,0,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq38 : run (run (Fto.Orbit.frame 2) u38) ((d38).map move) =
    run (Fto.Orbit.frame 2) v38 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u38) ((d38).map move) j =
      run (Fto.Orbit.frame 2) v38 j := by decide +kernel
  exact h j
theorem clear38 : clears d38 := by unfold clears; decide +kernel
theorem covered38 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u38) (w.map move)) 23 :=
  aligned 2 2 u38 v38 d38 w (by decide) (by decide) eq38 clear38

def u39 : List Move := ([13,2,5,7,13,8,3,4,7,11,15,5,5] : List Nat).map (Fin.ofNat 16)
def v39 : List Move := ([13,2,5,7,13,8,3,4,7,11,15,2,13,2] : List Nat).map (Fin.ofNat 16)
def d39 : List Shift := ([3,2,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq39 : run (run (Fto.Orbit.frame 2) u39) ((d39).map move) =
    run (Fto.Orbit.frame 2) v39 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u39) ((d39).map move) j =
      run (Fto.Orbit.frame 2) v39 j := by decide +kernel
  exact h j
theorem clear39 : clears d39 := by unfold clears; decide +kernel
theorem covered39 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u39) (w.map move)) 23 :=
  aligned 2 2 u39 v39 d39 w (by decide) (by decide) eq39 clear39

def u40 : List Move := ([13,9,10,13,9,4,14,8,9,10,6,8,8] : List Nat).map (Fin.ofNat 16)
def v40 : List Move := ([13,9,10,13,9,4,14,8,9,10,6,2,0,2] : List Nat).map (Fin.ofNat 16)
def d40 : List Shift := ([4,2,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq40 : run (run (Fto.Orbit.frame 2) u40) ((d40).map move) =
    run (Fto.Orbit.frame 2) v40 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u40) ((d40).map move) j =
      run (Fto.Orbit.frame 2) v40 j := by decide +kernel
  exact h j
theorem clear40 : clears d40 := by unfold clears; decide +kernel
theorem covered40 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u40) (w.map move)) 23 :=
  aligned 2 2 u40 v40 d40 w (by decide) (by decide) eq40 clear40

def u41 : List Move := ([15,11,5,3,14,2,11,14,14,11,15,0,0] : List Nat).map (Fin.ofNat 16)
def v41 : List Move := ([15,11,5,3,14,2,11,14,14,11,15,13,8,13] : List Nat).map (Fin.ofNat 16)
def d41 : List Shift := ([0,7,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq41 : run (run (Fto.Orbit.frame 2) u41) ((d41).map move) =
    run (Fto.Orbit.frame 2) v41 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u41) ((d41).map move) j =
      run (Fto.Orbit.frame 2) v41 j := by decide +kernel
  exact h j
theorem clear41 : clears d41 := by unfold clears; decide +kernel
theorem covered41 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u41) (w.map move)) 23 :=
  aligned 2 2 u41 v41 d41 w (by decide) (by decide) eq41 clear41

def u42 : List Move := ([10,13,1,0,4,15,10,15,3,6,0,5,5] : List Nat).map (Fin.ofNat 16)
def v42 : List Move := ([10,13,1,0,4,15,10,15,3,6,0,10,5,2] : List Nat).map (Fin.ofNat 16)
def d42 : List Shift := ([3,6,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq42 : run (run (Fto.Orbit.frame 3) u42) ((d42).map move) =
    run (Fto.Orbit.frame 3) v42 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 3) u42) ((d42).map move) j =
      run (Fto.Orbit.frame 3) v42 j := by decide +kernel
  exact h j
theorem clear42 : clears d42 := by unfold clears; decide +kernel
theorem covered42 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 3) u42) (w.map move)) 23 :=
  aligned 3 3 u42 v42 d42 w (by decide) (by decide) eq42 clear42

def u43 : List Move := ([12,1,3,7,9,10,15,9,10,0,7,8,8] : List Nat).map (Fin.ofNat 16)
def v43 : List Move := ([12,1,3,7,9,10,15,9,10,0,7,13,0,13] : List Nat).map (Fin.ofNat 16)
def d43 : List Shift := ([4,7,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq43 : run (run (Fto.Orbit.frame 3) u43) ((d43).map move) =
    run (Fto.Orbit.frame 3) v43 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 3) u43) ((d43).map move) j =
      run (Fto.Orbit.frame 3) v43 j := by decide +kernel
  exact h j
theorem clear43 : clears d43 := by unfold clears; decide +kernel
theorem covered43 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 3) u43) (w.map move)) 23 :=
  aligned 3 3 u43 v43 d43 w (by decide) (by decide) eq43 clear43

def u44 : List Move := ([1,7,8,2,6,0,2,1,5,9,5,13,13] : List Nat).map (Fin.ofNat 16)
def v44 : List Move := ([1,7,8,2,6,0,2,1,5,9,5,0,5,0] : List Nat).map (Fin.ofNat 16)
def d44 : List Shift := ([7,0,3,0] : List Nat).map (Fin.ofNat 8)
theorem eq44 : run (run (Fto.Orbit.frame 4) u44) ((d44).map move) =
    run (Fto.Orbit.frame 4) v44 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u44) ((d44).map move) j =
      run (Fto.Orbit.frame 4) v44 j := by decide +kernel
  exact h j
theorem clear44 : clears d44 := by unfold clears; decide +kernel
theorem covered44 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u44) (w.map move)) 23 :=
  aligned 4 4 u44 v44 d44 w (by decide) (by decide) eq44 clear44

def u45 : List Move := ([1,15,12,9,11,1,6,8,4,11,5,9,9] : List Nat).map (Fin.ofNat 16)
def v45 : List Move := ([1,15,12,9,11,1,6,8,4,11,5,0,1,0] : List Nat).map (Fin.ofNat 16)
def d45 : List Shift := ([5,0,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq45 : run (run (Fto.Orbit.frame 4) u45) ((d45).map move) =
    run (Fto.Orbit.frame 4) v45 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u45) ((d45).map move) j =
      run (Fto.Orbit.frame 4) v45 j := by decide +kernel
  exact h j
theorem clear45 : clears d45 := by unfold clears; decide +kernel
theorem covered45 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u45) (w.map move)) 23 :=
  aligned 4 4 u45 v45 d45 w (by decide) (by decide) eq45 clear45

def u46 : List Move := ([2,6,2,1,2,12,15,13,13,2,3,0,0] : List Nat).map (Fin.ofNat 16)
def v46 : List Move := ([2,6,2,1,2,12,15,13,13,2,3,1,8,1] : List Nat).map (Fin.ofNat 16)
def d46 : List Shift := ([0,1,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq46 : run (run (Fto.Orbit.frame 4) u46) ((d46).map move) =
    run (Fto.Orbit.frame 4) v46 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u46) ((d46).map move) j =
      run (Fto.Orbit.frame 4) v46 j := by decide +kernel
  exact h j
theorem clear46 : clears d46 := by unfold clears; decide +kernel
theorem covered46 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u46) (w.map move)) 23 :=
  aligned 4 4 u46 v46 d46 w (by decide) (by decide) eq46 clear46

def u47 : List Move := ([2,6,5,1,11,7,3,13,7,11,5,9,9] : List Nat).map (Fin.ofNat 16)
def v47 : List Move := ([2,6,5,1,11,7,3,13,7,11,5,0,1,0] : List Nat).map (Fin.ofNat 16)
def d47 : List Shift := ([5,0,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq47 : run (run (Fto.Orbit.frame 4) u47) ((d47).map move) =
    run (Fto.Orbit.frame 4) v47 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u47) ((d47).map move) j =
      run (Fto.Orbit.frame 4) v47 j := by decide +kernel
  exact h j
theorem clear47 : clears d47 := by unfold clears; decide +kernel
theorem covered47 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u47) (w.map move)) 23 :=
  aligned 4 4 u47 v47 d47 w (by decide) (by decide) eq47 clear47

def u48 : List Move := ([2,11,6,8,1,12,15,5,4,15,5,9,9] : List Nat).map (Fin.ofNat 16)
def v48 : List Move := ([2,11,6,8,1,12,15,5,4,15,5,0,1,0] : List Nat).map (Fin.ofNat 16)
def d48 : List Shift := ([5,0,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq48 : run (run (Fto.Orbit.frame 4) u48) ((d48).map move) =
    run (Fto.Orbit.frame 4) v48 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u48) ((d48).map move) j =
      run (Fto.Orbit.frame 4) v48 j := by decide +kernel
  exact h j
theorem clear48 : clears d48 := by unfold clears; decide +kernel
theorem covered48 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u48) (w.map move)) 23 :=
  aligned 4 4 u48 v48 d48 w (by decide) (by decide) eq48 clear48

def u49 : List Move := ([2,14,7,9,7,14,15,5,1,15,5,9,9] : List Nat).map (Fin.ofNat 16)
def v49 : List Move := ([2,14,7,9,7,14,15,5,1,15,5,0,1,0] : List Nat).map (Fin.ofNat 16)
def d49 : List Shift := ([5,0,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq49 : run (run (Fto.Orbit.frame 4) u49) ((d49).map move) =
    run (Fto.Orbit.frame 4) v49 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u49) ((d49).map move) j =
      run (Fto.Orbit.frame 4) v49 j := by decide +kernel
  exact h j
theorem clear49 : clears d49 := by unfold clears; decide +kernel
theorem covered49 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u49) (w.map move)) 23 :=
  aligned 4 4 u49 v49 d49 w (by decide) (by decide) eq49 clear49

def u50 : List Move := ([3,15,1,8,12,10,12,3,4,6,9,9,9] : List Nat).map (Fin.ofNat 16)
def v50 : List Move := ([3,15,1,8,12,10,12,3,4,6,9,10,9,2] : List Nat).map (Fin.ofNat 16)
def d50 : List Shift := ([5,6,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq50 : run (run (Fto.Orbit.frame 4) u50) ((d50).map move) =
    run (Fto.Orbit.frame 4) v50 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u50) ((d50).map move) j =
      run (Fto.Orbit.frame 4) v50 j := by decide +kernel
  exact h j
theorem clear50 : clears d50 := by unfold clears; decide +kernel
theorem covered50 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u50) (w.map move)) 23 :=
  aligned 4 4 u50 v50 d50 w (by decide) (by decide) eq50 clear50

def u51 : List Move := ([4,2,5,11,8,10,4,2,3,5,6,5,5] : List Nat).map (Fin.ofNat 16)
def v51 : List Move := ([4,2,5,11,8,10,4,2,3,5,6,0,13,0] : List Nat).map (Fin.ofNat 16)
def d51 : List Shift := ([3,0,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq51 : run (run (Fto.Orbit.frame 4) u51) ((d51).map move) =
    run (Fto.Orbit.frame 4) v51 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u51) ((d51).map move) j =
      run (Fto.Orbit.frame 4) v51 j := by decide +kernel
  exact h j
theorem clear51 : clears d51 := by unfold clears; decide +kernel
theorem covered51 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u51) (w.map move)) 23 :=
  aligned 4 4 u51 v51 d51 w (by decide) (by decide) eq51 clear51

def u52 : List Move := ([4,8,4,2,5,15,5,6,13,7,11,5,5] : List Nat).map (Fin.ofNat 16)
def v52 : List Move := ([4,8,4,2,5,15,5,6,13,7,11,0,5,8] : List Nat).map (Fin.ofNat 16)
def d52 : List Shift := ([3,0,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq52 : run (run (Fto.Orbit.frame 4) u52) ((d52).map move) =
    run (Fto.Orbit.frame 4) v52 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u52) ((d52).map move) j =
      run (Fto.Orbit.frame 4) v52 j := by decide +kernel
  exact h j
theorem clear52 : clears d52 := by unfold clears; decide +kernel
theorem covered52 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u52) (w.map move)) 23 :=
  aligned 4 4 u52 v52 d52 w (by decide) (by decide) eq52 clear52

def u53 : List Move := ([5,3,10,6,15,5,10,13,7,3,6,5,5] : List Nat).map (Fin.ofNat 16)
def v53 : List Move := ([5,3,10,6,15,5,10,13,7,3,6,0,13,0] : List Nat).map (Fin.ofNat 16)
def d53 : List Shift := ([3,0,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq53 : run (run (Fto.Orbit.frame 4) u53) ((d53).map move) =
    run (Fto.Orbit.frame 4) v53 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u53) ((d53).map move) j =
      run (Fto.Orbit.frame 4) v53 j := by decide +kernel
  exact h j
theorem clear53 : clears d53 := by unfold clears; decide +kernel
theorem covered53 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u53) (w.map move)) 23 :=
  aligned 4 4 u53 v53 d53 w (by decide) (by decide) eq53 clear53

def u54 : List Move := ([6,1,7,6,5,15,1,10,1,5,11,2,2] : List Nat).map (Fin.ofNat 16)
def v54 : List Move := ([6,1,7,6,5,15,1,10,1,5,11,1,10,9] : List Nat).map (Fin.ofNat 16)
def d54 : List Shift := ([2,1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq54 : run (run (Fto.Orbit.frame 4) u54) ((d54).map move) =
    run (Fto.Orbit.frame 4) v54 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u54) ((d54).map move) j =
      run (Fto.Orbit.frame 4) v54 j := by decide +kernel
  exact h j
theorem clear54 : clears d54 := by unfold clears; decide +kernel
theorem covered54 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u54) (w.map move)) 23 :=
  aligned 4 4 u54 v54 d54 w (by decide) (by decide) eq54 clear54

def u55 : List Move := ([6,5,14,7,12,1,15,10,10,5,6,9,9] : List Nat).map (Fin.ofNat 16)
def v55 : List Move := ([6,5,14,7,12,1,15,10,10,5,6,10,1,10] : List Nat).map (Fin.ofNat 16)
def d55 : List Shift := ([5,6,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq55 : run (run (Fto.Orbit.frame 4) u55) ((d55).map move) =
    run (Fto.Orbit.frame 4) v55 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u55) ((d55).map move) j =
      run (Fto.Orbit.frame 4) v55 j := by decide +kernel
  exact h j
theorem clear55 : clears d55 := by unfold clears; decide +kernel
theorem covered55 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u55) (w.map move)) 23 :=
  aligned 4 4 u55 v55 d55 w (by decide) (by decide) eq55 clear55

def u56 : List Move := ([6,13,7,14,11,15,13,11,12,1,13,2,2] : List Nat).map (Fin.ofNat 16)
def v56 : List Move := ([6,13,7,14,11,15,13,11,12,1,13,0,10,0] : List Nat).map (Fin.ofNat 16)
def d56 : List Shift := ([2,0,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq56 : run (run (Fto.Orbit.frame 4) u56) ((d56).map move) =
    run (Fto.Orbit.frame 4) v56 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u56) ((d56).map move) j =
      run (Fto.Orbit.frame 4) v56 j := by decide +kernel
  exact h j
theorem clear56 : clears d56 := by unfold clears; decide +kernel
theorem covered56 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u56) (w.map move)) 23 :=
  aligned 4 4 u56 v56 d56 w (by decide) (by decide) eq56 clear56

def u57 : List Move := ([10,5,9,8,12,6,10,1,1,13,6,5,5] : List Nat).map (Fin.ofNat 16)
def v57 : List Move := ([10,5,9,8,12,6,10,1,1,13,6,8,5,0] : List Nat).map (Fin.ofNat 16)
def d57 : List Shift := ([3,4,3,0] : List Nat).map (Fin.ofNat 8)
theorem eq57 : run (run (Fto.Orbit.frame 4) u57) ((d57).map move) =
    run (Fto.Orbit.frame 4) v57 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u57) ((d57).map move) j =
      run (Fto.Orbit.frame 4) v57 j := by decide +kernel
  exact h j
theorem clear57 : clears d57 := by unfold clears; decide +kernel
theorem covered57 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u57) (w.map move)) 23 :=
  aligned 4 4 u57 v57 d57 w (by decide) (by decide) eq57 clear57

def u58 : List Move := ([10,8,10,6,5,11,5,6,4,2,12,1,1] : List Nat).map (Fin.ofNat 16)
def v58 : List Move := ([10,8,10,6,5,11,5,6,4,2,12,10,9,10] : List Nat).map (Fin.ofNat 16)
def d58 : List Shift := ([1,6,5,6] : List Nat).map (Fin.ofNat 8)
theorem eq58 : run (run (Fto.Orbit.frame 4) u58) ((d58).map move) =
    run (Fto.Orbit.frame 4) v58 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u58) ((d58).map move) j =
      run (Fto.Orbit.frame 4) v58 j := by decide +kernel
  exact h j
theorem clear58 : clears d58 := by unfold clears; decide +kernel
theorem covered58 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u58) (w.map move)) 23 :=
  aligned 4 4 u58 v58 d58 w (by decide) (by decide) eq58 clear58

def u59 : List Move := ([11,1,8,15,10,7,6,2,14,15,0,1,1] : List Nat).map (Fin.ofNat 16)
def v59 : List Move := ([11,1,8,15,10,7,6,2,14,15,0,13,9,13] : List Nat).map (Fin.ofNat 16)
def d59 : List Shift := ([1,7,5,7] : List Nat).map (Fin.ofNat 8)
theorem eq59 : run (run (Fto.Orbit.frame 4) u59) ((d59).map move) =
    run (Fto.Orbit.frame 4) v59 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u59) ((d59).map move) j =
      run (Fto.Orbit.frame 4) v59 j := by decide +kernel
  exact h j
theorem clear59 : clears d59 := by unfold clears; decide +kernel
theorem covered59 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u59) (w.map move)) 23 :=
  aligned 4 4 u59 v59 d59 w (by decide) (by decide) eq59 clear59

def u60 : List Move := ([11,2,14,15,1,11,15,12,3,10,12,0,0] : List Nat).map (Fin.ofNat 16)
def v60 : List Move := ([11,2,14,15,1,11,15,12,3,10,12,1,8,1] : List Nat).map (Fin.ofNat 16)
def d60 : List Shift := ([0,1,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq60 : run (run (Fto.Orbit.frame 4) u60) ((d60).map move) =
    run (Fto.Orbit.frame 4) v60 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u60) ((d60).map move) j =
      run (Fto.Orbit.frame 4) v60 j := by decide +kernel
  exact h j
theorem clear60 : clears d60 := by unfold clears; decide +kernel
theorem covered60 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u60) (w.map move)) 23 :=
  aligned 4 4 u60 v60 d60 w (by decide) (by decide) eq60 clear60

def u61 : List Move := ([11,9,2,14,2,6,15,2,7,10,6,13,13] : List Nat).map (Fin.ofNat 16)
def v61 : List Move := ([11,9,2,14,2,6,15,2,7,10,6,2,13,10] : List Nat).map (Fin.ofNat 16)
def d61 : List Shift := ([7,2,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq61 : run (run (Fto.Orbit.frame 4) u61) ((d61).map move) =
    run (Fto.Orbit.frame 4) v61 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u61) ((d61).map move) j =
      run (Fto.Orbit.frame 4) v61 j := by decide +kernel
  exact h j
theorem clear61 : clears d61 := by unfold clears; decide +kernel
theorem covered61 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u61) (w.map move)) 23 :=
  aligned 4 4 u61 v61 d61 w (by decide) (by decide) eq61 clear61

def u62 : List Move := ([11,13,11,12,0,14,0,6,13,2,1,5,5] : List Nat).map (Fin.ofNat 16)
def v62 : List Move := ([11,13,11,12,0,14,0,6,13,2,1,0,13,0] : List Nat).map (Fin.ofNat 16)
def d62 : List Shift := ([3,0,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq62 : run (run (Fto.Orbit.frame 4) u62) ((d62).map move) =
    run (Fto.Orbit.frame 4) v62 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u62) ((d62).map move) j =
      run (Fto.Orbit.frame 4) v62 j := by decide +kernel
  exact h j
theorem clear62 : clears d62 := by unfold clears; decide +kernel
theorem covered62 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u62) (w.map move)) 23 :=
  aligned 4 4 u62 v62 d62 w (by decide) (by decide) eq62 clear62

def u63 : List Move := ([11,13,12,7,14,15,11,8,6,2,0,8,8] : List Nat).map (Fin.ofNat 16)
def v63 : List Move := ([11,13,12,7,14,15,11,8,6,2,0,5,0,5] : List Nat).map (Fin.ofNat 16)
def d63 : List Shift := ([4,3,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq63 : run (run (Fto.Orbit.frame 4) u63) ((d63).map move) =
    run (Fto.Orbit.frame 4) v63 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u63) ((d63).map move) j =
      run (Fto.Orbit.frame 4) v63 j := by decide +kernel
  exact h j
theorem clear63 : clears d63 := by unfold clears; decide +kernel
theorem covered63 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u63) (w.map move)) 23 :=
  aligned 4 4 u63 v63 d63 w (by decide) (by decide) eq63 clear63

def u64 : List Move := ([12,1,13,10,9,11,14,8,6,10,9,13,13] : List Nat).map (Fin.ofNat 16)
def v64 : List Move := ([12,1,13,10,9,11,14,8,6,10,9,0,13,8] : List Nat).map (Fin.ofNat 16)
def d64 : List Shift := ([7,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq64 : run (run (Fto.Orbit.frame 4) u64) ((d64).map move) =
    run (Fto.Orbit.frame 4) v64 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u64) ((d64).map move) j =
      run (Fto.Orbit.frame 4) v64 j := by decide +kernel
  exact h j
theorem clear64 : clears d64 := by unfold clears; decide +kernel
theorem covered64 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u64) (w.map move)) 23 :=
  aligned 4 4 u64 v64 d64 w (by decide) (by decide) eq64 clear64

def u65 : List Move := ([12,5,8,2,13,6,10,5,4,11,1,5,5] : List Nat).map (Fin.ofNat 16)
def v65 : List Move := ([12,5,8,2,13,6,10,5,4,11,1,8,13,8] : List Nat).map (Fin.ofNat 16)
def d65 : List Shift := ([3,4,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq65 : run (run (Fto.Orbit.frame 4) u65) ((d65).map move) =
    run (Fto.Orbit.frame 4) v65 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u65) ((d65).map move) j =
      run (Fto.Orbit.frame 4) v65 j := by decide +kernel
  exact h j
theorem clear65 : clears d65 := by unfold clears; decide +kernel
theorem covered65 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u65) (w.map move)) 23 :=
  aligned 4 4 u65 v65 d65 w (by decide) (by decide) eq65 clear65

def u66 : List Move := ([12,6,10,6,0,3,5,10,8,13,6,13,13] : List Nat).map (Fin.ofNat 16)
def v66 : List Move := ([12,6,10,6,0,3,5,10,8,13,6,10,5,10] : List Nat).map (Fin.ofNat 16)
def d66 : List Shift := ([7,6,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq66 : run (run (Fto.Orbit.frame 4) u66) ((d66).map move) =
    run (Fto.Orbit.frame 4) v66 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u66) ((d66).map move) j =
      run (Fto.Orbit.frame 4) v66 j := by decide +kernel
  exact h j
theorem clear66 : clears d66 := by unfold clears; decide +kernel
theorem covered66 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u66) (w.map move)) 23 :=
  aligned 4 4 u66 v66 d66 w (by decide) (by decide) eq66 clear66

def u67 : List Move := ([12,14,5,0,11,4,1,15,2,7,5,0,0] : List Nat).map (Fin.ofNat 16)
def v67 : List Move := ([12,14,5,0,11,4,1,15,2,7,5,1,0,9] : List Nat).map (Fin.ofNat 16)
def d67 : List Shift := ([0,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq67 : run (run (Fto.Orbit.frame 4) u67) ((d67).map move) =
    run (Fto.Orbit.frame 4) v67 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u67) ((d67).map move) j =
      run (Fto.Orbit.frame 4) v67 j := by decide +kernel
  exact h j
theorem clear67 : clears d67 := by unfold clears; decide +kernel
theorem covered67 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u67) (w.map move)) 23 :=
  aligned 4 4 u67 v67 d67 w (by decide) (by decide) eq67 clear67

def u68 : List Move := ([13,6,11,12,6,2,8,10,9,6,5,10,10] : List Nat).map (Fin.ofNat 16)
def v68 : List Move := ([13,6,11,12,6,2,8,10,9,6,5,0,10,8] : List Nat).map (Fin.ofNat 16)
def d68 : List Shift := ([6,0,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq68 : run (run (Fto.Orbit.frame 4) u68) ((d68).map move) =
    run (Fto.Orbit.frame 4) v68 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u68) ((d68).map move) j =
      run (Fto.Orbit.frame 4) v68 j := by decide +kernel
  exact h j
theorem clear68 : clears d68 := by unfold clears; decide +kernel
theorem covered68 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u68) (w.map move)) 23 :=
  aligned 4 4 u68 v68 d68 w (by decide) (by decide) eq68 clear68

def u69 : List Move := ([13,10,6,5,10,11,8,12,4,1,0,10,10] : List Nat).map (Fin.ofNat 16)
def v69 : List Move := ([13,10,6,5,10,11,8,12,4,1,0,1,2,1] : List Nat).map (Fin.ofNat 16)
def d69 : List Shift := ([6,1,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq69 : run (run (Fto.Orbit.frame 4) u69) ((d69).map move) =
    run (Fto.Orbit.frame 4) v69 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u69) ((d69).map move) j =
      run (Fto.Orbit.frame 4) v69 j := by decide +kernel
  exact h j
theorem clear69 : clears d69 := by unfold clears; decide +kernel
theorem covered69 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u69) (w.map move)) 23 :=
  aligned 4 4 u69 v69 d69 w (by decide) (by decide) eq69 clear69

def u70 : List Move := ([15,8,12,0,15,11,9,15,9,2,6,10,10] : List Nat).map (Fin.ofNat 16)
def v70 : List Move := ([15,8,12,0,15,11,9,15,9,2,6,8,2,8] : List Nat).map (Fin.ofNat 16)
def d70 : List Shift := ([6,4,2,4] : List Nat).map (Fin.ofNat 8)
theorem eq70 : run (run (Fto.Orbit.frame 4) u70) ((d70).map move) =
    run (Fto.Orbit.frame 4) v70 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u70) ((d70).map move) j =
      run (Fto.Orbit.frame 4) v70 j := by decide +kernel
  exact h j
theorem clear70 : clears d70 := by unfold clears; decide +kernel
theorem covered70 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u70) (w.map move)) 23 :=
  aligned 4 4 u70 v70 d70 w (by decide) (by decide) eq70 clear70

def u71 : List Move := ([15,14,13,10,5,11,6,7,2,1,7,10,10] : List Nat).map (Fin.ofNat 16)
def v71 : List Move := ([15,14,13,10,5,11,6,7,2,1,7,1,10,9] : List Nat).map (Fin.ofNat 16)
def d71 : List Shift := ([6,1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq71 : run (run (Fto.Orbit.frame 4) u71) ((d71).map move) =
    run (Fto.Orbit.frame 4) v71 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u71) ((d71).map move) j =
      run (Fto.Orbit.frame 4) v71 j := by decide +kernel
  exact h j
theorem clear71 : clears d71 := by unfold clears; decide +kernel
theorem covered71 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u71) (w.map move)) 23 :=
  aligned 4 4 u71 v71 d71 w (by decide) (by decide) eq71 clear71

def u72 : List Move := ([0,2,7,3,9,2,7,9,2,11,9,5,5] : List Nat).map (Fin.ofNat 16)
def v72 : List Move := ([0,2,7,3,9,2,7,9,2,11,9,8,5,0] : List Nat).map (Fin.ofNat 16)
def d72 : List Shift := ([3,4,3,0] : List Nat).map (Fin.ofNat 8)
theorem eq72 : run (run (Fto.Orbit.frame 5) u72) ((d72).map move) =
    run (Fto.Orbit.frame 5) v72 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u72) ((d72).map move) j =
      run (Fto.Orbit.frame 5) v72 j := by decide +kernel
  exact h j
theorem clear72 : clears d72 := by unfold clears; decide +kernel
theorem covered72 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u72) (w.map move)) 23 :=
  aligned 5 5 u72 v72 d72 w (by decide) (by decide) eq72 clear72

def u73 : List Move := ([0,2,13,7,5,9,12,11,4,2,7,5,5] : List Nat).map (Fin.ofNat 16)
def v73 : List Move := ([0,2,13,7,5,9,12,11,4,2,7,1,13,1] : List Nat).map (Fin.ofNat 16)
def d73 : List Shift := ([3,1,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq73 : run (run (Fto.Orbit.frame 5) u73) ((d73).map move) =
    run (Fto.Orbit.frame 5) v73 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u73) ((d73).map move) j =
      run (Fto.Orbit.frame 5) v73 j := by decide +kernel
  exact h j
theorem clear73 : clears d73 := by unfold clears; decide +kernel
theorem covered73 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u73) (w.map move)) 23 :=
  aligned 5 5 u73 v73 d73 w (by decide) (by decide) eq73 clear73

def u74 : List Move := ([0,12,5,6,12,11,13,6,5,0,14,2,2] : List Nat).map (Fin.ofNat 16)
def v74 : List Move := ([0,12,5,6,12,11,13,6,5,0,14,0,2,8] : List Nat).map (Fin.ofNat 16)
def d74 : List Shift := ([2,0,2,4] : List Nat).map (Fin.ofNat 8)
theorem eq74 : run (run (Fto.Orbit.frame 5) u74) ((d74).map move) =
    run (Fto.Orbit.frame 5) v74 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u74) ((d74).map move) j =
      run (Fto.Orbit.frame 5) v74 j := by decide +kernel
  exact h j
theorem clear74 : clears d74 := by unfold clears; decide +kernel
theorem covered74 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u74) (w.map move)) 23 :=
  aligned 5 5 u74 v74 d74 w (by decide) (by decide) eq74 clear74

def u75 : List Move := ([3,0,1,4,10,1,8,7,5,6,2,10,10] : List Nat).map (Fin.ofNat 16)
def v75 : List Move := ([3,0,1,4,10,1,8,7,5,6,2,5,2,13] : List Nat).map (Fin.ofNat 16)
def d75 : List Shift := ([6,3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq75 : run (run (Fto.Orbit.frame 5) u75) ((d75).map move) =
    run (Fto.Orbit.frame 5) v75 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u75) ((d75).map move) j =
      run (Fto.Orbit.frame 5) v75 j := by decide +kernel
  exact h j
theorem clear75 : clears d75 := by unfold clears; decide +kernel
theorem covered75 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u75) (w.map move)) 23 :=
  aligned 5 5 u75 v75 d75 w (by decide) (by decide) eq75 clear75

def u76 : List Move := ([4,10,9,14,4,11,1,12,8,14,11,13,13] : List Nat).map (Fin.ofNat 16)
def v76 : List Move := ([4,10,9,14,4,11,1,12,8,14,11,0,5,0] : List Nat).map (Fin.ofNat 16)
def d76 : List Shift := ([7,0,3,0] : List Nat).map (Fin.ofNat 8)
theorem eq76 : run (run (Fto.Orbit.frame 5) u76) ((d76).map move) =
    run (Fto.Orbit.frame 5) v76 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u76) ((d76).map move) j =
      run (Fto.Orbit.frame 5) v76 j := by decide +kernel
  exact h j
theorem clear76 : clears d76 := by unfold clears; decide +kernel
theorem covered76 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u76) (w.map move)) 23 :=
  aligned 5 5 u76 v76 d76 w (by decide) (by decide) eq76 clear76

def u77 : List Move := ([7,6,7,5,11,4,6,0,13,10,9,13,13] : List Nat).map (Fin.ofNat 16)
def v77 : List Move := ([7,6,7,5,11,4,6,0,13,10,9,10,5,10] : List Nat).map (Fin.ofNat 16)
def d77 : List Shift := ([7,6,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq77 : run (run (Fto.Orbit.frame 5) u77) ((d77).map move) =
    run (Fto.Orbit.frame 5) v77 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u77) ((d77).map move) j =
      run (Fto.Orbit.frame 5) v77 j := by decide +kernel
  exact h j
theorem clear77 : clears d77 := by unfold clears; decide +kernel
theorem covered77 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u77) (w.map move)) 23 :=
  aligned 5 5 u77 v77 d77 w (by decide) (by decide) eq77 clear77

def u78 : List Move := ([8,14,0,11,2,5,0,12,10,11,4,1,1] : List Nat).map (Fin.ofNat 16)
def v78 : List Move := ([8,14,0,11,2,5,0,12,10,11,4,10,9,2] : List Nat).map (Fin.ofNat 16)
def d78 : List Shift := ([1,6,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq78 : run (run (Fto.Orbit.frame 5) u78) ((d78).map move) =
    run (Fto.Orbit.frame 5) v78 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u78) ((d78).map move) j =
      run (Fto.Orbit.frame 5) v78 j := by decide +kernel
  exact h j
theorem clear78 : clears d78 := by unfold clears; decide +kernel
theorem covered78 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u78) (w.map move)) 23 :=
  aligned 5 5 u78 v78 d78 w (by decide) (by decide) eq78 clear78

def u79 : List Move := ([0,12,8,9,6,15,14,4,3,14,8,9,9] : List Nat).map (Fin.ofNat 16)
def v79 : List Move := ([0,12,8,9,6,15,14,4,3,14,8,10,9,2] : List Nat).map (Fin.ofNat 16)
def d79 : List Shift := ([5,6,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq79 : run (run (Fto.Orbit.frame 6) u79) ((d79).map move) =
    run (Fto.Orbit.frame 6) v79 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u79) ((d79).map move) j =
      run (Fto.Orbit.frame 6) v79 j := by decide +kernel
  exact h j
theorem clear79 : clears d79 := by unfold clears; decide +kernel
theorem covered79 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u79) (w.map move)) 23 :=
  aligned 6 6 u79 v79 d79 w (by decide) (by decide) eq79 clear79

def u80 : List Move := ([3,7,1,3,5,7,2,12,0,12,8,13,13] : List Nat).map (Fin.ofNat 16)
def v80 : List Move := ([3,7,1,3,5,7,2,12,0,12,8,9,13,1] : List Nat).map (Fin.ofNat 16)
def d80 : List Shift := ([7,5,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq80 : run (run (Fto.Orbit.frame 6) u80) ((d80).map move) =
    run (Fto.Orbit.frame 6) v80 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u80) ((d80).map move) j =
      run (Fto.Orbit.frame 6) v80 j := by decide +kernel
  exact h j
theorem clear80 : clears d80 := by unfold clears; decide +kernel
theorem covered80 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u80) (w.map move)) 23 :=
  aligned 6 6 u80 v80 d80 w (by decide) (by decide) eq80 clear80

def u81 : List Move := ([6,1,4,9,8,11,0,14,14,15,5,13,13] : List Nat).map (Fin.ofNat 16)
def v81 : List Move := ([6,1,4,9,8,11,0,14,14,15,5,10,5,10] : List Nat).map (Fin.ofNat 16)
def d81 : List Shift := ([7,6,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq81 : run (run (Fto.Orbit.frame 6) u81) ((d81).map move) =
    run (Fto.Orbit.frame 6) v81 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u81) ((d81).map move) j =
      run (Fto.Orbit.frame 6) v81 j := by decide +kernel
  exact h j
theorem clear81 : clears d81 := by unfold clears; decide +kernel
theorem covered81 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u81) (w.map move)) 23 :=
  aligned 6 6 u81 v81 d81 w (by decide) (by decide) eq81 clear81

def u82 : List Move := ([7,5,2,4,15,11,9,10,12,2,14,9,9] : List Nat).map (Fin.ofNat 16)
def v82 : List Move := ([7,5,2,4,15,11,9,10,12,2,14,10,1,10] : List Nat).map (Fin.ofNat 16)
def d82 : List Shift := ([5,6,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq82 : run (run (Fto.Orbit.frame 6) u82) ((d82).map move) =
    run (Fto.Orbit.frame 6) v82 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u82) ((d82).map move) j =
      run (Fto.Orbit.frame 6) v82 j := by decide +kernel
  exact h j
theorem clear82 : clears d82 := by unfold clears; decide +kernel
theorem covered82 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u82) (w.map move)) 23 :=
  aligned 6 6 u82 v82 d82 w (by decide) (by decide) eq82 clear82

def u83 : List Move := ([8,11,15,12,14,8,5,14,7,4,14,2,2] : List Nat).map (Fin.ofNat 16)
def v83 : List Move := ([8,11,15,12,14,8,5,14,7,4,14,8,2,0] : List Nat).map (Fin.ofNat 16)
def d83 : List Shift := ([2,4,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq83 : run (run (Fto.Orbit.frame 6) u83) ((d83).map move) =
    run (Fto.Orbit.frame 6) v83 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u83) ((d83).map move) j =
      run (Fto.Orbit.frame 6) v83 j := by decide +kernel
  exact h j
theorem clear83 : clears d83 := by unfold clears; decide +kernel
theorem covered83 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u83) (w.map move)) 23 :=
  aligned 6 6 u83 v83 d83 w (by decide) (by decide) eq83 clear83

def u84 : List Move := ([13,7,2,14,4,10,1,11,13,0,13,5,5] : List Nat).map (Fin.ofNat 16)
def v84 : List Move := ([13,7,2,14,4,10,1,11,13,0,13,1,13,1] : List Nat).map (Fin.ofNat 16)
def d84 : List Shift := ([3,1,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq84 : run (run (Fto.Orbit.frame 6) u84) ((d84).map move) =
    run (Fto.Orbit.frame 6) v84 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u84) ((d84).map move) j =
      run (Fto.Orbit.frame 6) v84 j := by decide +kernel
  exact h j
theorem clear84 : clears d84 := by unfold clears; decide +kernel
theorem covered84 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u84) (w.map move)) 23 :=
  aligned 6 6 u84 v84 d84 w (by decide) (by decide) eq84 clear84

def u85 : List Move := ([1,7,1,15,6,12,1,5,0,14,8,2,2] : List Nat).map (Fin.ofNat 16)
def v85 : List Move := ([1,7,1,15,6,12,1,5,0,14,8,5,2,13] : List Nat).map (Fin.ofNat 16)
def d85 : List Shift := ([2,3,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq85 : run (run (Fto.Orbit.frame 7) u85) ((d85).map move) =
    run (Fto.Orbit.frame 7) v85 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u85) ((d85).map move) j =
      run (Fto.Orbit.frame 7) v85 j := by decide +kernel
  exact h j
theorem clear85 : clears d85 := by unfold clears; decide +kernel
theorem covered85 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u85) (w.map move)) 23 :=
  aligned 7 7 u85 v85 d85 w (by decide) (by decide) eq85 clear85

def u86 : List Move := ([2,5,6,3,7,3,4,9,14,8,12,0,0] : List Nat).map (Fin.ofNat 16)
def v86 : List Move := ([2,5,6,3,7,3,4,9,14,8,12,9,0,1] : List Nat).map (Fin.ofNat 16)
def d86 : List Shift := ([0,5,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq86 : run (run (Fto.Orbit.frame 7) u86) ((d86).map move) =
    run (Fto.Orbit.frame 7) v86 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u86) ((d86).map move) j =
      run (Fto.Orbit.frame 7) v86 j := by decide +kernel
  exact h j
theorem clear86 : clears d86 := by unfold clears; decide +kernel
theorem covered86 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u86) (w.map move)) 23 :=
  aligned 7 7 u86 v86 d86 w (by decide) (by decide) eq86 clear86

def u87 : List Move := ([3,1,4,11,0,7,2,7,1,3,0,10,10] : List Nat).map (Fin.ofNat 16)
def v87 : List Move := ([3,1,4,11,0,7,2,7,1,3,0,13,10,5] : List Nat).map (Fin.ofNat 16)
def d87 : List Shift := ([6,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq87 : run (run (Fto.Orbit.frame 7) u87) ((d87).map move) =
    run (Fto.Orbit.frame 7) v87 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u87) ((d87).map move) j =
      run (Fto.Orbit.frame 7) v87 j := by decide +kernel
  exact h j
theorem clear87 : clears d87 := by unfold clears; decide +kernel
theorem covered87 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u87) (w.map move)) 23 :=
  aligned 7 7 u87 v87 d87 w (by decide) (by decide) eq87 clear87

def u88 : List Move := ([2,12,10,6,10,5,3,9,1,2,1,9,9] : List Nat).map (Fin.ofNat 16)
def v88 : List Move := ([2,12,10,6,10,5,3,9,1,2,1,2,1,2] : List Nat).map (Fin.ofNat 16)
def d88 : List Shift := ([5,2,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq88 : run (run (Fto.Orbit.frame 8) u88) ((d88).map move) =
    run (Fto.Orbit.frame 8) v88 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u88) ((d88).map move) j =
      run (Fto.Orbit.frame 8) v88 j := by decide +kernel
  exact h j
theorem clear88 : clears d88 := by unfold clears; decide +kernel
theorem covered88 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u88) (w.map move)) 23 :=
  aligned 8 8 u88 v88 d88 w (by decide) (by decide) eq88 clear88

def u89 : List Move := ([7,14,15,12,13,3,10,5,15,0,3,2,2] : List Nat).map (Fin.ofNat 16)
def v89 : List Move := ([7,14,15,12,13,3,10,5,15,0,3,13,2,5] : List Nat).map (Fin.ofNat 16)
def d89 : List Shift := ([2,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq89 : run (run (Fto.Orbit.frame 8) u89) ((d89).map move) =
    run (Fto.Orbit.frame 8) v89 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u89) ((d89).map move) j =
      run (Fto.Orbit.frame 8) v89 j := by decide +kernel
  exact h j
theorem clear89 : clears d89 := by unfold clears; decide +kernel
theorem covered89 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u89) (w.map move)) 23 :=
  aligned 8 8 u89 v89 d89 w (by decide) (by decide) eq89 clear89

def u90 : List Move := ([11,14,0,4,7,4,10,15,0,3,9,9,9] : List Nat).map (Fin.ofNat 16)
def v90 : List Move := ([11,14,0,4,7,4,10,15,0,3,9,2,1,2] : List Nat).map (Fin.ofNat 16)
def d90 : List Shift := ([5,2,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq90 : run (run (Fto.Orbit.frame 8) u90) ((d90).map move) =
    run (Fto.Orbit.frame 8) v90 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u90) ((d90).map move) j =
      run (Fto.Orbit.frame 8) v90 j := by decide +kernel
  exact h j
theorem clear90 : clears d90 := by unfold clears; decide +kernel
theorem covered90 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u90) (w.map move)) 23 :=
  aligned 8 8 u90 v90 d90 w (by decide) (by decide) eq90 clear90

def u91 : List Move := ([12,10,7,13,0,11,14,7,9,8,6,10,10] : List Nat).map (Fin.ofNat 16)
def v91 : List Move := ([12,10,7,13,0,11,14,7,9,8,6,8,2,8] : List Nat).map (Fin.ofNat 16)
def d91 : List Shift := ([6,4,2,4] : List Nat).map (Fin.ofNat 8)
theorem eq91 : run (run (Fto.Orbit.frame 8) u91) ((d91).map move) =
    run (Fto.Orbit.frame 8) v91 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u91) ((d91).map move) j =
      run (Fto.Orbit.frame 8) v91 j := by decide +kernel
  exact h j
theorem clear91 : clears d91 := by unfold clears; decide +kernel
theorem covered91 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u91) (w.map move)) 23 :=
  aligned 8 8 u91 v91 d91 w (by decide) (by decide) eq91 clear91

def u92 : List Move := ([0,11,15,3,8,13,7,0,14,2,4,10,10] : List Nat).map (Fin.ofNat 16)
def v92 : List Move := ([0,11,15,3,8,13,7,0,14,2,4,5,10,13] : List Nat).map (Fin.ofNat 16)
def d92 : List Shift := ([6,3,6,7] : List Nat).map (Fin.ofNat 8)
theorem eq92 : run (run (Fto.Orbit.frame 9) u92) ((d92).map move) =
    run (Fto.Orbit.frame 9) v92 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u92) ((d92).map move) j =
      run (Fto.Orbit.frame 9) v92 j := by decide +kernel
  exact h j
theorem clear92 : clears d92 := by unfold clears; decide +kernel
theorem covered92 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u92) (w.map move)) 23 :=
  aligned 9 9 u92 v92 d92 w (by decide) (by decide) eq92 clear92

def u93 : List Move := ([3,13,14,13,7,6,2,12,9,13,6,9,9] : List Nat).map (Fin.ofNat 16)
def v93 : List Move := ([3,13,14,13,7,6,2,12,9,13,6,13,1,5] : List Nat).map (Fin.ofNat 16)
def d93 : List Shift := ([5,7,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq93 : run (run (Fto.Orbit.frame 9) u93) ((d93).map move) =
    run (Fto.Orbit.frame 9) v93 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u93) ((d93).map move) j =
      run (Fto.Orbit.frame 9) v93 j := by decide +kernel
  exact h j
theorem clear93 : clears d93 := by unfold clears; decide +kernel
theorem covered93 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u93) (w.map move)) 23 :=
  aligned 9 9 u93 v93 d93 w (by decide) (by decide) eq93 clear93

def u94 : List Move := ([8,10,1,3,1,2,14,11,0,2,11,13,13] : List Nat).map (Fin.ofNat 16)
def v94 : List Move := ([8,10,1,3,1,2,14,11,0,2,11,8,5,8] : List Nat).map (Fin.ofNat 16)
def d94 : List Shift := ([7,4,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq94 : run (run (Fto.Orbit.frame 9) u94) ((d94).map move) =
    run (Fto.Orbit.frame 9) v94 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u94) ((d94).map move) j =
      run (Fto.Orbit.frame 9) v94 j := by decide +kernel
  exact h j
theorem clear94 : clears d94 := by unfold clears; decide +kernel
theorem covered94 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u94) (w.map move)) 23 :=
  aligned 9 9 u94 v94 d94 w (by decide) (by decide) eq94 clear94

def u95 : List Move := ([9,7,9,2,15,4,9,0,3,13,15,10,10] : List Nat).map (Fin.ofNat 16)
def v95 : List Move := ([9,7,9,2,15,4,9,0,3,13,15,13,2,5] : List Nat).map (Fin.ofNat 16)
def d95 : List Shift := ([6,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq95 : run (run (Fto.Orbit.frame 9) u95) ((d95).map move) =
    run (Fto.Orbit.frame 9) v95 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u95) ((d95).map move) j =
      run (Fto.Orbit.frame 9) v95 j := by decide +kernel
  exact h j
theorem clear95 : clears d95 := by unfold clears; decide +kernel
theorem covered95 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u95) (w.map move)) 23 :=
  aligned 9 9 u95 v95 d95 w (by decide) (by decide) eq95 clear95

def u96 : List Move := ([9,11,8,2,14,12,1,0,4,6,11,5,5] : List Nat).map (Fin.ofNat 16)
def v96 : List Move := ([9,11,8,2,14,12,1,0,4,6,11,8,13,8] : List Nat).map (Fin.ofNat 16)
def d96 : List Shift := ([3,4,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq96 : run (run (Fto.Orbit.frame 9) u96) ((d96).map move) =
    run (Fto.Orbit.frame 9) v96 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u96) ((d96).map move) j =
      run (Fto.Orbit.frame 9) v96 j := by decide +kernel
  exact h j
theorem clear96 : clears d96 := by unfold clears; decide +kernel
theorem covered96 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u96) (w.map move)) 23 :=
  aligned 9 9 u96 v96 d96 w (by decide) (by decide) eq96 clear96

def u97 : List Move := ([14,2,12,9,11,8,10,8,1,11,0,10,10] : List Nat).map (Fin.ofNat 16)
def v97 : List Move := ([14,2,12,9,11,8,10,8,1,11,0,13,2,13] : List Nat).map (Fin.ofNat 16)
def d97 : List Shift := ([6,7,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq97 : run (run (Fto.Orbit.frame 9) u97) ((d97).map move) =
    run (Fto.Orbit.frame 9) v97 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u97) ((d97).map move) j =
      run (Fto.Orbit.frame 9) v97 j := by decide +kernel
  exact h j
theorem clear97 : clears d97 := by unfold clears; decide +kernel
theorem covered97 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u97) (w.map move)) 23 :=
  aligned 9 9 u97 v97 d97 w (by decide) (by decide) eq97 clear97

def u98 : List Move := ([15,13,7,0,12,14,4,2,15,4,7,13,13] : List Nat).map (Fin.ofNat 16)
def v98 : List Move := ([15,13,7,0,12,14,4,2,15,4,7,2,5,2] : List Nat).map (Fin.ofNat 16)
def d98 : List Shift := ([7,2,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq98 : run (run (Fto.Orbit.frame 9) u98) ((d98).map move) =
    run (Fto.Orbit.frame 9) v98 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u98) ((d98).map move) j =
      run (Fto.Orbit.frame 9) v98 j := by decide +kernel
  exact h j
theorem clear98 : clears d98 := by unfold clears; decide +kernel
theorem covered98 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u98) (w.map move)) 23 :=
  aligned 9 9 u98 v98 d98 w (by decide) (by decide) eq98 clear98

def u99 : List Move := ([3,0,15,9,2,12,8,6,15,3,7,0,0] : List Nat).map (Fin.ofNat 16)
def v99 : List Move := ([3,0,15,9,2,12,8,6,15,3,7,13,8,5] : List Nat).map (Fin.ofNat 16)
def d99 : List Shift := ([0,7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq99 : run (run (Fto.Orbit.frame 10) u99) ((d99).map move) =
    run (Fto.Orbit.frame 10) v99 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u99) ((d99).map move) j =
      run (Fto.Orbit.frame 10) v99 j := by decide +kernel
  exact h j
theorem clear99 : clears d99 := by unfold clears; decide +kernel
theorem covered99 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u99) (w.map move)) 23 :=
  aligned 10 10 u99 v99 d99 w (by decide) (by decide) eq99 clear99

def u100 : List Move := ([3,15,2,4,9,3,12,1,1,14,10,1,1] : List Nat).map (Fin.ofNat 16)
def v100 : List Move := ([3,15,2,4,9,3,12,1,1,14,10,5,9,5] : List Nat).map (Fin.ofNat 16)
def d100 : List Shift := ([1,3,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq100 : run (run (Fto.Orbit.frame 10) u100) ((d100).map move) =
    run (Fto.Orbit.frame 10) v100 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u100) ((d100).map move) j =
      run (Fto.Orbit.frame 10) v100 j := by decide +kernel
  exact h j
theorem clear100 : clears d100 := by unfold clears; decide +kernel
theorem covered100 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u100) (w.map move)) 23 :=
  aligned 10 10 u100 v100 d100 w (by decide) (by decide) eq100 clear100

def u101 : List Move := ([4,10,3,1,2,6,1,0,12,3,6,9,9] : List Nat).map (Fin.ofNat 16)
def v101 : List Move := ([4,10,3,1,2,6,1,0,12,3,6,0,9,8] : List Nat).map (Fin.ofNat 16)
def d101 : List Shift := ([5,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq101 : run (run (Fto.Orbit.frame 10) u101) ((d101).map move) =
    run (Fto.Orbit.frame 10) v101 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u101) ((d101).map move) j =
      run (Fto.Orbit.frame 10) v101 j := by decide +kernel
  exact h j
theorem clear101 : clears d101 := by unfold clears; decide +kernel
theorem covered101 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u101) (w.map move)) 23 :=
  aligned 10 10 u101 v101 d101 w (by decide) (by decide) eq101 clear101

def u102 : List Move := ([4,11,7,14,11,9,3,5,7,12,1,8,8] : List Nat).map (Fin.ofNat 16)
def v102 : List Move := ([4,11,7,14,11,9,3,5,7,12,1,2,8,10] : List Nat).map (Fin.ofNat 16)
def d102 : List Shift := ([4,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq102 : run (run (Fto.Orbit.frame 10) u102) ((d102).map move) =
    run (Fto.Orbit.frame 10) v102 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u102) ((d102).map move) j =
      run (Fto.Orbit.frame 10) v102 j := by decide +kernel
  exact h j
theorem clear102 : clears d102 := by unfold clears; decide +kernel
theorem covered102 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u102) (w.map move)) 23 :=
  aligned 10 10 u102 v102 d102 w (by decide) (by decide) eq102 clear102

def u103 : List Move := ([5,9,13,2,12,0,12,0,3,0,14,0,0] : List Nat).map (Fin.ofNat 16)
def v103 : List Move := ([5,9,13,2,12,0,12,0,3,0,14,2,0,10] : List Nat).map (Fin.ofNat 16)
def d103 : List Shift := ([0,2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq103 : run (run (Fto.Orbit.frame 10) u103) ((d103).map move) =
    run (Fto.Orbit.frame 10) v103 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u103) ((d103).map move) j =
      run (Fto.Orbit.frame 10) v103 j := by decide +kernel
  exact h j
theorem clear103 : clears d103 := by unfold clears; decide +kernel
theorem covered103 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u103) (w.map move)) 23 :=
  aligned 10 10 u103 v103 d103 w (by decide) (by decide) eq103 clear103

def u104 : List Move := ([6,11,5,6,12,7,5,7,5,4,2,8,8] : List Nat).map (Fin.ofNat 16)
def v104 : List Move := ([6,11,5,6,12,7,5,7,5,4,2,1,0,1] : List Nat).map (Fin.ofNat 16)
def d104 : List Shift := ([4,1,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq104 : run (run (Fto.Orbit.frame 10) u104) ((d104).map move) =
    run (Fto.Orbit.frame 10) v104 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u104) ((d104).map move) j =
      run (Fto.Orbit.frame 10) v104 j := by decide +kernel
  exact h j
theorem clear104 : clears d104 := by unfold clears; decide +kernel
theorem covered104 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u104) (w.map move)) 23 :=
  aligned 10 10 u104 v104 d104 w (by decide) (by decide) eq104 clear104

def u105 : List Move := ([7,2,3,12,6,12,9,15,3,12,6,1,1] : List Nat).map (Fin.ofNat 16)
def v105 : List Move := ([7,2,3,12,6,12,9,15,3,12,6,10,1,2] : List Nat).map (Fin.ofNat 16)
def d105 : List Shift := ([1,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq105 : run (run (Fto.Orbit.frame 10) u105) ((d105).map move) =
    run (Fto.Orbit.frame 10) v105 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u105) ((d105).map move) j =
      run (Fto.Orbit.frame 10) v105 j := by decide +kernel
  exact h j
theorem clear105 : clears d105 := by unfold clears; decide +kernel
theorem covered105 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u105) (w.map move)) 23 :=
  aligned 10 10 u105 v105 d105 w (by decide) (by decide) eq105 clear105

def u106 : List Move := ([11,8,14,7,14,9,0,2,14,12,3,2,2] : List Nat).map (Fin.ofNat 16)
def v106 : List Move := ([11,8,14,7,14,9,0,2,14,12,3,9,2,1] : List Nat).map (Fin.ofNat 16)
def d106 : List Shift := ([2,5,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq106 : run (run (Fto.Orbit.frame 10) u106) ((d106).map move) =
    run (Fto.Orbit.frame 10) v106 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u106) ((d106).map move) j =
      run (Fto.Orbit.frame 10) v106 j := by decide +kernel
  exact h j
theorem clear106 : clears d106 := by unfold clears; decide +kernel
theorem covered106 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u106) (w.map move)) 23 :=
  aligned 10 10 u106 v106 d106 w (by decide) (by decide) eq106 clear106

def u107 : List Move := ([12,8,4,2,4,14,11,12,2,13,15,1,1] : List Nat).map (Fin.ofNat 16)
def v107 : List Move := ([12,8,4,2,4,14,11,12,2,13,15,2,1,10] : List Nat).map (Fin.ofNat 16)
def d107 : List Shift := ([1,2,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq107 : run (run (Fto.Orbit.frame 10) u107) ((d107).map move) =
    run (Fto.Orbit.frame 10) v107 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u107) ((d107).map move) j =
      run (Fto.Orbit.frame 10) v107 j := by decide +kernel
  exact h j
theorem clear107 : clears d107 := by unfold clears; decide +kernel
theorem covered107 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u107) (w.map move)) 23 :=
  aligned 10 10 u107 v107 d107 w (by decide) (by decide) eq107 clear107

def u108 : List Move := ([13,14,8,13,14,15,2,0,6,3,9,13,13] : List Nat).map (Fin.ofNat 16)
def v108 : List Move := ([13,14,8,13,14,15,2,0,6,3,9,0,13,8] : List Nat).map (Fin.ofNat 16)
def d108 : List Shift := ([7,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq108 : run (run (Fto.Orbit.frame 10) u108) ((d108).map move) =
    run (Fto.Orbit.frame 10) v108 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u108) ((d108).map move) j =
      run (Fto.Orbit.frame 10) v108 j := by decide +kernel
  exact h j
theorem clear108 : clears d108 := by unfold clears; decide +kernel
theorem covered108 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u108) (w.map move)) 23 :=
  aligned 10 10 u108 v108 d108 w (by decide) (by decide) eq108 clear108

def u109 : List Move := ([14,4,14,3,0,6,9,15,3,7,5,9,9] : List Nat).map (Fin.ofNat 16)
def v109 : List Move := ([14,4,14,3,0,6,9,15,3,7,5,2,1,2] : List Nat).map (Fin.ofNat 16)
def d109 : List Shift := ([5,2,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq109 : run (run (Fto.Orbit.frame 10) u109) ((d109).map move) =
    run (Fto.Orbit.frame 10) v109 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u109) ((d109).map move) j =
      run (Fto.Orbit.frame 10) v109 j := by decide +kernel
  exact h j
theorem clear109 : clears d109 := by unfold clears; decide +kernel
theorem covered109 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u109) (w.map move)) 23 :=
  aligned 10 10 u109 v109 d109 w (by decide) (by decide) eq109 clear109

def u110 : List Move := ([14,4,14,12,11,6,5,14,7,14,2,9,9] : List Nat).map (Fin.ofNat 16)
def v110 : List Move := ([14,4,14,12,11,6,5,14,7,14,2,0,9,8] : List Nat).map (Fin.ofNat 16)
def d110 : List Shift := ([5,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq110 : run (run (Fto.Orbit.frame 10) u110) ((d110).map move) =
    run (Fto.Orbit.frame 10) v110 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u110) ((d110).map move) j =
      run (Fto.Orbit.frame 10) v110 j := by decide +kernel
  exact h j
theorem clear110 : clears d110 := by unfold clears; decide +kernel
theorem covered110 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u110) (w.map move)) 23 :=
  aligned 10 10 u110 v110 d110 w (by decide) (by decide) eq110 clear110

def u111 : List Move := ([14,11,13,7,6,7,10,14,5,7,5,2,2] : List Nat).map (Fin.ofNat 16)
def v111 : List Move := ([14,11,13,7,6,7,10,14,5,7,5,9,10,9] : List Nat).map (Fin.ofNat 16)
def d111 : List Shift := ([2,5,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq111 : run (run (Fto.Orbit.frame 10) u111) ((d111).map move) =
    run (Fto.Orbit.frame 10) v111 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u111) ((d111).map move) j =
      run (Fto.Orbit.frame 10) v111 j := by decide +kernel
  exact h j
theorem clear111 : clears d111 := by unfold clears; decide +kernel
theorem covered111 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u111) (w.map move)) 23 :=
  aligned 10 10 u111 v111 d111 w (by decide) (by decide) eq111 clear111

def u112 : List Move := ([14,11,15,5,7,6,2,14,8,1,0,0,0] : List Nat).map (Fin.ofNat 16)
def v112 : List Move := ([14,11,15,5,7,6,2,14,8,1,0,1,0,9] : List Nat).map (Fin.ofNat 16)
def d112 : List Shift := ([0,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq112 : run (run (Fto.Orbit.frame 10) u112) ((d112).map move) =
    run (Fto.Orbit.frame 10) v112 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u112) ((d112).map move) j =
      run (Fto.Orbit.frame 10) v112 j := by decide +kernel
  exact h j
theorem clear112 : clears d112 := by unfold clears; decide +kernel
theorem covered112 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u112) (w.map move)) 23 :=
  aligned 10 10 u112 v112 d112 w (by decide) (by decide) eq112 clear112

def u113 : List Move := ([14,15,3,7,4,9,12,1,9,3,5,1,1] : List Nat).map (Fin.ofNat 16)
def v113 : List Move := ([14,15,3,7,4,9,12,1,9,3,5,10,1,2] : List Nat).map (Fin.ofNat 16)
def d113 : List Shift := ([1,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq113 : run (run (Fto.Orbit.frame 10) u113) ((d113).map move) =
    run (Fto.Orbit.frame 10) v113 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u113) ((d113).map move) j =
      run (Fto.Orbit.frame 10) v113 j := by decide +kernel
  exact h j
theorem clear113 : clears d113 := by unfold clears; decide +kernel
theorem covered113 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u113) (w.map move)) 23 :=
  aligned 10 10 u113 v113 d113 w (by decide) (by decide) eq113 clear113

def u114 : List Move := ([3,4,14,2,8,1,7,13,11,9,2,0,0] : List Nat).map (Fin.ofNat 16)
def v114 : List Move := ([3,4,14,2,8,1,7,13,11,9,2,1,0,9] : List Nat).map (Fin.ofNat 16)
def d114 : List Shift := ([0,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq114 : run (run (Fto.Orbit.frame 11) u114) ((d114).map move) =
    run (Fto.Orbit.frame 11) v114 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u114) ((d114).map move) j =
      run (Fto.Orbit.frame 11) v114 j := by decide +kernel
  exact h j
theorem clear114 : clears d114 := by unfold clears; decide +kernel
theorem covered114 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u114) (w.map move)) 23 :=
  aligned 11 11 u114 v114 d114 w (by decide) (by decide) eq114 clear114

def u115 : List Move := ([4,8,15,5,1,4,3,10,3,15,12,10,10] : List Nat).map (Fin.ofNat 16)
def v115 : List Move := ([4,8,15,5,1,4,3,10,3,15,12,1,10,9] : List Nat).map (Fin.ofNat 16)
def d115 : List Shift := ([6,1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq115 : run (run (Fto.Orbit.frame 11) u115) ((d115).map move) =
    run (Fto.Orbit.frame 11) v115 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u115) ((d115).map move) j =
      run (Fto.Orbit.frame 11) v115 j := by decide +kernel
  exact h j
theorem clear115 : clears d115 := by unfold clears; decide +kernel
theorem covered115 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u115) (w.map move)) 23 :=
  aligned 11 11 u115 v115 d115 w (by decide) (by decide) eq115 clear115

def u116 : List Move := ([6,0,6,1,2,15,3,10,1,4,10,10,10] : List Nat).map (Fin.ofNat 16)
def v116 : List Move := ([6,0,6,1,2,15,3,10,1,4,10,9,10,1] : List Nat).map (Fin.ofNat 16)
def d116 : List Shift := ([6,5,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq116 : run (run (Fto.Orbit.frame 11) u116) ((d116).map move) =
    run (Fto.Orbit.frame 11) v116 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u116) ((d116).map move) j =
      run (Fto.Orbit.frame 11) v116 j := by decide +kernel
  exact h j
theorem clear116 : clears d116 := by unfold clears; decide +kernel
theorem covered116 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u116) (w.map move)) 23 :=
  aligned 11 11 u116 v116 d116 w (by decide) (by decide) eq116 clear116

def u117 : List Move := ([10,14,5,15,14,0,6,7,4,8,4,5,5] : List Nat).map (Fin.ofNat 16)
def v117 : List Move := ([10,14,5,15,14,0,6,7,4,8,4,9,13,9] : List Nat).map (Fin.ofNat 16)
def d117 : List Shift := ([3,5,7,5] : List Nat).map (Fin.ofNat 8)
theorem eq117 : run (run (Fto.Orbit.frame 11) u117) ((d117).map move) =
    run (Fto.Orbit.frame 11) v117 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u117) ((d117).map move) j =
      run (Fto.Orbit.frame 11) v117 j := by decide +kernel
  exact h j
theorem clear117 : clears d117 := by unfold clears; decide +kernel
theorem covered117 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u117) (w.map move)) 23 :=
  aligned 11 11 u117 v117 d117 w (by decide) (by decide) eq117 clear117

end Fto.Lower.WeightedConcrete
