import Fto.Lower.GlobalCheckerWeighted
namespace Fto.Lower.WeightedExtendedConcrete
open Fto Fto.Algebra Fto.Lower.GlobalCheckerWeighted
set_option maxHeartbeats 2000000000

def u0 : List Move := ([0,4,5,11,14,11,2,0,7,14,10,3,10] : List Nat).map (Fin.ofNat 16)
def v0 : List Move := ([0,4,5,11,14,11,2,0,7,14,3,1,2,1] : List Nat).map (Fin.ofNat 16)
def d0 : List Shift := ([6,1,2,1] : List Nat).map (Fin.ofNat 8)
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

def u1 : List Move := ([0,5,14,3,0,12,2,1,14,15,10,10,10] : List Nat).map (Fin.ofNat 16)
def v1 : List Move := ([0,5,14,3,0,12,2,1,14,15,1,2,1,10] : List Nat).map (Fin.ofNat 16)
def d1 : List Shift := ([1,2,1,6] : List Nat).map (Fin.ofNat 8)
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

def u2 : List Move := ([1,10,12,2,15,11,14,4,6,3,13,3,2] : List Nat).map (Fin.ofNat 16)
def v2 : List Move := ([1,10,12,2,15,11,14,4,6,3,5,10,5,3] : List Nat).map (Fin.ofNat 16)
def d2 : List Shift := ([4,6,0,6] : List Nat).map (Fin.ofNat 8)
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

def u3 : List Move := ([1,15,12,13,9,11,1,11,4,8,3,11,10] : List Nat).map (Fin.ofNat 16)
def v3 : List Move := ([1,15,12,13,9,11,1,11,4,8,8,10,0,2] : List Nat).map (Fin.ofNat 16)
def d3 : List Shift := ([2,4,6,0,2] : List Nat).map (Fin.ofNat 8)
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

def u4 : List Move := ([3,1,7,11,5,7,8,4,12,3,0,5,5] : List Nat).map (Fin.ofNat 16)
def v4 : List Move := ([3,1,7,11,5,7,8,4,12,3,2,13,9,8] : List Nat).map (Fin.ofNat 16)
def d4 : List Shift := ([3,4,2,7,5,4] : List Nat).map (Fin.ofNat 8)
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

def u5 : List Move := ([10,1,4,15,13,7,4,3,0,2,15,7,8] : List Nat).map (Fin.ofNat 16)
def v5 : List Move := ([10,1,4,15,13,7,4,3,0,2,0,5,8,13] : List Nat).map (Fin.ofNat 16)
def d5 : List Shift := ([4,3,4,7] : List Nat).map (Fin.ofNat 8)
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

def u6 : List Move := ([10,1,15,13,15,4,15,11,3,4,11,11,10] : List Nat).map (Fin.ofNat 16)
def v6 : List Move := ([10,1,15,13,15,4,15,11,3,4,3,1,2,9] : List Nat).map (Fin.ofNat 16)
def d6 : List Shift := ([2,1,2,5] : List Nat).map (Fin.ofNat 8)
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

def u7 : List Move := ([11,0,5,9,11,5,11,14,12,2,13,13,13] : List Nat).map (Fin.ofNat 16)
def v7 : List Move := ([11,0,5,9,11,5,11,14,12,2,0,10,0,2] : List Nat).map (Fin.ofNat 16)
def d7 : List Shift := ([0,6,0,2] : List Nat).map (Fin.ofNat 8)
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

def u8 : List Move := ([11,6,0,4,8,2,1,2,15,9,6,14,9] : List Nat).map (Fin.ofNat 16)
def v8 : List Move := ([11,6,0,4,8,2,1,2,15,9,0,1,8,1] : List Nat).map (Fin.ofNat 16)
def d8 : List Shift := ([1,0,1,4,1] : List Nat).map (Fin.ofNat 8)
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

def u9 : List Move := ([13,10,12,15,4,3,12,7,2,7,5,9,9] : List Nat).map (Fin.ofNat 16)
def v9 : List Move := ([13,10,12,15,4,3,12,7,2,7,1,5,1,5] : List Nat).map (Fin.ofNat 16)
def d9 : List Shift := ([5,7,1,3,1,3] : List Nat).map (Fin.ofNat 8)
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

def u10 : List Move := ([13,10,14,4,11,8,4,6,5,0,13,0,0] : List Nat).map (Fin.ofNat 16)
def v10 : List Move := ([13,10,14,4,11,8,4,6,5,0,8,1,2,1] : List Nat).map (Fin.ofNat 16)
def d10 : List Shift := ([0,3,4,1,2,1] : List Nat).map (Fin.ofNat 8)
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

def u11 : List Move := ([13,10,15,1,7,12,6,2,14,11,0,10,10] : List Nat).map (Fin.ofNat 16)
def v11 : List Move := ([13,10,15,1,7,12,6,2,14,11,13,8,9,5] : List Nat).map (Fin.ofNat 16)
def d11 : List Shift := ([6,4,7,4,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq11 : run (run (Fto.Orbit.frame 0) u11) ((d11).map move) =
    run (Fto.Orbit.frame 0) v11 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 0) u11) ((d11).map move) j =
      run (Fto.Orbit.frame 0) v11 j := by decide +kernel
  exact h j
theorem clear11 : clears d11 := by unfold clears; decide +kernel
theorem covered11 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 0) u11) (w.map move)) 23 :=
  aligned 0 0 u11 v11 d11 w (by decide) (by decide) eq11 clear11

def u12 : List Move := ([3,8,15,4,9,10,3,15,11,4,9,9,9] : List Nat).map (Fin.ofNat 16)
def v12 : List Move := ([3,8,15,4,9,10,3,15,11,4,8,10,0,2] : List Nat).map (Fin.ofNat 16)
def d12 : List Shift := ([4,6,0,2] : List Nat).map (Fin.ofNat 8)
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

def u13 : List Move := ([7,10,0,3,0,2,7,6,5,3,0,3,2] : List Nat).map (Fin.ofNat 16)
def v13 : List Move := ([7,10,0,3,0,2,7,6,5,3,2,0,10,3] : List Nat).map (Fin.ofNat 16)
def d13 : List Shift := ([5,2,1,2] : List Nat).map (Fin.ofNat 8)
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

def u14 : List Move := ([13,1,5,6,4,15,11,9,4,0,13,4,13] : List Nat).map (Fin.ofNat 16)
def v14 : List Move := ([13,1,5,6,4,15,11,9,4,0,4,9,13,1] : List Nat).map (Fin.ofNat 16)
def d14 : List Shift := ([7,5,7,1] : List Nat).map (Fin.ofNat 8)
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

def u15 : List Move := ([13,1,5,6,4,15,11,9,4,0,13,0,0] : List Nat).map (Fin.ofNat 16)
def v15 : List Move := ([13,1,5,6,4,15,11,9,4,0,8,2,1,10] : List Nat).map (Fin.ofNat 16)
def d15 : List Shift := ([0,3,4,2,1,6] : List Nat).map (Fin.ofNat 8)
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

def u16 : List Move := ([14,3,14,15,2,8,10,11,11,13,14,14,1] : List Nat).map (Fin.ofNat 16)
def v16 : List Move := ([14,3,14,15,2,8,10,11,11,13,6,8,1,0] : List Nat).map (Fin.ofNat 16)
def d16 : List Shift := ([5,4,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq16 : run (run (Fto.Orbit.frame 1) u16) ((d16).map move) =
    run (Fto.Orbit.frame 1) v16 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 1) u16) ((d16).map move) j =
      run (Fto.Orbit.frame 1) v16 j := by decide +kernel
  exact h j
theorem clear16 : clears d16 := by unfold clears; decide +kernel
theorem covered16 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 1) u16) (w.map move)) 23 :=
  aligned 1 1 u16 v16 d16 w (by decide) (by decide) eq16 clear16

def u17 : List Move := ([0,2,5,0,13,12,7,5,5,4,14,14,9] : List Nat).map (Fin.ofNat 16)
def v17 : List Move := ([0,2,5,0,13,12,7,5,5,4,6,0,9,0] : List Nat).map (Fin.ofNat 16)
def d17 : List Shift := ([1,0,5,0] : List Nat).map (Fin.ofNat 8)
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

def u18 : List Move := ([0,4,2,12,0,7,10,13,11,14,2,5,5] : List Nat).map (Fin.ofNat 16)
def v18 : List Move := ([0,4,2,12,0,7,10,13,11,14,13,2,13,2] : List Nat).map (Fin.ofNat 16)
def d18 : List Shift := ([3,6,7,2,7,2] : List Nat).map (Fin.ofNat 8)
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

def u19 : List Move := ([1,0,2,9,7,0,13,7,6,15,4,12,13] : List Nat).map (Fin.ofNat 16)
def v19 : List Move := ([1,0,2,9,7,0,13,7,6,15,2,13,10,5] : List Nat).map (Fin.ofNat 16)
def d19 : List Shift := ([3,2,7,6,3] : List Nat).map (Fin.ofNat 8)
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

def u20 : List Move := ([1,8,4,2,0,4,1,14,13,0,9,8,8] : List Nat).map (Fin.ofNat 16)
def v20 : List Move := ([1,8,4,2,0,4,1,14,13,0,13,0,2,1] : List Nat).map (Fin.ofNat 16)
def d20 : List Shift := ([4,1,7,0,2,1] : List Nat).map (Fin.ofNat 8)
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

def u21 : List Move := ([2,1,12,14,10,12,2,13,2,7,13,1,1] : List Nat).map (Fin.ofNat 16)
def v21 : List Move := ([2,1,12,14,10,12,2,13,2,7,1,13,9,5] : List Nat).map (Fin.ofNat 16)
def d21 : List Shift := ([1,3,1,7,5,3] : List Nat).map (Fin.ofNat 8)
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

def u22 : List Move := ([2,4,6,12,14,7,8,9,1,13,14,6,9] : List Nat).map (Fin.ofNat 16)
def v22 : List Move := ([2,4,6,12,14,7,8,9,1,13,1,5,9,13] : List Nat).map (Fin.ofNat 16)
def d22 : List Shift := ([5,3,5,7] : List Nat).map (Fin.ofNat 8)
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

def u23 : List Move := ([2,7,13,8,13,8,5,14,6,0,14,6,1] : List Nat).map (Fin.ofNat 16)
def v23 : List Move := ([2,7,2,1,2,13,0,2,0,9,9,0,13,8] : List Nat).map (Fin.ofNat 16)
def d23 : List Shift := ([4,2,4,5,2,5,2,4,7] : List Nat).map (Fin.ofNat 8)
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

def u24 : List Move := ([2,7,5,0,5,0,6,12,6,12,7,15,8] : List Nat).map (Fin.ofNat 16)
def v24 : List Move := ([2,7,5,0,5,0,6,12,6,12,10,0,10,0] : List Nat).map (Fin.ofNat 16)
def d24 : List Shift := ([0,6,0,6,0] : List Nat).map (Fin.ofNat 8)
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

def u25 : List Move := ([2,7,8,13,7,11,12,6,4,6,12,12,5] : List Nat).map (Fin.ofNat 16)
def v25 : List Move := ([2,7,8,13,7,11,12,6,4,6,4,9,13,1] : List Nat).map (Fin.ofNat 16)
def d25 : List Shift := ([7,5,7,1] : List Nat).map (Fin.ofNat 8)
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

def u26 : List Move := ([2,7,8,13,9,15,14,2,10,7,1,14,1] : List Nat).map (Fin.ofNat 16)
def v26 : List Move := ([2,7,8,13,9,15,14,2,10,7,14,5,1,13] : List Nat).map (Fin.ofNat 16)
def d26 : List Shift := ([1,3,1,7] : List Nat).map (Fin.ofNat 8)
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

def u27 : List Move := ([2,7,9,2,15,1,13,2,14,8,2,11,2] : List Nat).map (Fin.ofNat 16)
def v27 : List Move := ([2,7,9,2,15,1,13,2,14,8,11,8,10,0] : List Nat).map (Fin.ofNat 16)
def d27 : List Shift := ([2,4,6,0] : List Nat).map (Fin.ofNat 8)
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

def u28 : List Move := ([2,14,13,1,12,6,10,12,2,14,0,2,2] : List Nat).map (Fin.ofNat 16)
def v28 : List Move := ([2,14,13,1,12,6,10,12,2,14,2,9,0,5] : List Nat).map (Fin.ofNat 16)
def d28 : List Shift := ([2,4,2,5,0,3] : List Nat).map (Fin.ofNat 8)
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

def u29 : List Move := ([2,15,12,15,4,5,0,5,0,3,4,12,5] : List Nat).map (Fin.ofNat 16)
def v29 : List Move := ([2,15,12,15,4,5,0,5,0,3,2,13,2,13] : List Nat).map (Fin.ofNat 16)
def d29 : List Shift := ([7,2,7,2,7] : List Nat).map (Fin.ofNat 8)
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

def u30 : List Move := ([3,0,4,3,9,12,13,3,9,3,13,8,8] : List Nat).map (Fin.ofNat 16)
def v30 : List Move := ([3,0,4,3,9,12,13,3,9,3,9,13,9,0] : List Nat).map (Fin.ofNat 16)
def d30 : List Shift := ([4,3,5,7,5,0] : List Nat).map (Fin.ofNat 8)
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

def u31 : List Move := ([4,2,8,1,12,2,13,15,12,11,8,10,10] : List Nat).map (Fin.ofNat 16)
def v31 : List Move := ([4,2,8,1,12,2,13,15,12,11,13,8,13,2] : List Nat).map (Fin.ofNat 16)
def d31 : List Shift := ([2,7,5,7,1,6] : List Nat).map (Fin.ofNat 8)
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

def u32 : List Move := ([5,8,6,2,5,14,13,2,6,5,4,12,13] : List Nat).map (Fin.ofNat 16)
def v32 : List Move := ([5,8,6,2,5,14,13,2,6,5,5,9,13,1] : List Nat).map (Fin.ofNat 16)
def d32 : List Shift := ([7,5,7,1] : List Nat).map (Fin.ofNat 8)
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

def u33 : List Move := ([5,10,13,10,8,4,7,5,0,5,8,9,9] : List Nat).map (Fin.ofNat 16)
def v33 : List Move := ([5,10,13,10,8,4,7,5,0,5,10,0,5,2] : List Nat).map (Fin.ofNat 16)
def d33 : List Shift := ([5,0,6,0,3,2] : List Nat).map (Fin.ofNat 8)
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

def u34 : List Move := ([5,11,7,6,0,6,15,8,2,14,15,15,8] : List Nat).map (Fin.ofNat 16)
def v34 : List Move := ([5,11,7,6,0,6,15,8,2,14,7,13,0,5] : List Nat).map (Fin.ofNat 16)
def d34 : List Shift := ([0,7,0,3] : List Nat).map (Fin.ofNat 8)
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

def u35 : List Move := ([5,14,5,1,10,4,8,10,9,13,14,14,1] : List Nat).map (Fin.ofNat 16)
def v35 : List Move := ([5,14,5,1,10,4,8,10,9,13,6,13,9,5] : List Nat).map (Fin.ofNat 16)
def d35 : List Shift := ([5,7,5,3] : List Nat).map (Fin.ofNat 8)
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

def u36 : List Move := ([7,5,10,6,15,2,1,15,6,2,0,1,1] : List Nat).map (Fin.ofNat 16)
def v36 : List Move := ([7,5,10,6,15,2,1,15,6,2,1,5,0,10] : List Nat).map (Fin.ofNat 16)
def d36 : List Shift := ([1,4,1,3,0,6] : List Nat).map (Fin.ofNat 8)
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

def u37 : List Move := ([8,2,4,7,13,11,5,12,13,3,4,12,13] : List Nat).map (Fin.ofNat 16)
def v37 : List Move := ([8,2,4,7,13,11,5,12,13,3,5,0,13,8] : List Nat).map (Fin.ofNat 16)
def d37 : List Shift := ([7,0,7,4] : List Nat).map (Fin.ofNat 8)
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

def u38 : List Move := ([8,2,7,4,0,2,9,8,1,10,13,6,1] : List Nat).map (Fin.ofNat 16)
def v38 : List Move := ([8,2,7,4,0,2,9,8,1,10,5,9,5,6] : List Nat).map (Fin.ofNat 16)
def d38 : List Shift := ([6,5,2,5] : List Nat).map (Fin.ofNat 8)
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

def u39 : List Move := ([8,2,7,13,12,14,15,6,11,6,7,13,13] : List Nat).map (Fin.ofNat 16)
def v39 : List Move := ([8,2,7,13,12,14,15,6,11,6,8,7,13,0] : List Nat).map (Fin.ofNat 16)
def d39 : List Shift := ([7,4,7,0] : List Nat).map (Fin.ofNat 8)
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

def u40 : List Move := ([8,2,12,15,4,15,5,15,4,7,5,12,5] : List Nat).map (Fin.ofNat 16)
def v40 : List Move := ([8,2,12,15,4,15,5,15,4,7,12,0,5,8] : List Nat).map (Fin.ofNat 16)
def d40 : List Shift := ([3,0,3,4] : List Nat).map (Fin.ofNat 8)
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

def u41 : List Move := ([8,2,15,14,15,3,6,3,3,13,4,12,13] : List Nat).map (Fin.ofNat 16)
def v41 : List Move := ([8,2,15,14,15,3,6,3,3,13,5,0,13,8] : List Nat).map (Fin.ofNat 16)
def d41 : List Shift := ([7,0,7,4] : List Nat).map (Fin.ofNat 8)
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

def u42 : List Move := ([8,10,4,11,12,10,12,7,12,3,13,12,13] : List Nat).map (Fin.ofNat 16)
def v42 : List Move := ([8,10,4,11,12,10,12,7,12,3,12,0,13,8] : List Nat).map (Fin.ofNat 16)
def d42 : List Shift := ([7,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq42 : run (run (Fto.Orbit.frame 2) u42) ((d42).map move) =
    run (Fto.Orbit.frame 2) v42 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u42) ((d42).map move) j =
      run (Fto.Orbit.frame 2) v42 j := by decide +kernel
  exact h j
theorem clear42 : clears d42 := by unfold clears; decide +kernel
theorem covered42 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u42) (w.map move)) 23 :=
  aligned 2 2 u42 v42 d42 w (by decide) (by decide) eq42 clear42

def u43 : List Move := ([8,12,14,11,0,15,14,3,8,15,6,14,9] : List Nat).map (Fin.ofNat 16)
def v43 : List Move := ([8,12,14,11,0,15,14,3,8,15,5,8,10,8] : List Nat).map (Fin.ofNat 16)
def d43 : List Shift := ([1,3,4,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq43 : run (run (Fto.Orbit.frame 2) u43) ((d43).map move) =
    run (Fto.Orbit.frame 2) v43 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u43) ((d43).map move) j =
      run (Fto.Orbit.frame 2) v43 j := by decide +kernel
  exact h j
theorem clear43 : clears d43 := by unfold clears; decide +kernel
theorem covered43 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u43) (w.map move)) 23 :=
  aligned 2 2 u43 v43 d43 w (by decide) (by decide) eq43 clear43

def u44 : List Move := ([8,13,8,3,1,3,7,10,5,9,5,5,5] : List Nat).map (Fin.ofNat 16)
def v44 : List Move := ([8,13,8,3,1,3,7,10,5,9,8,5,0,5] : List Nat).map (Fin.ofNat 16)
def d44 : List Shift := ([4,3,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq44 : run (run (Fto.Orbit.frame 2) u44) ((d44).map move) =
    run (Fto.Orbit.frame 2) v44 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u44) ((d44).map move) j =
      run (Fto.Orbit.frame 2) v44 j := by decide +kernel
  exact h j
theorem clear44 : clears d44 := by unfold clears; decide +kernel
theorem covered44 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u44) (w.map move)) 23 :=
  aligned 2 2 u44 v44 d44 w (by decide) (by decide) eq44 clear44

def u45 : List Move := ([10,14,2,9,0,14,5,1,7,13,1,13,13] : List Nat).map (Fin.ofNat 16)
def v45 : List Move := ([10,14,2,9,0,14,5,1,7,13,5,9,5,1] : List Nat).map (Fin.ofNat 16)
def d45 : List Shift := ([1,3,5,3,5,7] : List Nat).map (Fin.ofNat 8)
theorem eq45 : run (run (Fto.Orbit.frame 2) u45) ((d45).map move) =
    run (Fto.Orbit.frame 2) v45 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u45) ((d45).map move) j =
      run (Fto.Orbit.frame 2) v45 j := by decide +kernel
  exact h j
theorem clear45 : clears d45 := by unfold clears; decide +kernel
theorem covered45 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u45) (w.map move)) 23 :=
  aligned 2 2 u45 v45 d45 w (by decide) (by decide) eq45 clear45

def u46 : List Move := ([10,14,2,9,0,14,5,1,7,13,1,14,1] : List Nat).map (Fin.ofNat 16)
def v46 : List Move := ([10,14,2,9,0,14,5,1,7,13,14,10,9,2] : List Nat).map (Fin.ofNat 16)
def d46 : List Shift := ([1,6,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq46 : run (run (Fto.Orbit.frame 2) u46) ((d46).map move) =
    run (Fto.Orbit.frame 2) v46 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u46) ((d46).map move) j =
      run (Fto.Orbit.frame 2) v46 j := by decide +kernel
  exact h j
theorem clear46 : clears d46 := by unfold clears; decide +kernel
theorem covered46 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u46) (w.map move)) 23 :=
  aligned 2 2 u46 v46 d46 w (by decide) (by decide) eq46 clear46

def u47 : List Move := ([11,13,9,0,4,11,5,1,5,4,7,15,8] : List Nat).map (Fin.ofNat 16)
def v47 : List Move := ([11,13,9,0,4,11,5,1,5,4,0,2,8,10] : List Nat).map (Fin.ofNat 16)
def d47 : List Shift := ([4,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq47 : run (run (Fto.Orbit.frame 2) u47) ((d47).map move) =
    run (Fto.Orbit.frame 2) v47 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u47) ((d47).map move) j =
      run (Fto.Orbit.frame 2) v47 j := by decide +kernel
  exact h j
theorem clear47 : clears d47 := by unfold clears; decide +kernel
theorem covered47 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u47) (w.map move)) 23 :=
  aligned 2 2 u47 v47 d47 w (by decide) (by decide) eq47 clear47

def u48 : List Move := ([13,1,7,10,13,9,13,14,15,1,2,3,2] : List Nat).map (Fin.ofNat 16)
def v48 : List Move := ([13,1,7,10,13,9,13,14,15,1,13,2,5,3] : List Nat).map (Fin.ofNat 16)
def d48 : List Shift := ([6,4,2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq48 : run (run (Fto.Orbit.frame 2) u48) ((d48).map move) =
    run (Fto.Orbit.frame 2) v48 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u48) ((d48).map move) j =
      run (Fto.Orbit.frame 2) v48 j := by decide +kernel
  exact h j
theorem clear48 : clears d48 := by unfold clears; decide +kernel
theorem covered48 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u48) (w.map move)) 23 :=
  aligned 2 2 u48 v48 d48 w (by decide) (by decide) eq48 clear48

def u49 : List Move := ([14,2,15,5,15,3,13,11,0,15,14,14,9] : List Nat).map (Fin.ofNat 16)
def v49 : List Move := ([14,2,15,5,15,3,13,11,0,15,6,13,1,5] : List Nat).map (Fin.ofNat 16)
def d49 : List Shift := ([1,7,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq49 : run (run (Fto.Orbit.frame 2) u49) ((d49).map move) =
    run (Fto.Orbit.frame 2) v49 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u49) ((d49).map move) j =
      run (Fto.Orbit.frame 2) v49 j := by decide +kernel
  exact h j
theorem clear49 : clears d49 := by unfold clears; decide +kernel
theorem covered49 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u49) (w.map move)) 23 :=
  aligned 2 2 u49 v49 d49 w (by decide) (by decide) eq49 clear49

def u50 : List Move := ([14,15,3,0,5,4,3,7,5,7,9,14,9] : List Nat).map (Fin.ofNat 16)
def v50 : List Move := ([14,15,3,0,5,4,3,7,5,7,14,0,1,0] : List Nat).map (Fin.ofNat 16)
def d50 : List Shift := ([5,0,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq50 : run (run (Fto.Orbit.frame 2) u50) ((d50).map move) =
    run (Fto.Orbit.frame 2) v50 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 2) u50) ((d50).map move) j =
      run (Fto.Orbit.frame 2) v50 j := by decide +kernel
  exact h j
theorem clear50 : clears d50 := by unfold clears; decide +kernel
theorem covered50 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 2) u50) (w.map move)) 23 :=
  aligned 2 2 u50 v50 d50 w (by decide) (by decide) eq50 clear50

def u51 : List Move := ([8,6,4,9,8,4,11,15,9,6,2,3,2] : List Nat).map (Fin.ofNat 16)
def v51 : List Move := ([8,6,4,9,8,4,11,15,9,6,3,0,10,0] : List Nat).map (Fin.ofNat 16)
def d51 : List Shift := ([2,0,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq51 : run (run (Fto.Orbit.frame 3) u51) ((d51).map move) =
    run (Fto.Orbit.frame 3) v51 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 3) u51) ((d51).map move) j =
      run (Fto.Orbit.frame 3) v51 j := by decide +kernel
  exact h j
theorem clear51 : clears d51 := by unfold clears; decide +kernel
theorem covered51 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 3) u51) (w.map move)) 23 :=
  aligned 3 3 u51 v51 d51 w (by decide) (by decide) eq51 clear51

def u52 : List Move := ([0,1,0,1,10,12,10,6,8,9,7,5,5] : List Nat).map (Fin.ofNat 16)
def v52 : List Move := ([0,1,0,1,10,12,10,6,8,9,8,7,5,0] : List Nat).map (Fin.ofNat 16)
def d52 : List Shift := ([3,4,3,0] : List Nat).map (Fin.ofNat 8)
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

def u53 : List Move := ([0,3,15,1,10,8,6,8,2,4,0,0,0] : List Nat).map (Fin.ofNat 16)
def v53 : List Move := ([0,3,15,1,10,8,6,8,2,4,8,2,0,2] : List Nat).map (Fin.ofNat 16)
def d53 : List Shift := ([4,2,0,2] : List Nat).map (Fin.ofNat 8)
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

def u54 : List Move := ([0,11,15,11,1,14,8,12,6,8,12,12,5] : List Nat).map (Fin.ofNat 16)
def v54 : List Move := ([0,11,15,11,1,14,8,12,6,8,4,8,13,0] : List Nat).map (Fin.ofNat 16)
def d54 : List Shift := ([7,4,7,0] : List Nat).map (Fin.ofNat 8)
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

def u55 : List Move := ([0,14,0,1,4,0,2,15,14,4,14,14,9] : List Nat).map (Fin.ofNat 16)
def v55 : List Move := ([0,14,0,1,4,0,2,15,14,4,6,13,1,5] : List Nat).map (Fin.ofNat 16)
def d55 : List Shift := ([1,7,1,3] : List Nat).map (Fin.ofNat 8)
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

def u56 : List Move := ([1,2,6,7,2,8,6,10,0,9,5,5,5] : List Nat).map (Fin.ofNat 16)
def v56 : List Move := ([1,2,6,7,2,8,6,10,0,9,2,13,2,5] : List Nat).map (Fin.ofNat 16)
def d56 : List Shift := ([2,7,2,3] : List Nat).map (Fin.ofNat 8)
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

def u57 : List Move := ([1,5,14,12,2,12,6,4,13,15,2,3,2] : List Nat).map (Fin.ofNat 16)
def v57 : List Move := ([1,5,14,12,2,12,6,4,13,15,3,13,2,5] : List Nat).map (Fin.ofNat 16)
def d57 : List Shift := ([2,7,2,3] : List Nat).map (Fin.ofNat 8)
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

def u58 : List Move := ([1,6,10,8,12,15,13,2,0,13,15,9,9] : List Nat).map (Fin.ofNat 16)
def v58 : List Move := ([1,6,10,8,12,15,13,2,0,13,0,15,9,8] : List Nat).map (Fin.ofNat 16)
def d58 : List Shift := ([5,0,5,4] : List Nat).map (Fin.ofNat 8)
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

def u59 : List Move := ([1,12,14,2,7,4,14,7,12,14,5,12,5] : List Nat).map (Fin.ofNat 16)
def v59 : List Move := ([1,12,14,2,7,4,14,7,12,14,12,10,13,10] : List Nat).map (Fin.ofNat 16)
def d59 : List Shift := ([3,6,7,6] : List Nat).map (Fin.ofNat 8)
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

def u60 : List Move := ([1,15,12,8,13,1,4,13,1,2,1,6,1] : List Nat).map (Fin.ofNat 16)
def v60 : List Move := ([1,15,12,8,13,1,4,13,1,2,6,2,9,2] : List Nat).map (Fin.ofNat 16)
def d60 : List Shift := ([1,2,5,2] : List Nat).map (Fin.ofNat 8)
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

def u61 : List Move := ([2,6,0,1,7,2,0,9,6,0,1,6,1] : List Nat).map (Fin.ofNat 16)
def v61 : List Move := ([2,6,0,1,7,2,0,9,6,0,0,1,8,6] : List Nat).map (Fin.ofNat 16)
def d61 : List Shift := ([5,3,1,7,5] : List Nat).map (Fin.ofNat 8)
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

def u62 : List Move := ([2,6,1,10,4,11,4,11,15,11,5,12,5] : List Nat).map (Fin.ofNat 16)
def v62 : List Move := ([2,6,1,10,4,11,4,11,15,11,12,1,13,1] : List Nat).map (Fin.ofNat 16)
def d62 : List Shift := ([3,1,7,1] : List Nat).map (Fin.ofNat 8)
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

def u63 : List Move := ([2,6,1,10,12,15,13,8,0,10,13,5,5] : List Nat).map (Fin.ofNat 16)
def v63 : List Move := ([2,6,1,10,12,15,2,5,13,2,0,13,10,8] : List Nat).map (Fin.ofNat 16)
def d63 : List Shift := ([0,7,2,4,6,5,6,1] : List Nat).map (Fin.ofNat 8)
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

def u64 : List Move := ([2,6,4,7,13,12,11,7,7,1,3,3,10] : List Nat).map (Fin.ofNat 16)
def v64 : List Move := ([2,6,4,7,13,12,11,7,7,1,11,0,2,8] : List Nat).map (Fin.ofNat 16)
def d64 : List Shift := ([2,0,2,4] : List Nat).map (Fin.ofNat 8)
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

def u65 : List Move := ([2,6,7,13,11,7,11,7,10,3,1,5,5] : List Nat).map (Fin.ofNat 16)
def v65 : List Move := ([2,6,7,13,11,7,11,7,10,3,0,9,10,8] : List Nat).map (Fin.ofNat 16)
def d65 : List Shift := ([3,5,0,5,6,4] : List Nat).map (Fin.ofNat 8)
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

def u66 : List Move := ([2,6,8,2,8,2,1,8,15,5,12,4,5] : List Nat).map (Fin.ofNat 16)
def v66 : List Move := ([2,6,8,2,8,2,1,8,15,5,0,5,8,13] : List Nat).map (Fin.ofNat 16)
def d66 : List Shift := ([7,0,3,4,7] : List Nat).map (Fin.ofNat 8)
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

def u67 : List Move := ([2,7,4,6,13,7,3,15,3,15,12,12,5] : List Nat).map (Fin.ofNat 16)
def v67 : List Move := ([2,7,4,6,13,7,3,15,3,15,4,1,5,1] : List Nat).map (Fin.ofNat 16)
def d67 : List Shift := ([7,1,3,1] : List Nat).map (Fin.ofNat 8)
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

def u68 : List Move := ([2,8,4,2,13,6,5,0,12,0,5,9,9] : List Nat).map (Fin.ofNat 16)
def v68 : List Move := ([2,8,4,2,13,6,5,0,12,0,0,5,8,1] : List Nat).map (Fin.ofNat 16)
def d68 : List Shift := ([7,0,3,4] : List Nat).map (Fin.ofNat 8)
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

def u69 : List Move := ([2,11,6,8,1,12,15,5,4,15,5,4,5] : List Nat).map (Fin.ofNat 16)
def v69 : List Move := ([2,11,6,8,1,12,15,5,4,15,4,2,5,10] : List Nat).map (Fin.ofNat 16)
def d69 : List Shift := ([3,2,3,6] : List Nat).map (Fin.ofNat 8)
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

def u70 : List Move := ([2,13,11,1,10,6,10,6,5,15,10,1,1] : List Nat).map (Fin.ofNat 16)
def v70 : List Move := ([2,13,11,1,10,6,10,6,5,15,0,13,10,13] : List Nat).map (Fin.ofNat 16)
def d70 : List Shift := ([3,6,0,1,2] : List Nat).map (Fin.ofNat 8)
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

def u71 : List Move := ([2,14,11,14,8,5,1,10,2,7,13,2,2] : List Nat).map (Fin.ofNat 16)
def v71 : List Move := ([2,14,11,14,8,5,1,10,2,7,8,1,2,0] : List Nat).map (Fin.ofNat 16)
def d71 : List Shift := ([2,3,4,1,2,0] : List Nat).map (Fin.ofNat 8)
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

def u72 : List Move := ([2,14,15,14,7,1,10,4,4,15,5,12,5] : List Nat).map (Fin.ofNat 16)
def v72 : List Move := ([2,14,15,14,7,1,10,4,4,15,12,1,13,1] : List Nat).map (Fin.ofNat 16)
def d72 : List Shift := ([3,1,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq72 : run (run (Fto.Orbit.frame 4) u72) ((d72).map move) =
    run (Fto.Orbit.frame 4) v72 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u72) ((d72).map move) j =
      run (Fto.Orbit.frame 4) v72 j := by decide +kernel
  exact h j
theorem clear72 : clears d72 := by unfold clears; decide +kernel
theorem covered72 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u72) (w.map move)) 23 :=
  aligned 4 4 u72 v72 d72 w (by decide) (by decide) eq72 clear72

def u73 : List Move := ([3,2,15,6,7,3,13,1,7,5,15,10,10] : List Nat).map (Fin.ofNat 16)
def v73 : List Move := ([3,2,15,6,7,3,13,1,7,5,8,15,10,0] : List Nat).map (Fin.ofNat 16)
def d73 : List Shift := ([6,4,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq73 : run (run (Fto.Orbit.frame 4) u73) ((d73).map move) =
    run (Fto.Orbit.frame 4) v73 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u73) ((d73).map move) j =
      run (Fto.Orbit.frame 4) v73 j := by decide +kernel
  exact h j
theorem clear73 : clears d73 := by unfold clears; decide +kernel
theorem covered73 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u73) (w.map move)) 23 :=
  aligned 4 4 u73 v73 d73 w (by decide) (by decide) eq73 clear73

def u74 : List Move := ([4,8,4,13,2,6,13,8,0,6,3,11,10] : List Nat).map (Fin.ofNat 16)
def v74 : List Move := ([4,8,4,13,2,6,13,8,0,6,13,2,5,2] : List Nat).map (Fin.ofNat 16)
def d74 : List Shift := ([2,7,2,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq74 : run (run (Fto.Orbit.frame 4) u74) ((d74).map move) =
    run (Fto.Orbit.frame 4) v74 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u74) ((d74).map move) j =
      run (Fto.Orbit.frame 4) v74 j := by decide +kernel
  exact h j
theorem clear74 : clears d74 := by unfold clears; decide +kernel
theorem covered74 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u74) (w.map move)) 23 :=
  aligned 4 4 u74 v74 d74 w (by decide) (by decide) eq74 clear74

def u75 : List Move := ([4,9,15,9,5,11,0,9,0,4,2,2,2] : List Nat).map (Fin.ofNat 16)
def v75 : List Move := ([4,9,15,9,5,11,0,9,0,4,8,13,8,5] : List Nat).map (Fin.ofNat 16)
def d75 : List Shift := ([4,7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq75 : run (run (Fto.Orbit.frame 4) u75) ((d75).map move) =
    run (Fto.Orbit.frame 4) v75 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u75) ((d75).map move) j =
      run (Fto.Orbit.frame 4) v75 j := by decide +kernel
  exact h j
theorem clear75 : clears d75 := by unfold clears; decide +kernel
theorem covered75 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u75) (w.map move)) 23 :=
  aligned 4 4 u75 v75 d75 w (by decide) (by decide) eq75 clear75

def u76 : List Move := ([4,11,1,13,11,4,2,1,1,8,13,13,13] : List Nat).map (Fin.ofNat 16)
def v76 : List Move := ([4,11,1,13,11,4,2,1,1,8,5,1,13,1] : List Nat).map (Fin.ofNat 16)
def d76 : List Shift := ([3,1,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq76 : run (run (Fto.Orbit.frame 4) u76) ((d76).map move) =
    run (Fto.Orbit.frame 4) v76 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u76) ((d76).map move) j =
      run (Fto.Orbit.frame 4) v76 j := by decide +kernel
  exact h j
theorem clear76 : clears d76 := by unfold clears; decide +kernel
theorem covered76 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u76) (w.map move)) 23 :=
  aligned 4 4 u76 v76 d76 w (by decide) (by decide) eq76 clear76

def u77 : List Move := ([5,4,8,5,2,6,13,15,3,1,12,4,5] : List Nat).map (Fin.ofNat 16)
def v77 : List Move := ([5,4,8,5,2,6,13,15,3,1,1,13,1,13] : List Nat).map (Fin.ofNat 16)
def d77 : List Shift := ([7,1,7,1,7] : List Nat).map (Fin.ofNat 8)
theorem eq77 : run (run (Fto.Orbit.frame 4) u77) ((d77).map move) =
    run (Fto.Orbit.frame 4) v77 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u77) ((d77).map move) j =
      run (Fto.Orbit.frame 4) v77 j := by decide +kernel
  exact h j
theorem clear77 : clears d77 := by unfold clears; decide +kernel
theorem covered77 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u77) (w.map move)) 23 :=
  aligned 4 4 u77 v77 d77 w (by decide) (by decide) eq77 clear77

def u78 : List Move := ([5,14,12,9,2,13,9,15,5,6,9,9,9] : List Nat).map (Fin.ofNat 16)
def v78 : List Move := ([5,14,12,9,2,13,9,15,5,6,2,5,10,5] : List Nat).map (Fin.ofNat 16)
def d78 : List Shift := ([2,3,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq78 : run (run (Fto.Orbit.frame 4) u78) ((d78).map move) =
    run (Fto.Orbit.frame 4) v78 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u78) ((d78).map move) j =
      run (Fto.Orbit.frame 4) v78 j := by decide +kernel
  exact h j
theorem clear78 : clears d78 := by unfold clears; decide +kernel
theorem covered78 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u78) (w.map move)) 23 :=
  aligned 4 4 u78 v78 d78 w (by decide) (by decide) eq78 clear78

def u79 : List Move := ([6,2,13,6,13,1,4,5,6,11,2,5,5] : List Nat).map (Fin.ofNat 16)
def v79 : List Move := ([6,2,13,6,13,1,4,5,6,11,8,1,2,1] : List Nat).map (Fin.ofNat 16)
def d79 : List Shift := ([3,6,4,1,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq79 : run (run (Fto.Orbit.frame 4) u79) ((d79).map move) =
    run (Fto.Orbit.frame 4) v79 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u79) ((d79).map move) j =
      run (Fto.Orbit.frame 4) v79 j := by decide +kernel
  exact h j
theorem clear79 : clears d79 := by unfold clears; decide +kernel
theorem covered79 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u79) (w.map move)) 23 :=
  aligned 4 4 u79 v79 d79 w (by decide) (by decide) eq79 clear79

def u80 : List Move := ([6,7,12,8,12,0,6,4,10,13,14,6,1] : List Nat).map (Fin.ofNat 16)
def v80 : List Move := ([6,7,12,8,12,0,6,4,10,13,8,1,0,9] : List Nat).map (Fin.ofNat 16)
def d80 : List Shift := ([5,4,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq80 : run (run (Fto.Orbit.frame 4) u80) ((d80).map move) =
    run (Fto.Orbit.frame 4) v80 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u80) ((d80).map move) j =
      run (Fto.Orbit.frame 4) v80 j := by decide +kernel
  exact h j
theorem clear80 : clears d80 := by unfold clears; decide +kernel
theorem covered80 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u80) (w.map move)) 23 :=
  aligned 4 4 u80 v80 d80 w (by decide) (by decide) eq80 clear80

def u81 : List Move := ([7,5,15,9,5,1,12,11,4,1,10,10,10] : List Nat).map (Fin.ofNat 16)
def v81 : List Move := ([7,5,15,9,5,1,12,11,4,1,9,13,9,5] : List Nat).map (Fin.ofNat 16)
def d81 : List Shift := ([5,7,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq81 : run (run (Fto.Orbit.frame 4) u81) ((d81).map move) =
    run (Fto.Orbit.frame 4) v81 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u81) ((d81).map move) j =
      run (Fto.Orbit.frame 4) v81 j := by decide +kernel
  exact h j
theorem clear81 : clears d81 := by unfold clears; decide +kernel
theorem covered81 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u81) (w.map move)) 23 :=
  aligned 4 4 u81 v81 d81 w (by decide) (by decide) eq81 clear81

def u82 : List Move := ([7,10,14,4,10,0,6,8,13,3,6,14,9] : List Nat).map (Fin.ofNat 16)
def v82 : List Move := ([7,10,14,4,10,0,6,8,13,3,0,1,8,1] : List Nat).map (Fin.ofNat 16)
def d82 : List Shift := ([1,0,1,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq82 : run (run (Fto.Orbit.frame 4) u82) ((d82).map move) =
    run (Fto.Orbit.frame 4) v82 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u82) ((d82).map move) j =
      run (Fto.Orbit.frame 4) v82 j := by decide +kernel
  exact h j
theorem clear82 : clears d82 := by unfold clears; decide +kernel
theorem covered82 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u82) (w.map move)) 23 :=
  aligned 4 4 u82 v82 d82 w (by decide) (by decide) eq82 clear82

def u83 : List Move := ([9,3,14,4,2,8,11,4,1,15,1,0,0] : List Nat).map (Fin.ofNat 16)
def v83 : List Move := ([9,3,14,4,2,8,11,4,1,15,10,13,0,2] : List Nat).map (Fin.ofNat 16)
def d83 : List Shift := ([2,7,5,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq83 : run (run (Fto.Orbit.frame 4) u83) ((d83).map move) =
    run (Fto.Orbit.frame 4) v83 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u83) ((d83).map move) j =
      run (Fto.Orbit.frame 4) v83 j := by decide +kernel
  exact h j
theorem clear83 : clears d83 := by unfold clears; decide +kernel
theorem covered83 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u83) (w.map move)) 23 :=
  aligned 4 4 u83 v83 d83 w (by decide) (by decide) eq83 clear83

def u84 : List Move := ([10,3,9,7,12,8,1,12,15,6,8,10,10] : List Nat).map (Fin.ofNat 16)
def v84 : List Move := ([10,3,9,7,12,8,1,12,15,6,5,8,2,1] : List Nat).map (Fin.ofNat 16)
def d84 : List Shift := ([6,0,3,4,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq84 : run (run (Fto.Orbit.frame 4) u84) ((d84).map move) =
    run (Fto.Orbit.frame 4) v84 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u84) ((d84).map move) j =
      run (Fto.Orbit.frame 4) v84 j := by decide +kernel
  exact h j
theorem clear84 : clears d84 := by unfold clears; decide +kernel
theorem covered84 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u84) (w.map move)) 23 :=
  aligned 4 4 u84 v84 d84 w (by decide) (by decide) eq84 clear84

def u85 : List Move := ([10,11,13,6,2,0,9,5,9,8,2,10,10] : List Nat).map (Fin.ofNat 16)
def v85 : List Move := ([10,11,13,6,13,0,10,5,8,5,2,13,8,9] : List Nat).map (Fin.ofNat 16)
def d85 : List Shift := ([0,3,2,0,2,5,3,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq85 : run (run (Fto.Orbit.frame 4) u85) ((d85).map move) =
    run (Fto.Orbit.frame 4) v85 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u85) ((d85).map move) j =
      run (Fto.Orbit.frame 4) v85 j := by decide +kernel
  exact h j
theorem clear85 : clears d85 := by unfold clears; decide +kernel
theorem covered85 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u85) (w.map move)) 23 :=
  aligned 4 4 u85 v85 d85 w (by decide) (by decide) eq85 clear85

def u86 : List Move := ([11,6,13,12,11,13,2,3,3,8,9,9,9] : List Nat).map (Fin.ofNat 16)
def v86 : List Move := ([11,6,13,12,11,13,2,3,3,8,0,2,0,10] : List Nat).map (Fin.ofNat 16)
def d86 : List Shift := ([0,2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq86 : run (run (Fto.Orbit.frame 4) u86) ((d86).map move) =
    run (Fto.Orbit.frame 4) v86 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u86) ((d86).map move) j =
      run (Fto.Orbit.frame 4) v86 j := by decide +kernel
  exact h j
theorem clear86 : clears d86 := by unfold clears; decide +kernel
theorem covered86 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u86) (w.map move)) 23 :=
  aligned 4 4 u86 v86 d86 w (by decide) (by decide) eq86 clear86

def u87 : List Move := ([11,13,12,7,14,15,11,8,6,2,0,4,5] : List Nat).map (Fin.ofNat 16)
def v87 : List Move := ([11,13,12,7,14,15,11,8,6,2,8,13,8,4] : List Nat).map (Fin.ofNat 16)
def d87 : List Shift := ([2,7,6,7] : List Nat).map (Fin.ofNat 8)
theorem eq87 : run (run (Fto.Orbit.frame 4) u87) ((d87).map move) =
    run (Fto.Orbit.frame 4) v87 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u87) ((d87).map move) j =
      run (Fto.Orbit.frame 4) v87 j := by decide +kernel
  exact h j
theorem clear87 : clears d87 := by unfold clears; decide +kernel
theorem covered87 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u87) (w.map move)) 23 :=
  aligned 4 4 u87 v87 d87 w (by decide) (by decide) eq87 clear87

def u88 : List Move := ([11,13,12,14,4,11,8,6,0,12,2,9,9] : List Nat).map (Fin.ofNat 16)
def v88 : List Move := ([11,13,12,14,4,11,8,6,0,12,0,10,5,8] : List Nat).map (Fin.ofNat 16)
def d88 : List Shift := ([5,6,0,6,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq88 : run (run (Fto.Orbit.frame 4) u88) ((d88).map move) =
    run (Fto.Orbit.frame 4) v88 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u88) ((d88).map move) j =
      run (Fto.Orbit.frame 4) v88 j := by decide +kernel
  exact h j
theorem clear88 : clears d88 := by unfold clears; decide +kernel
theorem covered88 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u88) (w.map move)) 23 :=
  aligned 4 4 u88 v88 d88 w (by decide) (by decide) eq88 clear88

def u89 : List Move := ([12,7,13,10,11,6,11,0,14,3,4,12,13] : List Nat).map (Fin.ofNat 16)
def v89 : List Move := ([12,7,13,10,11,6,11,0,14,3,5,1,5,1] : List Nat).map (Fin.ofNat 16)
def d89 : List Shift := ([7,1,3,1] : List Nat).map (Fin.ofNat 8)
theorem eq89 : run (run (Fto.Orbit.frame 4) u89) ((d89).map move) =
    run (Fto.Orbit.frame 4) v89 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u89) ((d89).map move) j =
      run (Fto.Orbit.frame 4) v89 j := by decide +kernel
  exact h j
theorem clear89 : clears d89 := by unfold clears; decide +kernel
theorem covered89 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u89) (w.map move)) 23 :=
  aligned 4 4 u89 v89 d89 w (by decide) (by decide) eq89 clear89

def u90 : List Move := ([13,4,10,1,8,2,9,4,2,6,13,13,13] : List Nat).map (Fin.ofNat 16)
def v90 : List Move := ([13,4,10,1,8,2,9,4,2,6,0,1,0,9] : List Nat).map (Fin.ofNat 16)
def d90 : List Shift := ([0,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq90 : run (run (Fto.Orbit.frame 4) u90) ((d90).map move) =
    run (Fto.Orbit.frame 4) v90 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u90) ((d90).map move) j =
      run (Fto.Orbit.frame 4) v90 j := by decide +kernel
  exact h j
theorem clear90 : clears d90 := by unfold clears; decide +kernel
theorem covered90 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u90) (w.map move)) 23 :=
  aligned 4 4 u90 v90 d90 w (by decide) (by decide) eq90 clear90

def u91 : List Move := ([13,6,5,1,15,5,9,4,11,8,3,3,2] : List Nat).map (Fin.ofNat 16)
def v91 : List Move := ([13,6,5,1,15,5,9,4,11,8,11,5,2,5] : List Nat).map (Fin.ofNat 16)
def d91 : List Shift := ([6,3,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq91 : run (run (Fto.Orbit.frame 4) u91) ((d91).map move) =
    run (Fto.Orbit.frame 4) v91 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u91) ((d91).map move) j =
      run (Fto.Orbit.frame 4) v91 j := by decide +kernel
  exact h j
theorem clear91 : clears d91 := by unfold clears; decide +kernel
theorem covered91 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u91) (w.map move)) 23 :=
  aligned 4 4 u91 v91 d91 w (by decide) (by decide) eq91 clear91

def u92 : List Move := ([13,6,11,12,6,2,8,10,9,6,5,12,5] : List Nat).map (Fin.ofNat 16)
def v92 : List Move := ([13,6,11,12,6,2,8,10,9,6,12,9,5,1] : List Nat).map (Fin.ofNat 16)
def d92 : List Shift := ([3,5,3,1] : List Nat).map (Fin.ofNat 8)
theorem eq92 : run (run (Fto.Orbit.frame 4) u92) ((d92).map move) =
    run (Fto.Orbit.frame 4) v92 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u92) ((d92).map move) j =
      run (Fto.Orbit.frame 4) v92 j := by decide +kernel
  exact h j
theorem clear92 : clears d92 := by unfold clears; decide +kernel
theorem covered92 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u92) (w.map move)) 23 :=
  aligned 4 4 u92 v92 d92 w (by decide) (by decide) eq92 clear92

def u93 : List Move := ([13,6,13,11,14,5,2,9,9,7,5,8,8] : List Nat).map (Fin.ofNat 16)
def v93 : List Move := ([13,6,13,11,14,5,2,9,9,7,10,0,9,13] : List Nat).map (Fin.ofNat 16)
def d93 : List Shift := ([4,7,6,0,5,7] : List Nat).map (Fin.ofNat 8)
theorem eq93 : run (run (Fto.Orbit.frame 4) u93) ((d93).map move) =
    run (Fto.Orbit.frame 4) v93 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u93) ((d93).map move) j =
      run (Fto.Orbit.frame 4) v93 j := by decide +kernel
  exact h j
theorem clear93 : clears d93 := by unfold clears; decide +kernel
theorem covered93 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u93) (w.map move)) 23 :=
  aligned 4 4 u93 v93 d93 w (by decide) (by decide) eq93 clear93

def u94 : List Move := ([13,7,13,6,15,14,10,6,14,11,1,1,1] : List Nat).map (Fin.ofNat 16)
def v94 : List Move := ([13,7,13,6,15,14,10,6,14,11,0,13,8,13] : List Nat).map (Fin.ofNat 16)
def d94 : List Shift := ([0,7,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq94 : run (run (Fto.Orbit.frame 4) u94) ((d94).map move) =
    run (Fto.Orbit.frame 4) v94 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u94) ((d94).map move) j =
      run (Fto.Orbit.frame 4) v94 j := by decide +kernel
  exact h j
theorem clear94 : clears d94 := by unfold clears; decide +kernel
theorem covered94 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u94) (w.map move)) 23 :=
  aligned 4 4 u94 v94 d94 w (by decide) (by decide) eq94 clear94

def u95 : List Move := ([13,11,12,2,9,12,0,4,10,14,10,11,10] : List Nat).map (Fin.ofNat 16)
def v95 : List Move := ([13,11,12,2,9,12,0,4,10,14,11,0,2,0] : List Nat).map (Fin.ofNat 16)
def d95 : List Shift := ([6,0,2,0] : List Nat).map (Fin.ofNat 8)
theorem eq95 : run (run (Fto.Orbit.frame 4) u95) ((d95).map move) =
    run (Fto.Orbit.frame 4) v95 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u95) ((d95).map move) j =
      run (Fto.Orbit.frame 4) v95 j := by decide +kernel
  exact h j
theorem clear95 : clears d95 := by unfold clears; decide +kernel
theorem covered95 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u95) (w.map move)) 23 :=
  aligned 4 4 u95 v95 d95 w (by decide) (by decide) eq95 clear95

def u96 : List Move := ([13,11,12,7,0,14,15,0,9,6,8,13,13] : List Nat).map (Fin.ofNat 16)
def v96 : List Move := ([13,11,12,7,0,14,15,0,9,6,0,5,0,13] : List Nat).map (Fin.ofNat 16)
def d96 : List Shift := ([7,4,3,0,7] : List Nat).map (Fin.ofNat 8)
theorem eq96 : run (run (Fto.Orbit.frame 4) u96) ((d96).map move) =
    run (Fto.Orbit.frame 4) v96 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u96) ((d96).map move) j =
      run (Fto.Orbit.frame 4) v96 j := by decide +kernel
  exact h j
theorem clear96 : clears d96 := by unfold clears; decide +kernel
theorem covered96 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u96) (w.map move)) 23 :=
  aligned 4 4 u96 v96 d96 w (by decide) (by decide) eq96 clear96

def u97 : List Move := ([13,15,12,7,11,14,8,1,1,6,0,0,0] : List Nat).map (Fin.ofNat 16)
def v97 : List Move := ([13,15,12,7,11,14,8,1,1,6,1,10,1,2] : List Nat).map (Fin.ofNat 16)
def d97 : List Shift := ([1,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq97 : run (run (Fto.Orbit.frame 4) u97) ((d97).map move) =
    run (Fto.Orbit.frame 4) v97 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u97) ((d97).map move) j =
      run (Fto.Orbit.frame 4) v97 j := by decide +kernel
  exact h j
theorem clear97 : clears d97 := by unfold clears; decide +kernel
theorem covered97 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u97) (w.map move)) 23 :=
  aligned 4 4 u97 v97 d97 w (by decide) (by decide) eq97 clear97

def u98 : List Move := ([14,1,11,14,3,12,6,2,6,15,5,12,5] : List Nat).map (Fin.ofNat 16)
def v98 : List Move := ([14,1,11,14,3,12,6,2,6,15,12,10,13,10] : List Nat).map (Fin.ofNat 16)
def d98 : List Shift := ([3,6,7,6] : List Nat).map (Fin.ofNat 8)
theorem eq98 : run (run (Fto.Orbit.frame 4) u98) ((d98).map move) =
    run (Fto.Orbit.frame 4) v98 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u98) ((d98).map move) j =
      run (Fto.Orbit.frame 4) v98 j := by decide +kernel
  exact h j
theorem clear98 : clears d98 := by unfold clears; decide +kernel
theorem covered98 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u98) (w.map move)) 23 :=
  aligned 4 4 u98 v98 d98 w (by decide) (by decide) eq98 clear98

def u99 : List Move := ([14,2,6,9,7,1,13,15,11,1,7,7,0] : List Nat).map (Fin.ofNat 16)
def v99 : List Move := ([14,2,6,9,7,1,13,15,11,1,15,1,0,9] : List Nat).map (Fin.ofNat 16)
def d99 : List Shift := ([4,1,0,5] : List Nat).map (Fin.ofNat 8)
theorem eq99 : run (run (Fto.Orbit.frame 4) u99) ((d99).map move) =
    run (Fto.Orbit.frame 4) v99 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u99) ((d99).map move) j =
      run (Fto.Orbit.frame 4) v99 j := by decide +kernel
  exact h j
theorem clear99 : clears d99 := by unfold clears; decide +kernel
theorem covered99 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u99) (w.map move)) 23 :=
  aligned 4 4 u99 v99 d99 w (by decide) (by decide) eq99 clear99

def u100 : List Move := ([14,2,14,1,10,12,14,15,1,5,9,9,9] : List Nat).map (Fin.ofNat 16)
def v100 : List Move := ([14,2,14,1,10,12,14,15,1,5,8,2,0,2] : List Nat).map (Fin.ofNat 16)
def d100 : List Shift := ([4,2,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq100 : run (run (Fto.Orbit.frame 4) u100) ((d100).map move) =
    run (Fto.Orbit.frame 4) v100 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u100) ((d100).map move) j =
      run (Fto.Orbit.frame 4) v100 j := by decide +kernel
  exact h j
theorem clear100 : clears d100 := by unfold clears; decide +kernel
theorem covered100 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u100) (w.map move)) 23 :=
  aligned 4 4 u100 v100 d100 w (by decide) (by decide) eq100 clear100

def u101 : List Move := ([14,5,11,5,14,5,10,1,6,10,13,0,0] : List Nat).map (Fin.ofNat 16)
def v101 : List Move := ([14,5,11,5,14,5,10,1,6,10,0,5,8,13] : List Nat).map (Fin.ofNat 16)
def d101 : List Shift := ([0,3,0,3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq101 : run (run (Fto.Orbit.frame 4) u101) ((d101).map move) =
    run (Fto.Orbit.frame 4) v101 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u101) ((d101).map move) j =
      run (Fto.Orbit.frame 4) v101 j := by decide +kernel
  exact h j
theorem clear101 : clears d101 := by unfold clears; decide +kernel
theorem covered101 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u101) (w.map move)) 23 :=
  aligned 4 4 u101 v101 d101 w (by decide) (by decide) eq101 clear101

def u102 : List Move := ([14,7,5,9,15,13,10,1,9,13,14,14,9] : List Nat).map (Fin.ofNat 16)
def v102 : List Move := ([14,7,5,9,15,13,10,1,9,13,6,8,9,8] : List Nat).map (Fin.ofNat 16)
def d102 : List Shift := ([1,4,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq102 : run (run (Fto.Orbit.frame 4) u102) ((d102).map move) =
    run (Fto.Orbit.frame 4) v102 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u102) ((d102).map move) j =
      run (Fto.Orbit.frame 4) v102 j := by decide +kernel
  exact h j
theorem clear102 : clears d102 := by unfold clears; decide +kernel
theorem covered102 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u102) (w.map move)) 23 :=
  aligned 4 4 u102 v102 d102 w (by decide) (by decide) eq102 clear102

def u103 : List Move := ([14,7,13,8,10,0,3,4,14,3,9,14,9] : List Nat).map (Fin.ofNat 16)
def v103 : List Move := ([14,7,13,8,10,0,3,4,14,3,14,0,1,0] : List Nat).map (Fin.ofNat 16)
def d103 : List Shift := ([5,0,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq103 : run (run (Fto.Orbit.frame 4) u103) ((d103).map move) =
    run (Fto.Orbit.frame 4) v103 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u103) ((d103).map move) j =
      run (Fto.Orbit.frame 4) v103 j := by decide +kernel
  exact h j
theorem clear103 : clears d103 := by unfold clears; decide +kernel
theorem covered103 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u103) (w.map move)) 23 :=
  aligned 4 4 u103 v103 d103 w (by decide) (by decide) eq103 clear103

def u104 : List Move := ([15,12,3,0,4,3,7,1,1,2,9,8,8] : List Nat).map (Fin.ofNat 16)
def v104 : List Move := ([15,12,3,0,4,3,7,1,1,2,13,1,2,5] : List Nat).map (Fin.ofNat 16)
def d104 : List Shift := ([4,1,7,1,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq104 : run (run (Fto.Orbit.frame 4) u104) ((d104).map move) =
    run (Fto.Orbit.frame 4) v104 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 4) u104) ((d104).map move) j =
      run (Fto.Orbit.frame 4) v104 j := by decide +kernel
  exact h j
theorem clear104 : clears d104 := by unfold clears; decide +kernel
theorem covered104 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 4) u104) (w.map move)) 23 :=
  aligned 4 4 u104 v104 d104 w (by decide) (by decide) eq104 clear104

def u105 : List Move := ([0,1,0,12,1,10,7,5,2,13,8,1,1] : List Nat).map (Fin.ofNat 16)
def v105 : List Move := ([0,1,0,12,1,10,7,5,2,13,9,8,9,8] : List Nat).map (Fin.ofNat 16)
def d105 : List Shift := ([1,0,5,4,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq105 : run (run (Fto.Orbit.frame 5) u105) ((d105).map move) =
    run (Fto.Orbit.frame 5) v105 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u105) ((d105).map move) j =
      run (Fto.Orbit.frame 5) v105 j := by decide +kernel
  exact h j
theorem clear105 : clears d105 := by unfold clears; decide +kernel
theorem covered105 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u105) (w.map move)) 23 :=
  aligned 5 5 u105 v105 d105 w (by decide) (by decide) eq105 clear105

def u106 : List Move := ([0,2,4,1,7,4,11,5,11,10,1,12,5] : List Nat).map (Fin.ofNat 16)
def v106 : List Move := ([0,2,4,1,7,4,11,5,11,10,9,13,9,12] : List Nat).map (Fin.ofNat 16)
def d106 : List Shift := ([3,2,7,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq106 : run (run (Fto.Orbit.frame 5) u106) ((d106).map move) =
    run (Fto.Orbit.frame 5) v106 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u106) ((d106).map move) j =
      run (Fto.Orbit.frame 5) v106 j := by decide +kernel
  exact h j
theorem clear106 : clears d106 := by unfold clears; decide +kernel
theorem covered106 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u106) (w.map move)) 23 :=
  aligned 5 5 u106 v106 d106 w (by decide) (by decide) eq106 clear106

def u107 : List Move := ([0,11,14,5,11,4,1,13,15,4,6,6,1] : List Nat).map (Fin.ofNat 16)
def v107 : List Move := ([0,11,14,5,11,4,1,13,15,4,14,0,9,8] : List Nat).map (Fin.ofNat 16)
def d107 : List Shift := ([5,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq107 : run (run (Fto.Orbit.frame 5) u107) ((d107).map move) =
    run (Fto.Orbit.frame 5) v107 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u107) ((d107).map move) j =
      run (Fto.Orbit.frame 5) v107 j := by decide +kernel
  exact h j
theorem clear107 : clears d107 := by unfold clears; decide +kernel
theorem covered107 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u107) (w.map move)) 23 :=
  aligned 5 5 u107 v107 d107 w (by decide) (by decide) eq107 clear107

def u108 : List Move := ([1,8,12,9,13,10,5,8,9,7,3,3,2] : List Nat).map (Fin.ofNat 16)
def v108 : List Move := ([1,8,12,9,13,10,5,8,9,7,11,9,2,9] : List Nat).map (Fin.ofNat 16)
def d108 : List Shift := ([6,5,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq108 : run (run (Fto.Orbit.frame 5) u108) ((d108).map move) =
    run (Fto.Orbit.frame 5) v108 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u108) ((d108).map move) j =
      run (Fto.Orbit.frame 5) v108 j := by decide +kernel
  exact h j
theorem clear108 : clears d108 := by unfold clears; decide +kernel
theorem covered108 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u108) (w.map move)) 23 :=
  aligned 5 5 u108 v108 d108 w (by decide) (by decide) eq108 clear108

def u109 : List Move := ([4,11,13,2,6,9,2,15,8,9,8,15,8] : List Nat).map (Fin.ofNat 16)
def v109 : List Move := ([4,11,13,2,6,9,2,15,8,9,15,13,8,5] : List Nat).map (Fin.ofNat 16)
def d109 : List Shift := ([4,7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq109 : run (run (Fto.Orbit.frame 5) u109) ((d109).map move) =
    run (Fto.Orbit.frame 5) v109 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u109) ((d109).map move) j =
      run (Fto.Orbit.frame 5) v109 j := by decide +kernel
  exact h j
theorem clear109 : clears d109 := by unfold clears; decide +kernel
theorem covered109 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u109) (w.map move)) 23 :=
  aligned 5 5 u109 v109 d109 w (by decide) (by decide) eq109 clear109

def u110 : List Move := ([10,1,11,14,15,13,6,15,0,10,11,3,10] : List Nat).map (Fin.ofNat 16)
def v110 : List Move := ([10,1,11,14,15,13,6,15,0,10,1,10,9,2] : List Nat).map (Fin.ofNat 16)
def d110 : List Shift := ([2,1,6,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq110 : run (run (Fto.Orbit.frame 5) u110) ((d110).map move) =
    run (Fto.Orbit.frame 5) v110 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u110) ((d110).map move) j =
      run (Fto.Orbit.frame 5) v110 j := by decide +kernel
  exact h j
theorem clear110 : clears d110 := by unfold clears; decide +kernel
theorem covered110 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u110) (w.map move)) 23 :=
  aligned 5 5 u110 v110 d110 w (by decide) (by decide) eq110 clear110

def u111 : List Move := ([11,15,13,10,0,14,15,1,11,4,8,8,8] : List Nat).map (Fin.ofNat 16)
def v111 : List Move := ([11,15,13,10,0,14,15,1,11,4,0,2,0,10] : List Nat).map (Fin.ofNat 16)
def d111 : List Shift := ([0,2,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq111 : run (run (Fto.Orbit.frame 5) u111) ((d111).map move) =
    run (Fto.Orbit.frame 5) v111 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u111) ((d111).map move) j =
      run (Fto.Orbit.frame 5) v111 j := by decide +kernel
  exact h j
theorem clear111 : clears d111 := by unfold clears; decide +kernel
theorem covered111 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u111) (w.map move)) 23 :=
  aligned 5 5 u111 v111 d111 w (by decide) (by decide) eq111 clear111

def u112 : List Move := ([12,10,9,12,5,7,5,14,8,15,14,2,2] : List Nat).map (Fin.ofNat 16)
def v112 : List Move := ([12,10,9,12,5,7,5,14,8,15,9,14,10,1] : List Nat).map (Fin.ofNat 16)
def d112 : List Shift := ([2,5,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq112 : run (run (Fto.Orbit.frame 5) u112) ((d112).map move) =
    run (Fto.Orbit.frame 5) v112 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u112) ((d112).map move) j =
      run (Fto.Orbit.frame 5) v112 j := by decide +kernel
  exact h j
theorem clear112 : clears d112 := by unfold clears; decide +kernel
theorem covered112 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u112) (w.map move)) 23 :=
  aligned 5 5 u112 v112 d112 w (by decide) (by decide) eq112 clear112

def u113 : List Move := ([13,8,4,6,5,0,15,4,2,13,9,0,0] : List Nat).map (Fin.ofNat 16)
def v113 : List Move := ([13,8,4,6,5,0,15,4,2,13,13,1,10,5] : List Nat).map (Fin.ofNat 16)
def d113 : List Shift := ([0,1,7,1,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq113 : run (run (Fto.Orbit.frame 5) u113) ((d113).map move) =
    run (Fto.Orbit.frame 5) v113 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 5) u113) ((d113).map move) j =
      run (Fto.Orbit.frame 5) v113 j := by decide +kernel
  exact h j
theorem clear113 : clears d113 := by unfold clears; decide +kernel
theorem covered113 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 5) u113) (w.map move)) 23 :=
  aligned 5 5 u113 v113 d113 w (by decide) (by decide) eq113 clear113

def u114 : List Move := ([0,12,0,11,0,9,15,3,14,8,5,9,9] : List Nat).map (Fin.ofNat 16)
def v114 : List Move := ([0,12,0,11,0,9,15,3,14,8,10,0,9,2] : List Nat).map (Fin.ofNat 16)
def d114 : List Shift := ([5,7,6,0,5,2] : List Nat).map (Fin.ofNat 8)
theorem eq114 : run (run (Fto.Orbit.frame 6) u114) ((d114).map move) =
    run (Fto.Orbit.frame 6) v114 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u114) ((d114).map move) j =
      run (Fto.Orbit.frame 6) v114 j := by decide +kernel
  exact h j
theorem clear114 : clears d114 := by unfold clears; decide +kernel
theorem covered114 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u114) (w.map move)) 23 :=
  aligned 6 6 u114 v114 d114 w (by decide) (by decide) eq114 clear114

def u115 : List Move := ([4,14,3,8,3,9,3,15,5,15,11,3,10] : List Nat).map (Fin.ofNat 16)
def v115 : List Move := ([4,14,3,8,3,9,3,15,5,15,2,8,2,8] : List Nat).map (Fin.ofNat 16)
def d115 : List Shift := ([6,4,2,4] : List Nat).map (Fin.ofNat 8)
theorem eq115 : run (run (Fto.Orbit.frame 6) u115) ((d115).map move) =
    run (Fto.Orbit.frame 6) v115 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u115) ((d115).map move) j =
      run (Fto.Orbit.frame 6) v115 j := by decide +kernel
  exact h j
theorem clear115 : clears d115 := by unfold clears; decide +kernel
theorem covered115 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u115) (w.map move)) 23 :=
  aligned 6 6 u115 v115 d115 w (by decide) (by decide) eq115 clear115

def u116 : List Move := ([5,4,9,2,3,12,5,3,2,12,3,11,2] : List Nat).map (Fin.ofNat 16)
def v116 : List Move := ([5,4,9,2,3,12,5,3,2,12,0,2,8,10] : List Nat).map (Fin.ofNat 16)
def d116 : List Shift := ([6,0,2,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq116 : run (run (Fto.Orbit.frame 6) u116) ((d116).map move) =
    run (Fto.Orbit.frame 6) v116 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u116) ((d116).map move) j =
      run (Fto.Orbit.frame 6) v116 j := by decide +kernel
  exact h j
theorem clear116 : clears d116 := by unfold clears; decide +kernel
theorem covered116 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u116) (w.map move)) 23 :=
  aligned 6 6 u116 v116 d116 w (by decide) (by decide) eq116 clear116

def u117 : List Move := ([5,8,14,7,5,12,7,8,5,11,8,8,8] : List Nat).map (Fin.ofNat 16)
def v117 : List Move := ([5,8,14,7,5,12,7,8,5,11,1,10,9,10] : List Nat).map (Fin.ofNat 16)
def d117 : List Shift := ([1,6,5,6] : List Nat).map (Fin.ofNat 8)
theorem eq117 : run (run (Fto.Orbit.frame 6) u117) ((d117).map move) =
    run (Fto.Orbit.frame 6) v117 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u117) ((d117).map move) j =
      run (Fto.Orbit.frame 6) v117 j := by decide +kernel
  exact h j
theorem clear117 : clears d117 := by unfold clears; decide +kernel
theorem covered117 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u117) (w.map move)) 23 :=
  aligned 6 6 u117 v117 d117 w (by decide) (by decide) eq117 clear117

def u118 : List Move := ([6,8,9,3,14,5,3,7,5,6,10,9,9] : List Nat).map (Fin.ofNat 16)
def v118 : List Move := ([6,8,9,3,14,5,3,7,5,6,1,10,1,10] : List Nat).map (Fin.ofNat 16)
def d118 : List Shift := ([5,2,1,6,1,6] : List Nat).map (Fin.ofNat 8)
theorem eq118 : run (run (Fto.Orbit.frame 6) u118) ((d118).map move) =
    run (Fto.Orbit.frame 6) v118 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u118) ((d118).map move) j =
      run (Fto.Orbit.frame 6) v118 j := by decide +kernel
  exact h j
theorem clear118 : clears d118 := by unfold clears; decide +kernel
theorem covered118 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u118) (w.map move)) 23 :=
  aligned 6 6 u118 v118 d118 w (by decide) (by decide) eq118 clear118

def u119 : List Move := ([7,5,3,14,11,9,7,6,6,2,9,15,0] : List Nat).map (Fin.ofNat 16)
def v119 : List Move := ([7,5,3,14,11,9,7,6,6,2,1,8,1,15] : List Nat).map (Fin.ofNat 16)
def d119 : List Shift := ([0,7,4,3,0] : List Nat).map (Fin.ofNat 8)
theorem eq119 : run (run (Fto.Orbit.frame 6) u119) ((d119).map move) =
    run (Fto.Orbit.frame 6) v119 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u119) ((d119).map move) j =
      run (Fto.Orbit.frame 6) v119 j := by decide +kernel
  exact h j
theorem clear119 : clears d119 := by unfold clears; decide +kernel
theorem covered119 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u119) (w.map move)) 23 :=
  aligned 6 6 u119 v119 d119 w (by decide) (by decide) eq119 clear119

def u120 : List Move := ([7,9,7,6,2,4,8,15,7,3,9,6,9] : List Nat).map (Fin.ofNat 16)
def v120 : List Move := ([7,9,7,6,2,4,8,15,7,3,6,8,1,0] : List Nat).map (Fin.ofNat 16)
def d120 : List Shift := ([5,4,1,0] : List Nat).map (Fin.ofNat 8)
theorem eq120 : run (run (Fto.Orbit.frame 6) u120) ((d120).map move) =
    run (Fto.Orbit.frame 6) v120 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u120) ((d120).map move) j =
      run (Fto.Orbit.frame 6) v120 j := by decide +kernel
  exact h j
theorem clear120 : clears d120 := by unfold clears; decide +kernel
theorem covered120 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u120) (w.map move)) 23 :=
  aligned 6 6 u120 v120 d120 w (by decide) (by decide) eq120 clear120

def u121 : List Move := ([9,3,4,3,14,13,11,1,5,15,13,13,13] : List Nat).map (Fin.ofNat 16)
def v121 : List Move := ([9,3,4,3,14,13,11,1,5,15,0,5,8,13] : List Nat).map (Fin.ofNat 16)
def d121 : List Shift := ([0,3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq121 : run (run (Fto.Orbit.frame 6) u121) ((d121).map move) =
    run (Fto.Orbit.frame 6) v121 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u121) ((d121).map move) j =
      run (Fto.Orbit.frame 6) v121 j := by decide +kernel
  exact h j
theorem clear121 : clears d121 := by unfold clears; decide +kernel
theorem covered121 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u121) (w.map move)) 23 :=
  aligned 6 6 u121 v121 d121 w (by decide) (by decide) eq121 clear121

def u122 : List Move := ([11,0,2,9,6,2,6,13,1,15,2,1,1] : List Nat).map (Fin.ofNat 16)
def v122 : List Move := ([11,0,2,9,6,2,6,13,1,15,1,8,2,5] : List Nat).map (Fin.ofNat 16)
def d122 : List Shift := ([1,6,1,4,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq122 : run (run (Fto.Orbit.frame 6) u122) ((d122).map move) =
    run (Fto.Orbit.frame 6) v122 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u122) ((d122).map move) j =
      run (Fto.Orbit.frame 6) v122 j := by decide +kernel
  exact h j
theorem clear122 : clears d122 := by unfold clears; decide +kernel
theorem covered122 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u122) (w.map move)) 23 :=
  aligned 6 6 u122 v122 d122 w (by decide) (by decide) eq122 clear122

def u123 : List Move := ([13,15,9,13,7,9,7,9,2,1,4,4,5] : List Nat).map (Fin.ofNat 16)
def v123 : List Move := ([13,15,9,13,7,9,7,9,2,1,10,13,2,12] : List Nat).map (Fin.ofNat 16)
def d123 : List Shift := ([3,4,7,0,3] : List Nat).map (Fin.ofNat 8)
theorem eq123 : run (run (Fto.Orbit.frame 6) u123) ((d123).map move) =
    run (Fto.Orbit.frame 6) v123 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u123) ((d123).map move) j =
      run (Fto.Orbit.frame 6) v123 j := by decide +kernel
  exact h j
theorem clear123 : clears d123 := by unfold clears; decide +kernel
theorem covered123 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u123) (w.map move)) 23 :=
  aligned 6 6 u123 v123 d123 w (by decide) (by decide) eq123 clear123

def u124 : List Move := ([14,9,3,8,9,0,1,4,9,0,9,8,8] : List Nat).map (Fin.ofNat 16)
def v124 : List Move := ([14,9,3,8,9,0,1,4,9,0,5,0,9,10] : List Nat).map (Fin.ofNat 16)
def d124 : List Shift := ([4,1,3,0,5,6] : List Nat).map (Fin.ofNat 8)
theorem eq124 : run (run (Fto.Orbit.frame 6) u124) ((d124).map move) =
    run (Fto.Orbit.frame 6) v124 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 6) u124) ((d124).map move) j =
      run (Fto.Orbit.frame 6) v124 j := by decide +kernel
  exact h j
theorem clear124 : clears d124 := by unfold clears; decide +kernel
theorem covered124 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 6) u124) (w.map move)) 23 :=
  aligned 6 6 u124 v124 d124 w (by decide) (by decide) eq124 clear124

def u125 : List Move := ([1,12,6,5,3,1,0,4,14,8,3,3,2] : List Nat).map (Fin.ofNat 16)
def v125 : List Move := ([1,12,6,5,3,1,0,4,14,8,11,0,10,8] : List Nat).map (Fin.ofNat 16)
def d125 : List Shift := ([6,0,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq125 : run (run (Fto.Orbit.frame 7) u125) ((d125).map move) =
    run (Fto.Orbit.frame 7) v125 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u125) ((d125).map move) j =
      run (Fto.Orbit.frame 7) v125 j := by decide +kernel
  exact h j
theorem clear125 : clears d125 := by unfold clears; decide +kernel
theorem covered125 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u125) (w.map move)) 23 :=
  aligned 7 7 u125 v125 d125 w (by decide) (by decide) eq125 clear125

def u126 : List Move := ([3,1,15,13,0,14,13,10,8,1,8,5,5] : List Nat).map (Fin.ofNat 16)
def v126 : List Move := ([3,1,15,13,0,14,13,10,8,1,5,10,5,9] : List Nat).map (Fin.ofNat 16)
def d126 : List Shift := ([3,0,3,6,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq126 : run (run (Fto.Orbit.frame 7) u126) ((d126).map move) =
    run (Fto.Orbit.frame 7) v126 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u126) ((d126).map move) j =
      run (Fto.Orbit.frame 7) v126 j := by decide +kernel
  exact h j
theorem clear126 : clears d126 := by unfold clears; decide +kernel
theorem covered126 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u126) (w.map move)) 23 :=
  aligned 7 7 u126 v126 d126 w (by decide) (by decide) eq126 clear126

def u127 : List Move := ([6,2,15,5,11,1,0,12,8,10,14,14,1] : List Nat).map (Fin.ofNat 16)
def v127 : List Move := ([6,2,15,5,11,1,0,12,8,10,6,13,9,5] : List Nat).map (Fin.ofNat 16)
def d127 : List Shift := ([5,7,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq127 : run (run (Fto.Orbit.frame 7) u127) ((d127).map move) =
    run (Fto.Orbit.frame 7) v127 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u127) ((d127).map move) j =
      run (Fto.Orbit.frame 7) v127 j := by decide +kernel
  exact h j
theorem clear127 : clears d127 := by unfold clears; decide +kernel
theorem covered127 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u127) (w.map move)) 23 :=
  aligned 7 7 u127 v127 d127 w (by decide) (by decide) eq127 clear127

def u128 : List Move := ([6,5,1,0,14,13,15,2,2,14,0,13,13] : List Nat).map (Fin.ofNat 16)
def v128 : List Move := ([6,5,1,0,14,13,15,2,2,14,5,0,13,0] : List Nat).map (Fin.ofNat 16)
def d128 : List Shift := ([7,4,3,0,7,0] : List Nat).map (Fin.ofNat 8)
theorem eq128 : run (run (Fto.Orbit.frame 7) u128) ((d128).map move) =
    run (Fto.Orbit.frame 7) v128 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u128) ((d128).map move) j =
      run (Fto.Orbit.frame 7) v128 j := by decide +kernel
  exact h j
theorem clear128 : clears d128 := by unfold clears; decide +kernel
theorem covered128 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u128) (w.map move)) 23 :=
  aligned 7 7 u128 v128 d128 w (by decide) (by decide) eq128 clear128

def u129 : List Move := ([6,10,12,10,9,8,3,14,15,10,9,2,2] : List Nat).map (Fin.ofNat 16)
def v129 : List Move := ([6,10,12,10,9,8,3,14,15,10,1,10,1,2] : List Nat).map (Fin.ofNat 16)
def d129 : List Shift := ([2,5,6,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq129 : run (run (Fto.Orbit.frame 7) u129) ((d129).map move) =
    run (Fto.Orbit.frame 7) v129 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u129) ((d129).map move) j =
      run (Fto.Orbit.frame 7) v129 j := by decide +kernel
  exact h j
theorem clear129 : clears d129 := by unfold clears; decide +kernel
theorem covered129 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u129) (w.map move)) 23 :=
  aligned 7 7 u129 v129 d129 w (by decide) (by decide) eq129 clear129

def u130 : List Move := ([12,0,3,9,0,11,6,7,6,7,10,0,0] : List Nat).map (Fin.ofNat 16)
def v130 : List Move := ([12,0,3,9,0,11,6,7,6,7,8,10,8,10] : List Nat).map (Fin.ofNat 16)
def d130 : List Shift := ([0,2,4,6,4,6] : List Nat).map (Fin.ofNat 8)
theorem eq130 : run (run (Fto.Orbit.frame 7) u130) ((d130).map move) =
    run (Fto.Orbit.frame 7) v130 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u130) ((d130).map move) j =
      run (Fto.Orbit.frame 7) v130 j := by decide +kernel
  exact h j
theorem clear130 : clears d130 := by unfold clears; decide +kernel
theorem covered130 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u130) (w.map move)) 23 :=
  aligned 7 7 u130 v130 d130 w (by decide) (by decide) eq130 clear130

def u131 : List Move := ([15,10,11,4,9,8,12,7,10,7,11,11,2] : List Nat).map (Fin.ofNat 16)
def v131 : List Move := ([15,10,11,4,9,8,12,7,10,7,3,13,2,13] : List Nat).map (Fin.ofNat 16)
def d131 : List Shift := ([6,7,2,7] : List Nat).map (Fin.ofNat 8)
theorem eq131 : run (run (Fto.Orbit.frame 7) u131) ((d131).map move) =
    run (Fto.Orbit.frame 7) v131 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u131) ((d131).map move) j =
      run (Fto.Orbit.frame 7) v131 j := by decide +kernel
  exact h j
theorem clear131 : clears d131 := by unfold clears; decide +kernel
theorem covered131 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u131) (w.map move)) 23 :=
  aligned 7 7 u131 v131 d131 w (by decide) (by decide) eq131 clear131

def u132 : List Move := ([15,11,4,9,8,11,12,8,5,10,13,12,13] : List Nat).map (Fin.ofNat 16)
def v132 : List Move := ([15,11,4,9,8,11,12,8,5,10,12,8,5,8] : List Nat).map (Fin.ofNat 16)
def d132 : List Shift := ([7,4,3,4] : List Nat).map (Fin.ofNat 8)
theorem eq132 : run (run (Fto.Orbit.frame 7) u132) ((d132).map move) =
    run (Fto.Orbit.frame 7) v132 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 7) u132) ((d132).map move) j =
      run (Fto.Orbit.frame 7) v132 j := by decide +kernel
  exact h j
theorem clear132 : clears d132 := by unfold clears; decide +kernel
theorem covered132 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 7) u132) (w.map move)) 23 :=
  aligned 7 7 u132 v132 d132 w (by decide) (by decide) eq132 clear132

def u133 : List Move := ([1,2,13,11,9,4,5,8,4,2,5,5,5] : List Nat).map (Fin.ofNat 16)
def v133 : List Move := ([1,2,13,11,9,4,5,8,4,2,8,13,8,5] : List Nat).map (Fin.ofNat 16)
def d133 : List Shift := ([4,7,4,3] : List Nat).map (Fin.ofNat 8)
theorem eq133 : run (run (Fto.Orbit.frame 8) u133) ((d133).map move) =
    run (Fto.Orbit.frame 8) v133 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u133) ((d133).map move) j =
      run (Fto.Orbit.frame 8) v133 j := by decide +kernel
  exact h j
theorem clear133 : clears d133 := by unfold clears; decide +kernel
theorem covered133 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u133) (w.map move)) 23 :=
  aligned 8 8 u133 v133 d133 w (by decide) (by decide) eq133 clear133

def u134 : List Move := ([1,6,10,15,8,13,3,1,5,6,3,3,10] : List Nat).map (Fin.ofNat 16)
def v134 : List Move := ([1,6,10,15,8,13,3,1,5,6,11,5,10,5] : List Nat).map (Fin.ofNat 16)
def d134 : List Shift := ([2,3,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq134 : run (run (Fto.Orbit.frame 8) u134) ((d134).map move) =
    run (Fto.Orbit.frame 8) v134 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u134) ((d134).map move) j =
      run (Fto.Orbit.frame 8) v134 j := by decide +kernel
  exact h j
theorem clear134 : clears d134 := by unfold clears; decide +kernel
theorem covered134 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u134) (w.map move)) 23 :=
  aligned 8 8 u134 v134 d134 w (by decide) (by decide) eq134 clear134

def u135 : List Move := ([2,12,10,6,10,5,3,9,1,2,1,11,2] : List Nat).map (Fin.ofNat 16)
def v135 : List Move := ([2,12,10,6,10,5,3,9,1,2,9,10,9,11] : List Nat).map (Fin.ofNat 16)
def d135 : List Shift := ([2,0,6,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq135 : run (run (Fto.Orbit.frame 8) u135) ((d135).map move) =
    run (Fto.Orbit.frame 8) v135 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u135) ((d135).map move) j =
      run (Fto.Orbit.frame 8) v135 j := by decide +kernel
  exact h j
theorem clear135 : clears d135 := by unfold clears; decide +kernel
theorem covered135 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u135) (w.map move)) 23 :=
  aligned 8 8 u135 v135 d135 w (by decide) (by decide) eq135 clear135

def u136 : List Move := ([3,14,2,9,7,9,12,8,4,2,6,6,9] : List Nat).map (Fin.ofNat 16)
def v136 : List Move := ([3,14,2,9,7,9,12,8,4,2,14,8,9,8] : List Nat).map (Fin.ofNat 16)
def d136 : List Shift := ([1,4,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq136 : run (run (Fto.Orbit.frame 8) u136) ((d136).map move) =
    run (Fto.Orbit.frame 8) v136 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u136) ((d136).map move) j =
      run (Fto.Orbit.frame 8) v136 j := by decide +kernel
  exact h j
theorem clear136 : clears d136 := by unfold clears; decide +kernel
theorem covered136 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u136) (w.map move)) 23 :=
  aligned 8 8 u136 v136 d136 w (by decide) (by decide) eq136 clear136

def u137 : List Move := ([4,6,10,12,14,5,3,4,5,1,7,15,0] : List Nat).map (Fin.ofNat 16)
def v137 : List Move := ([4,6,10,12,14,5,3,4,5,1,1,0,9,8] : List Nat).map (Fin.ofNat 16)
def d137 : List Shift := ([4,1,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq137 : run (run (Fto.Orbit.frame 8) u137) ((d137).map move) =
    run (Fto.Orbit.frame 8) v137 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u137) ((d137).map move) j =
      run (Fto.Orbit.frame 8) v137 j := by decide +kernel
  exact h j
theorem clear137 : clears d137 := by unfold clears; decide +kernel
theorem covered137 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u137) (w.map move)) 23 :=
  aligned 8 8 u137 v137 d137 w (by decide) (by decide) eq137 clear137

def u138 : List Move := ([4,11,4,0,13,14,8,14,11,8,1,2,2] : List Nat).map (Fin.ofNat 16)
def v138 : List Move := ([4,11,4,0,13,14,8,14,11,8,13,1,10,8] : List Nat).map (Fin.ofNat 16)
def d138 : List Shift := ([2,5,7,1,6,4] : List Nat).map (Fin.ofNat 8)
theorem eq138 : run (run (Fto.Orbit.frame 8) u138) ((d138).map move) =
    run (Fto.Orbit.frame 8) v138 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u138) ((d138).map move) j =
      run (Fto.Orbit.frame 8) v138 j := by decide +kernel
  exact h j
theorem clear138 : clears d138 := by unfold clears; decide +kernel
theorem covered138 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u138) (w.map move)) 23 :=
  aligned 8 8 u138 v138 d138 w (by decide) (by decide) eq138 clear138

def u139 : List Move := ([4,11,12,14,2,12,2,15,8,13,6,14,9] : List Nat).map (Fin.ofNat 16)
def v139 : List Move := ([4,11,12,14,2,12,2,15,8,13,0,1,8,1] : List Nat).map (Fin.ofNat 16)
def d139 : List Shift := ([1,0,1,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq139 : run (run (Fto.Orbit.frame 8) u139) ((d139).map move) =
    run (Fto.Orbit.frame 8) v139 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u139) ((d139).map move) j =
      run (Fto.Orbit.frame 8) v139 j := by decide +kernel
  exact h j
theorem clear139 : clears d139 := by unfold clears; decide +kernel
theorem covered139 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u139) (w.map move)) 23 :=
  aligned 8 8 u139 v139 d139 w (by decide) (by decide) eq139 clear139

def u140 : List Move := ([5,12,3,8,6,8,10,9,7,5,1,1,1] : List Nat).map (Fin.ofNat 16)
def v140 : List Move := ([5,12,3,8,6,8,10,9,7,5,8,10,8,2] : List Nat).map (Fin.ofNat 16)
def d140 : List Shift := ([4,6,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq140 : run (run (Fto.Orbit.frame 8) u140) ((d140).map move) =
    run (Fto.Orbit.frame 8) v140 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u140) ((d140).map move) j =
      run (Fto.Orbit.frame 8) v140 j := by decide +kernel
  exact h j
theorem clear140 : clears d140 := by unfold clears; decide +kernel
theorem covered140 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u140) (w.map move)) 23 :=
  aligned 8 8 u140 v140 d140 w (by decide) (by decide) eq140 clear140

def u141 : List Move := ([6,5,2,0,2,8,3,1,11,7,8,13,13] : List Nat).map (Fin.ofNat 16)
def v141 : List Move := ([6,5,2,0,2,8,3,1,11,7,9,8,5,10] : List Nat).map (Fin.ofNat 16)
def d141 : List Shift := ([7,0,5,4,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq141 : run (run (Fto.Orbit.frame 8) u141) ((d141).map move) =
    run (Fto.Orbit.frame 8) v141 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u141) ((d141).map move) j =
      run (Fto.Orbit.frame 8) v141 j := by decide +kernel
  exact h j
theorem clear141 : clears d141 := by unfold clears; decide +kernel
theorem covered141 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u141) (w.map move)) 23 :=
  aligned 8 8 u141 v141 d141 w (by decide) (by decide) eq141 clear141

def u142 : List Move := ([8,1,12,8,14,10,15,14,1,12,6,6,9] : List Nat).map (Fin.ofNat 16)
def v142 : List Move := ([8,1,12,8,14,10,15,14,1,12,8,1,0,14] : List Nat).map (Fin.ofNat 16)
def d142 : List Shift := ([6,1,2,1] : List Nat).map (Fin.ofNat 8)
theorem eq142 : run (run (Fto.Orbit.frame 8) u142) ((d142).map move) =
    run (Fto.Orbit.frame 8) v142 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u142) ((d142).map move) j =
      run (Fto.Orbit.frame 8) v142 j := by decide +kernel
  exact h j
theorem clear142 : clears d142 := by unfold clears; decide +kernel
theorem covered142 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u142) (w.map move)) 23 :=
  aligned 8 8 u142 v142 d142 w (by decide) (by decide) eq142 clear142

def u143 : List Move := ([10,14,2,4,1,12,1,14,2,9,12,12,5] : List Nat).map (Fin.ofNat 16)
def v143 : List Move := ([10,14,2,4,1,12,1,14,2,9,4,1,5,1] : List Nat).map (Fin.ofNat 16)
def d143 : List Shift := ([7,1,3,1] : List Nat).map (Fin.ofNat 8)
theorem eq143 : run (run (Fto.Orbit.frame 8) u143) ((d143).map move) =
    run (Fto.Orbit.frame 8) v143 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u143) ((d143).map move) j =
      run (Fto.Orbit.frame 8) v143 j := by decide +kernel
  exact h j
theorem clear143 : clears d143 := by unfold clears; decide +kernel
theorem covered143 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u143) (w.map move)) 23 :=
  aligned 8 8 u143 v143 d143 w (by decide) (by decide) eq143 clear143

def u144 : List Move := ([11,13,12,6,11,6,8,10,9,14,8,13,13] : List Nat).map (Fin.ofNat 16)
def v144 : List Move := ([11,13,12,6,11,6,8,10,9,14,1,8,5,2] : List Nat).map (Fin.ofNat 16)
def d144 : List Shift := ([7,0,1,4,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq144 : run (run (Fto.Orbit.frame 8) u144) ((d144).map move) =
    run (Fto.Orbit.frame 8) v144 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 8) u144) ((d144).map move) j =
      run (Fto.Orbit.frame 8) v144 j := by decide +kernel
  exact h j
theorem clear144 : clears d144 := by unfold clears; decide +kernel
theorem covered144 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 8) u144) (w.map move)) 23 :=
  aligned 8 8 u144 v144 d144 w (by decide) (by decide) eq144 clear144

def u145 : List Move := ([0,2,8,14,15,10,6,3,12,1,5,5,5] : List Nat).map (Fin.ofNat 16)
def v145 : List Move := ([0,2,8,14,15,10,6,3,12,1,1,5,9,5] : List Nat).map (Fin.ofNat 16)
def d145 : List Shift := ([1,3,5,3] : List Nat).map (Fin.ofNat 8)
theorem eq145 : run (run (Fto.Orbit.frame 9) u145) ((d145).map move) =
    run (Fto.Orbit.frame 9) v145 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u145) ((d145).map move) j =
      run (Fto.Orbit.frame 9) v145 j := by decide +kernel
  exact h j
theorem clear145 : clears d145 := by unfold clears; decide +kernel
theorem covered145 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u145) (w.map move)) 23 :=
  aligned 9 9 u145 v145 d145 w (by decide) (by decide) eq145 clear145

def u146 : List Move := ([2,4,9,12,11,15,13,8,12,3,7,15,0] : List Nat).map (Fin.ofNat 16)
def v146 : List Move := ([2,4,9,12,11,15,13,8,12,3,5,0,13,8] : List Nat).map (Fin.ofNat 16)
def d146 : List Shift := ([4,3,0,7,4] : List Nat).map (Fin.ofNat 8)
theorem eq146 : run (run (Fto.Orbit.frame 9) u146) ((d146).map move) =
    run (Fto.Orbit.frame 9) v146 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u146) ((d146).map move) j =
      run (Fto.Orbit.frame 9) v146 j := by decide +kernel
  exact h j
theorem clear146 : clears d146 := by unfold clears; decide +kernel
theorem covered146 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u146) (w.map move)) 23 :=
  aligned 9 9 u146 v146 d146 w (by decide) (by decide) eq146 clear146

def u147 : List Move := ([2,6,10,4,15,9,12,13,14,7,3,11,2] : List Nat).map (Fin.ofNat 16)
def v147 : List Move := ([2,6,10,4,15,9,12,13,14,7,1,5,9,2] : List Nat).map (Fin.ofNat 16)
def d147 : List Shift := ([1,6,3,2,5] : List Nat).map (Fin.ofNat 8)
theorem eq147 : run (run (Fto.Orbit.frame 9) u147) ((d147).map move) =
    run (Fto.Orbit.frame 9) v147 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u147) ((d147).map move) j =
      run (Fto.Orbit.frame 9) v147 j := by decide +kernel
  exact h j
theorem clear147 : clears d147 := by unfold clears; decide +kernel
theorem covered147 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u147) (w.map move)) 23 :=
  aligned 9 9 u147 v147 d147 w (by decide) (by decide) eq147 clear147

def u148 : List Move := ([2,8,14,0,12,11,12,7,2,4,0,0,0] : List Nat).map (Fin.ofNat 16)
def v148 : List Move := ([2,8,14,0,12,11,12,7,2,4,2,13,10,13] : List Nat).map (Fin.ofNat 16)
def d148 : List Shift := ([2,7,6,7] : List Nat).map (Fin.ofNat 8)
theorem eq148 : run (run (Fto.Orbit.frame 9) u148) ((d148).map move) =
    run (Fto.Orbit.frame 9) v148 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u148) ((d148).map move) j =
      run (Fto.Orbit.frame 9) v148 j := by decide +kernel
  exact h j
theorem clear148 : clears d148 := by unfold clears; decide +kernel
theorem covered148 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u148) (w.map move)) 23 :=
  aligned 9 9 u148 v148 d148 w (by decide) (by decide) eq148 clear148

def u149 : List Move := ([4,0,4,9,12,14,12,0,11,1,8,10,10] : List Nat).map (Fin.ofNat 16)
def v149 : List Move := ([4,0,4,9,12,14,12,0,11,1,1,8,1,2] : List Nat).map (Fin.ofNat 16)
def d149 : List Shift := ([6,0,1,4,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq149 : run (run (Fto.Orbit.frame 9) u149) ((d149).map move) =
    run (Fto.Orbit.frame 9) v149 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u149) ((d149).map move) j =
      run (Fto.Orbit.frame 9) v149 j := by decide +kernel
  exact h j
theorem clear149 : clears d149 := by unfold clears; decide +kernel
theorem covered149 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u149) (w.map move)) 23 :=
  aligned 9 9 u149 v149 d149 w (by decide) (by decide) eq149 clear149

def u150 : List Move := ([4,8,13,8,4,3,5,9,11,14,4,12,13] : List Nat).map (Fin.ofNat 16)
def v150 : List Move := ([4,8,13,8,4,3,5,9,11,14,5,9,5,9] : List Nat).map (Fin.ofNat 16)
def d150 : List Shift := ([7,5,3,5] : List Nat).map (Fin.ofNat 8)
theorem eq150 : run (run (Fto.Orbit.frame 9) u150) ((d150).map move) =
    run (Fto.Orbit.frame 9) v150 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u150) ((d150).map move) j =
      run (Fto.Orbit.frame 9) v150 j := by decide +kernel
  exact h j
theorem clear150 : clears d150 := by unfold clears; decide +kernel
theorem covered150 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u150) (w.map move)) 23 :=
  aligned 9 9 u150 v150 d150 w (by decide) (by decide) eq150 clear150

def u151 : List Move := ([4,11,4,14,4,2,4,9,9,4,0,9,9] : List Nat).map (Fin.ofNat 16)
def v151 : List Move := ([4,11,4,14,4,2,4,9,9,4,5,0,5,1] : List Nat).map (Fin.ofNat 16)
def d151 : List Shift := ([3,2,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq151 : run (run (Fto.Orbit.frame 9) u151) ((d151).map move) =
    run (Fto.Orbit.frame 9) v151 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u151) ((d151).map move) j =
      run (Fto.Orbit.frame 9) v151 j := by decide +kernel
  exact h j
theorem clear151 : clears d151 := by unfold clears; decide +kernel
theorem covered151 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u151) (w.map move)) 23 :=
  aligned 9 9 u151 v151 d151 w (by decide) (by decide) eq151 clear151

def u152 : List Move := ([7,6,3,7,10,12,5,10,15,1,15,0,0] : List Nat).map (Fin.ofNat 16)
def v152 : List Move := ([7,6,3,7,10,12,5,10,15,1,9,0,1,15] : List Nat).map (Fin.ofNat 16)
def d152 : List Shift := ([7,0,3,0] : List Nat).map (Fin.ofNat 8)
theorem eq152 : run (run (Fto.Orbit.frame 9) u152) ((d152).map move) =
    run (Fto.Orbit.frame 9) v152 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u152) ((d152).map move) j =
      run (Fto.Orbit.frame 9) v152 j := by decide +kernel
  exact h j
theorem clear152 : clears d152 := by unfold clears; decide +kernel
theorem covered152 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u152) (w.map move)) 23 :=
  aligned 9 9 u152 v152 d152 w (by decide) (by decide) eq152 clear152

def u153 : List Move := ([8,12,9,2,15,14,10,6,7,6,3,10,10] : List Nat).map (Fin.ofNat 16)
def v153 : List Move := ([8,12,9,2,15,14,10,6,7,6,9,10,1,3] : List Nat).map (Fin.ofNat 16)
def d153 : List Shift := ([7,6,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq153 : run (run (Fto.Orbit.frame 9) u153) ((d153).map move) =
    run (Fto.Orbit.frame 9) v153 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u153) ((d153).map move) j =
      run (Fto.Orbit.frame 9) v153 j := by decide +kernel
  exact h j
theorem clear153 : clears d153 := by unfold clears; decide +kernel
theorem covered153 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u153) (w.map move)) 23 :=
  aligned 9 9 u153 v153 d153 w (by decide) (by decide) eq153 clear153

def u154 : List Move := ([9,8,14,7,6,11,7,13,7,14,2,13,13] : List Nat).map (Fin.ofNat 16)
def v154 : List Move := ([9,8,14,7,6,11,7,13,7,14,5,2,5,2] : List Nat).map (Fin.ofNat 16)
def d154 : List Shift := ([7,6,3,2,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq154 : run (run (Fto.Orbit.frame 9) u154) ((d154).map move) =
    run (Fto.Orbit.frame 9) v154 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u154) ((d154).map move) j =
      run (Fto.Orbit.frame 9) v154 j := by decide +kernel
  exact h j
theorem clear154 : clears d154 := by unfold clears; decide +kernel
theorem covered154 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u154) (w.map move)) 23 :=
  aligned 9 9 u154 v154 d154 w (by decide) (by decide) eq154 clear154

def u155 : List Move := ([10,6,15,10,8,3,4,15,5,7,6,6,1] : List Nat).map (Fin.ofNat 16)
def v155 : List Move := ([10,6,15,10,8,3,4,15,5,7,14,0,9,8] : List Nat).map (Fin.ofNat 16)
def d155 : List Shift := ([5,0,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq155 : run (run (Fto.Orbit.frame 9) u155) ((d155).map move) =
    run (Fto.Orbit.frame 9) v155 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u155) ((d155).map move) j =
      run (Fto.Orbit.frame 9) v155 j := by decide +kernel
  exact h j
theorem clear155 : clears d155 := by unfold clears; decide +kernel
theorem covered155 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u155) (w.map move)) 23 :=
  aligned 9 9 u155 v155 d155 w (by decide) (by decide) eq155 clear155

def u156 : List Move := ([13,10,0,12,10,7,2,5,11,7,9,14,9] : List Nat).map (Fin.ofNat 16)
def v156 : List Move := ([13,10,0,12,10,7,2,5,11,7,14,2,1,2] : List Nat).map (Fin.ofNat 16)
def d156 : List Shift := ([5,2,1,2] : List Nat).map (Fin.ofNat 8)
theorem eq156 : run (run (Fto.Orbit.frame 9) u156) ((d156).map move) =
    run (Fto.Orbit.frame 9) v156 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u156) ((d156).map move) j =
      run (Fto.Orbit.frame 9) v156 j := by decide +kernel
  exact h j
theorem clear156 : clears d156 := by unfold clears; decide +kernel
theorem covered156 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u156) (w.map move)) 23 :=
  aligned 9 9 u156 v156 d156 w (by decide) (by decide) eq156 clear156

def u157 : List Move := ([14,2,4,11,4,11,9,8,3,8,3,11,10] : List Nat).map (Fin.ofNat 16)
def v157 : List Move := ([14,2,4,11,4,11,9,8,3,8,0,10,8,2] : List Nat).map (Fin.ofNat 16)
def d157 : List Shift := ([2,0,6,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq157 : run (run (Fto.Orbit.frame 9) u157) ((d157).map move) =
    run (Fto.Orbit.frame 9) v157 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u157) ((d157).map move) j =
      run (Fto.Orbit.frame 9) v157 j := by decide +kernel
  exact h j
theorem clear157 : clears d157 := by unfold clears; decide +kernel
theorem covered157 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u157) (w.map move)) 23 :=
  aligned 9 9 u157 v157 d157 w (by decide) (by decide) eq157 clear157

def u158 : List Move := ([14,12,9,5,6,9,4,2,0,13,4,12,13] : List Nat).map (Fin.ofNat 16)
def v158 : List Move := ([14,12,9,5,6,9,4,2,0,13,10,13,2,5] : List Nat).map (Fin.ofNat 16)
def d158 : List Shift := ([3,6,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq158 : run (run (Fto.Orbit.frame 9) u158) ((d158).map move) =
    run (Fto.Orbit.frame 9) v158 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u158) ((d158).map move) j =
      run (Fto.Orbit.frame 9) v158 j := by decide +kernel
  exact h j
theorem clear158 : clears d158 := by unfold clears; decide +kernel
theorem covered158 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u158) (w.map move)) 23 :=
  aligned 9 9 u158 v158 d158 w (by decide) (by decide) eq158 clear158

def u159 : List Move := ([14,12,9,6,12,0,13,3,5,11,14,14,9] : List Nat).map (Fin.ofNat 16)
def v159 : List Move := ([14,12,9,6,12,0,13,3,5,11,6,8,9,8] : List Nat).map (Fin.ofNat 16)
def d159 : List Shift := ([1,4,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq159 : run (run (Fto.Orbit.frame 9) u159) ((d159).map move) =
    run (Fto.Orbit.frame 9) v159 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 9) u159) ((d159).map move) j =
      run (Fto.Orbit.frame 9) v159 j := by decide +kernel
  exact h j
theorem clear159 : clears d159 := by unfold clears; decide +kernel
theorem covered159 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 9) u159) (w.map move)) 23 :=
  aligned 9 9 u159 v159 d159 w (by decide) (by decide) eq159 clear159

def u160 : List Move := ([0,9,12,10,12,0,6,8,8,11,1,1,1] : List Nat).map (Fin.ofNat 16)
def v160 : List Move := ([0,9,12,10,12,0,6,8,8,11,0,9,0,1] : List Nat).map (Fin.ofNat 16)
def d160 : List Shift := ([0,5,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq160 : run (run (Fto.Orbit.frame 10) u160) ((d160).map move) =
    run (Fto.Orbit.frame 10) v160 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u160) ((d160).map move) j =
      run (Fto.Orbit.frame 10) v160 j := by decide +kernel
  exact h j
theorem clear160 : clears d160 := by unfold clears; decide +kernel
theorem covered160 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u160) (w.map move)) 23 :=
  aligned 10 10 u160 v160 d160 w (by decide) (by decide) eq160 clear160

def u161 : List Move := ([0,15,4,13,1,13,6,2,10,4,8,7,8] : List Nat).map (Fin.ofNat 16)
def v161 : List Move := ([0,15,4,13,1,13,6,2,10,4,7,1,0,1] : List Nat).map (Fin.ofNat 16)
def d161 : List Shift := ([4,1,0,1] : List Nat).map (Fin.ofNat 8)
theorem eq161 : run (run (Fto.Orbit.frame 10) u161) ((d161).map move) =
    run (Fto.Orbit.frame 10) v161 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u161) ((d161).map move) j =
      run (Fto.Orbit.frame 10) v161 j := by decide +kernel
  exact h j
theorem clear161 : clears d161 := by unfold clears; decide +kernel
theorem covered161 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u161) (w.map move)) 23 :=
  aligned 10 10 u161 v161 d161 w (by decide) (by decide) eq161 clear161

def u162 : List Move := ([2,6,7,14,8,14,0,2,15,11,5,5,5] : List Nat).map (Fin.ofNat 16)
def v162 : List Move := ([2,6,7,14,8,14,0,2,15,11,0,10,0,2] : List Nat).map (Fin.ofNat 16)
def d162 : List Shift := ([0,6,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq162 : run (run (Fto.Orbit.frame 10) u162) ((d162).map move) =
    run (Fto.Orbit.frame 10) v162 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u162) ((d162).map move) j =
      run (Fto.Orbit.frame 10) v162 j := by decide +kernel
  exact h j
theorem clear162 : clears d162 := by unfold clears; decide +kernel
theorem covered162 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u162) (w.map move)) 23 :=
  aligned 10 10 u162 v162 d162 w (by decide) (by decide) eq162 clear162

def u163 : List Move := ([3,2,14,4,9,3,8,5,0,12,2,2,2] : List Nat).map (Fin.ofNat 16)
def v163 : List Move := ([3,2,14,4,9,3,8,5,0,12,0,9,8,1] : List Nat).map (Fin.ofNat 16)
def d163 : List Shift := ([0,5,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq163 : run (run (Fto.Orbit.frame 10) u163) ((d163).map move) =
    run (Fto.Orbit.frame 10) v163 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u163) ((d163).map move) j =
      run (Fto.Orbit.frame 10) v163 j := by decide +kernel
  exact h j
theorem clear163 : clears d163 := by unfold clears; decide +kernel
theorem covered163 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u163) (w.map move)) 23 :=
  aligned 10 10 u163 v163 d163 w (by decide) (by decide) eq163 clear163

def u164 : List Move := ([3,5,2,4,0,13,8,9,12,3,14,14,9] : List Nat).map (Fin.ofNat 16)
def v164 : List Move := ([3,5,2,4,0,13,8,9,12,3,6,0,9,0] : List Nat).map (Fin.ofNat 16)
def d164 : List Shift := ([1,0,5,0] : List Nat).map (Fin.ofNat 8)
theorem eq164 : run (run (Fto.Orbit.frame 10) u164) ((d164).map move) =
    run (Fto.Orbit.frame 10) v164 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u164) ((d164).map move) j =
      run (Fto.Orbit.frame 10) v164 j := by decide +kernel
  exact h j
theorem clear164 : clears d164 := by unfold clears; decide +kernel
theorem covered164 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u164) (w.map move)) 23 :=
  aligned 10 10 u164 v164 d164 w (by decide) (by decide) eq164 clear164

def u165 : List Move := ([4,3,0,9,8,12,14,3,0,5,8,7,8] : List Nat).map (Fin.ofNat 16)
def v165 : List Move := ([4,3,0,9,8,12,14,3,0,5,13,8,5,7] : List Nat).map (Fin.ofNat 16)
def d165 : List Shift := ([5,4,1,4] : List Nat).map (Fin.ofNat 8)
theorem eq165 : run (run (Fto.Orbit.frame 10) u165) ((d165).map move) =
    run (Fto.Orbit.frame 10) v165 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u165) ((d165).map move) j =
      run (Fto.Orbit.frame 10) v165 j := by decide +kernel
  exact h j
theorem clear165 : clears d165 := by unfold clears; decide +kernel
theorem covered165 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u165) (w.map move)) 23 :=
  aligned 10 10 u165 v165 d165 w (by decide) (by decide) eq165 clear165

def u166 : List Move := ([6,3,7,9,0,14,2,6,11,6,4,4,13] : List Nat).map (Fin.ofNat 16)
def v166 : List Move := ([6,3,7,9,0,14,2,6,11,6,12,2,13,2] : List Nat).map (Fin.ofNat 16)
def d166 : List Shift := ([3,2,7,2] : List Nat).map (Fin.ofNat 8)
theorem eq166 : run (run (Fto.Orbit.frame 10) u166) ((d166).map move) =
    run (Fto.Orbit.frame 10) v166 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u166) ((d166).map move) j =
      run (Fto.Orbit.frame 10) v166 j := by decide +kernel
  exact h j
theorem clear166 : clears d166 := by unfold clears; decide +kernel
theorem covered166 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u166) (w.map move)) 23 :=
  aligned 10 10 u166 v166 d166 w (by decide) (by decide) eq166 clear166

def u167 : List Move := ([6,11,5,6,12,7,5,7,5,4,2,6,9] : List Nat).map (Fin.ofNat 16)
def v167 : List Move := ([6,11,5,6,12,7,5,7,5,4,10,1,10,6] : List Nat).map (Fin.ofNat 16)
def d167 : List Shift := ([5,0,1,4,5] : List Nat).map (Fin.ofNat 8)
theorem eq167 : run (run (Fto.Orbit.frame 10) u167) ((d167).map move) =
    run (Fto.Orbit.frame 10) v167 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u167) ((d167).map move) j =
      run (Fto.Orbit.frame 10) v167 j := by decide +kernel
  exact h j
theorem clear167 : clears d167 := by unfold clears; decide +kernel
theorem covered167 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u167) (w.map move)) 23 :=
  aligned 10 10 u167 v167 d167 w (by decide) (by decide) eq167 clear167

def u168 : List Move := ([7,3,12,9,4,2,3,1,4,15,14,6,1] : List Nat).map (Fin.ofNat 16)
def v168 : List Move := ([7,3,12,9,4,2,3,1,4,15,2,1,10,9] : List Nat).map (Fin.ofNat 16)
def d168 : List Shift := ([5,2,1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq168 : run (run (Fto.Orbit.frame 10) u168) ((d168).map move) =
    run (Fto.Orbit.frame 10) v168 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u168) ((d168).map move) j =
      run (Fto.Orbit.frame 10) v168 j := by decide +kernel
  exact h j
theorem clear168 : clears d168 := by unfold clears; decide +kernel
theorem covered168 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u168) (w.map move)) 23 :=
  aligned 10 10 u168 v168 d168 w (by decide) (by decide) eq168 clear168

def u169 : List Move := ([7,11,1,5,8,6,1,0,2,13,11,3,10] : List Nat).map (Fin.ofNat 16)
def v169 : List Move := ([7,11,1,5,8,6,1,0,2,13,2,9,10,1] : List Nat).map (Fin.ofNat 16)
def d169 : List Shift := ([6,5,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq169 : run (run (Fto.Orbit.frame 10) u169) ((d169).map move) =
    run (Fto.Orbit.frame 10) v169 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u169) ((d169).map move) j =
      run (Fto.Orbit.frame 10) v169 j := by decide +kernel
  exact h j
theorem clear169 : clears d169 := by unfold clears; decide +kernel
theorem covered169 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u169) (w.map move)) 23 :=
  aligned 10 10 u169 v169 d169 w (by decide) (by decide) eq169 clear169

def u170 : List Move := ([9,13,14,15,5,3,6,1,0,1,12,4,5] : List Nat).map (Fin.ofNat 16)
def v170 : List Move := ([9,13,14,15,5,3,6,1,0,1,0,5,8,13] : List Nat).map (Fin.ofNat 16)
def d170 : List Shift := ([7,0,3,4,7] : List Nat).map (Fin.ofNat 8)
theorem eq170 : run (run (Fto.Orbit.frame 10) u170) ((d170).map move) =
    run (Fto.Orbit.frame 10) v170 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u170) ((d170).map move) j =
      run (Fto.Orbit.frame 10) v170 j := by decide +kernel
  exact h j
theorem clear170 : clears d170 := by unfold clears; decide +kernel
theorem covered170 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u170) (w.map move)) 23 :=
  aligned 10 10 u170 v170 d170 w (by decide) (by decide) eq170 clear170

def u171 : List Move := ([11,0,7,13,10,15,13,1,10,8,1,1,1] : List Nat).map (Fin.ofNat 16)
def v171 : List Move := ([11,0,7,13,10,15,13,1,10,8,2,13,2,5] : List Nat).map (Fin.ofNat 16)
def d171 : List Shift := ([2,7,2,3] : List Nat).map (Fin.ofNat 8)
theorem eq171 : run (run (Fto.Orbit.frame 10) u171) ((d171).map move) =
    run (Fto.Orbit.frame 10) v171 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u171) ((d171).map move) j =
      run (Fto.Orbit.frame 10) v171 j := by decide +kernel
  exact h j
theorem clear171 : clears d171 := by unfold clears; decide +kernel
theorem covered171 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u171) (w.map move)) 23 :=
  aligned 10 10 u171 v171 d171 w (by decide) (by decide) eq171 clear171

def u172 : List Move := ([11,6,5,14,7,14,5,15,15,1,2,11,2] : List Nat).map (Fin.ofNat 16)
def v172 : List Move := ([11,6,5,14,7,14,5,15,15,1,1,2,9,11] : List Nat).map (Fin.ofNat 16)
def d172 : List Shift := ([0,2,4,2] : List Nat).map (Fin.ofNat 8)
theorem eq172 : run (run (Fto.Orbit.frame 10) u172) ((d172).map move) =
    run (Fto.Orbit.frame 10) v172 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u172) ((d172).map move) j =
      run (Fto.Orbit.frame 10) v172 j := by decide +kernel
  exact h j
theorem clear172 : clears d172 := by unfold clears; decide +kernel
theorem covered172 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u172) (w.map move)) 23 :=
  aligned 10 10 u172 v172 d172 w (by decide) (by decide) eq172 clear172

def u173 : List Move := ([11,7,5,2,6,2,14,13,13,15,5,2,2] : List Nat).map (Fin.ofNat 16)
def v173 : List Move := ([11,7,5,2,6,2,14,13,13,15,0,13,9,8] : List Nat).map (Fin.ofNat 16)
def d173 : List Shift := ([2,7,0,7,5,4] : List Nat).map (Fin.ofNat 8)
theorem eq173 : run (run (Fto.Orbit.frame 10) u173) ((d173).map move) =
    run (Fto.Orbit.frame 10) v173 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u173) ((d173).map move) j =
      run (Fto.Orbit.frame 10) v173 j := by decide +kernel
  exact h j
theorem clear173 : clears d173 := by unfold clears; decide +kernel
theorem covered173 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u173) (w.map move)) 23 :=
  aligned 10 10 u173 v173 d173 w (by decide) (by decide) eq173 clear173

def u174 : List Move := ([11,14,13,2,0,15,9,8,10,13,1,5,5] : List Nat).map (Fin.ofNat 16)
def v174 : List Move := ([11,14,13,2,0,15,9,8,10,13,2,0,5,10] : List Nat).map (Fin.ofNat 16)
def d174 : List Shift := ([3,5,2,0,3,6] : List Nat).map (Fin.ofNat 8)
theorem eq174 : run (run (Fto.Orbit.frame 10) u174) ((d174).map move) =
    run (Fto.Orbit.frame 10) v174 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u174) ((d174).map move) j =
      run (Fto.Orbit.frame 10) v174 j := by decide +kernel
  exact h j
theorem clear174 : clears d174 := by unfold clears; decide +kernel
theorem covered174 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u174) (w.map move)) 23 :=
  aligned 10 10 u174 v174 d174 w (by decide) (by decide) eq174 clear174

def u175 : List Move := ([12,7,11,4,0,13,10,8,15,5,9,5,5] : List Nat).map (Fin.ofNat 16)
def v175 : List Move := ([12,7,11,4,0,13,10,8,15,5,13,9,13,9] : List Nat).map (Fin.ofNat 16)
def d175 : List Shift := ([3,1,7,5,7,5] : List Nat).map (Fin.ofNat 8)
theorem eq175 : run (run (Fto.Orbit.frame 10) u175) ((d175).map move) =
    run (Fto.Orbit.frame 10) v175 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u175) ((d175).map move) j =
      run (Fto.Orbit.frame 10) v175 j := by decide +kernel
  exact h j
theorem clear175 : clears d175 := by unfold clears; decide +kernel
theorem covered175 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u175) (w.map move)) 23 :=
  aligned 10 10 u175 v175 d175 w (by decide) (by decide) eq175 clear175

def u176 : List Move := ([14,0,14,4,1,0,13,0,5,11,1,5,5] : List Nat).map (Fin.ofNat 16)
def v176 : List Move := ([14,0,14,4,1,0,13,0,5,11,5,1,13,1] : List Nat).map (Fin.ofNat 16)
def d176 : List Shift := ([3,5,3,1,7,1] : List Nat).map (Fin.ofNat 8)
theorem eq176 : run (run (Fto.Orbit.frame 10) u176) ((d176).map move) =
    run (Fto.Orbit.frame 10) v176 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u176) ((d176).map move) j =
      run (Fto.Orbit.frame 10) v176 j := by decide +kernel
  exact h j
theorem clear176 : clears d176 := by unfold clears; decide +kernel
theorem covered176 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u176) (w.map move)) 23 :=
  aligned 10 10 u176 v176 d176 w (by decide) (by decide) eq176 clear176

def u177 : List Move := ([14,9,3,9,3,0,14,12,2,13,8,8,8] : List Nat).map (Fin.ofNat 16)
def v177 : List Move := ([14,9,3,9,3,0,14,12,2,13,2,5,10,13] : List Nat).map (Fin.ofNat 16)
def d177 : List Shift := ([2,3,6,7] : List Nat).map (Fin.ofNat 8)
theorem eq177 : run (run (Fto.Orbit.frame 10) u177) ((d177).map move) =
    run (Fto.Orbit.frame 10) v177 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u177) ((d177).map move) j =
      run (Fto.Orbit.frame 10) v177 j := by decide +kernel
  exact h j
theorem clear177 : clears d177 := by unfold clears; decide +kernel
theorem covered177 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u177) (w.map move)) 23 :=
  aligned 10 10 u177 v177 d177 w (by decide) (by decide) eq177 clear177

def u178 : List Move := ([14,11,5,4,14,7,14,12,13,2,9,8,8] : List Nat).map (Fin.ofNat 16)
def v178 : List Move := ([14,11,5,4,14,7,14,12,13,2,0,10,5,2] : List Nat).map (Fin.ofNat 16)
def d178 : List Shift := ([4,1,0,6,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq178 : run (run (Fto.Orbit.frame 10) u178) ((d178).map move) =
    run (Fto.Orbit.frame 10) v178 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u178) ((d178).map move) j =
      run (Fto.Orbit.frame 10) v178 j := by decide +kernel
  exact h j
theorem clear178 : clears d178 := by unfold clears; decide +kernel
theorem covered178 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u178) (w.map move)) 23 :=
  aligned 10 10 u178 v178 d178 w (by decide) (by decide) eq178 clear178

def u179 : List Move := ([14,11,9,5,3,6,10,0,8,10,14,6,9] : List Nat).map (Fin.ofNat 16)
def v179 : List Move := ([14,11,9,5,3,6,10,0,8,10,10,1,10,1] : List Nat).map (Fin.ofNat 16)
def d179 : List Shift := ([1,6,1,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq179 : run (run (Fto.Orbit.frame 10) u179) ((d179).map move) =
    run (Fto.Orbit.frame 10) v179 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u179) ((d179).map move) j =
      run (Fto.Orbit.frame 10) v179 j := by decide +kernel
  exact h j
theorem clear179 : clears d179 := by unfold clears; decide +kernel
theorem covered179 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u179) (w.map move)) 23 :=
  aligned 10 10 u179 v179 d179 w (by decide) (by decide) eq179 clear179

def u180 : List Move := ([14,13,2,7,3,1,7,9,1,3,10,1,1] : List Nat).map (Fin.ofNat 16)
def v180 : List Move := ([14,13,2,7,3,1,7,9,1,3,2,1,10,1] : List Nat).map (Fin.ofNat 16)
def d180 : List Shift := ([1,6,1,6,1] : List Nat).map (Fin.ofNat 8)
theorem eq180 : run (run (Fto.Orbit.frame 10) u180) ((d180).map move) =
    run (Fto.Orbit.frame 10) v180 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u180) ((d180).map move) j =
      run (Fto.Orbit.frame 10) v180 j := by decide +kernel
  exact h j
theorem clear180 : clears d180 := by unfold clears; decide +kernel
theorem covered180 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u180) (w.map move)) 23 :=
  aligned 10 10 u180 v180 d180 w (by decide) (by decide) eq180 clear180

def u181 : List Move := ([14,15,3,7,4,13,9,5,3,5,7,15,8] : List Nat).map (Fin.ofNat 16)
def v181 : List Move := ([14,15,3,7,4,13,9,5,3,5,2,8,10,0] : List Nat).map (Fin.ofNat 16)
def d181 : List Shift := ([0,2,4,6,0] : List Nat).map (Fin.ofNat 8)
theorem eq181 : run (run (Fto.Orbit.frame 10) u181) ((d181).map move) =
    run (Fto.Orbit.frame 10) v181 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u181) ((d181).map move) j =
      run (Fto.Orbit.frame 10) v181 j := by decide +kernel
  exact h j
theorem clear181 : clears d181 := by unfold clears; decide +kernel
theorem covered181 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u181) (w.map move)) 23 :=
  aligned 10 10 u181 v181 d181 w (by decide) (by decide) eq181 clear181

def u182 : List Move := ([15,2,14,2,11,0,9,13,8,1,15,15,0] : List Nat).map (Fin.ofNat 16)
def v182 : List Move := ([15,2,14,2,11,0,9,13,8,1,7,9,8,1] : List Nat).map (Fin.ofNat 16)
def d182 : List Shift := ([4,5,4,1] : List Nat).map (Fin.ofNat 8)
theorem eq182 : run (run (Fto.Orbit.frame 10) u182) ((d182).map move) =
    run (Fto.Orbit.frame 10) v182 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u182) ((d182).map move) j =
      run (Fto.Orbit.frame 10) v182 j := by decide +kernel
  exact h j
theorem clear182 : clears d182 := by unfold clears; decide +kernel
theorem covered182 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u182) (w.map move)) 23 :=
  aligned 10 10 u182 v182 d182 w (by decide) (by decide) eq182 clear182

def u183 : List Move := ([15,6,11,14,5,6,5,15,9,0,2,2,2] : List Nat).map (Fin.ofNat 16)
def v183 : List Move := ([15,6,11,14,5,6,5,15,9,0,0,10,0,2] : List Nat).map (Fin.ofNat 16)
def d183 : List Shift := ([0,6,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq183 : run (run (Fto.Orbit.frame 10) u183) ((d183).map move) =
    run (Fto.Orbit.frame 10) v183 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 10) u183) ((d183).map move) j =
      run (Fto.Orbit.frame 10) v183 j := by decide +kernel
  exact h j
theorem clear183 : clears d183 := by unfold clears; decide +kernel
theorem covered183 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 10) u183) (w.map move)) 23 :=
  aligned 10 10 u183 v183 d183 w (by decide) (by decide) eq183 clear183

def u184 : List Move := ([0,6,13,10,4,14,5,8,4,10,9,14,9] : List Nat).map (Fin.ofNat 16)
def v184 : List Move := ([0,6,13,10,4,14,5,8,4,10,14,5,1,5] : List Nat).map (Fin.ofNat 16)
def d184 : List Shift := ([5,3,1,3] : List Nat).map (Fin.ofNat 8)
theorem eq184 : run (run (Fto.Orbit.frame 11) u184) ((d184).map move) =
    run (Fto.Orbit.frame 11) v184 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u184) ((d184).map move) j =
      run (Fto.Orbit.frame 11) v184 j := by decide +kernel
  exact h j
theorem clear184 : clears d184 := by unfold clears; decide +kernel
theorem covered184 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u184) (w.map move)) 23 :=
  aligned 11 11 u184 v184 d184 w (by decide) (by decide) eq184 clear184

def u185 : List Move := ([0,13,3,6,0,11,9,4,15,3,15,15,0] : List Nat).map (Fin.ofNat 16)
def v185 : List Move := ([0,13,3,6,0,11,9,4,15,3,7,2,0,2] : List Nat).map (Fin.ofNat 16)
def d185 : List Shift := ([4,2,0,2] : List Nat).map (Fin.ofNat 8)
theorem eq185 : run (run (Fto.Orbit.frame 11) u185) ((d185).map move) =
    run (Fto.Orbit.frame 11) v185 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u185) ((d185).map move) j =
      run (Fto.Orbit.frame 11) v185 j := by decide +kernel
  exact h j
theorem clear185 : clears d185 := by unfold clears; decide +kernel
theorem covered185 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u185) (w.map move)) 23 :=
  aligned 11 11 u185 v185 d185 w (by decide) (by decide) eq185 clear185

def u186 : List Move := ([4,1,5,8,1,15,1,4,14,5,10,5,5] : List Nat).map (Fin.ofNat 16)
def v186 : List Move := ([4,1,5,8,1,15,1,4,14,5,2,5,10,5] : List Nat).map (Fin.ofNat 16)
def d186 : List Shift := ([3,6,3,6,3] : List Nat).map (Fin.ofNat 8)
theorem eq186 : run (run (Fto.Orbit.frame 11) u186) ((d186).map move) =
    run (Fto.Orbit.frame 11) v186 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u186) ((d186).map move) j =
      run (Fto.Orbit.frame 11) v186 j := by decide +kernel
  exact h j
theorem clear186 : clears d186 := by unfold clears; decide +kernel
theorem covered186 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u186) (w.map move)) 23 :=
  aligned 11 11 u186 v186 d186 w (by decide) (by decide) eq186 clear186

def u187 : List Move := ([4,1,5,8,1,15,1,4,14,5,10,11,10] : List Nat).map (Fin.ofNat 16)
def v187 : List Move := ([4,1,5,8,1,15,1,4,14,5,11,1,10,9] : List Nat).map (Fin.ofNat 16)
def d187 : List Shift := ([6,1,6,5] : List Nat).map (Fin.ofNat 8)
theorem eq187 : run (run (Fto.Orbit.frame 11) u187) ((d187).map move) =
    run (Fto.Orbit.frame 11) v187 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u187) ((d187).map move) j =
      run (Fto.Orbit.frame 11) v187 j := by decide +kernel
  exact h j
theorem clear187 : clears d187 := by unfold clears; decide +kernel
theorem covered187 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u187) (w.map move)) 23 :=
  aligned 11 11 u187 v187 d187 w (by decide) (by decide) eq187 clear187

def u188 : List Move := ([5,12,3,9,10,8,12,14,15,2,13,4,13] : List Nat).map (Fin.ofNat 16)
def v188 : List Move := ([5,12,3,9,10,8,12,14,15,2,4,2,5,2] : List Nat).map (Fin.ofNat 16)
def d188 : List Shift := ([7,2,3,2] : List Nat).map (Fin.ofNat 8)
theorem eq188 : run (run (Fto.Orbit.frame 11) u188) ((d188).map move) =
    run (Fto.Orbit.frame 11) v188 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u188) ((d188).map move) j =
      run (Fto.Orbit.frame 11) v188 j := by decide +kernel
  exact h j
theorem clear188 : clears d188 := by unfold clears; decide +kernel
theorem covered188 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u188) (w.map move)) 23 :=
  aligned 11 11 u188 v188 d188 w (by decide) (by decide) eq188 clear188

def u189 : List Move := ([5,15,13,1,4,10,13,3,1,3,13,9,9] : List Nat).map (Fin.ofNat 16)
def v189 : List Move := ([5,15,13,1,4,10,13,3,1,3,0,10,0,10] : List Nat).map (Fin.ofNat 16)
def d189 : List Shift := ([5,3,0,6,0,6] : List Nat).map (Fin.ofNat 8)
theorem eq189 : run (run (Fto.Orbit.frame 11) u189) ((d189).map move) =
    run (Fto.Orbit.frame 11) v189 := by
  funext j
  have h : ∀ j : Site, run (run (Fto.Orbit.frame 11) u189) ((d189).map move) j =
      run (Fto.Orbit.frame 11) v189 j := by decide +kernel
  exact h j
theorem clear189 : clears d189 := by unfold clears; decide +kernel
theorem covered189 (w : List Shift) :
    within (run (run (Fto.Orbit.frame 11) u189) (w.map move)) 23 :=
  aligned 11 11 u189 v189 d189 w (by decide) (by decide) eq189 clear189

end Fto.Lower.WeightedExtendedConcrete
