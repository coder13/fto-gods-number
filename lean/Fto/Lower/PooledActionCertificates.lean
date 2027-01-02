import Fto.Lower.PermutationTransfer

namespace Fto.PooledActions
open Fto.PermutationTransfer
set_option maxHeartbeats 1000000000

def route0 : List Move := [4, 13]
def source0 : List Move := [12, 0, 13, 0, 7, 2, 6, 1, 7, 3, 2, 14, 2, 5, 14, 4, 10, 15, 11, 6, 11, 6]
def solution0 : List Move := [13, 0, 13, 0, 7, 2, 6, 1, 7, 3, 2, 14, 2, 5, 14, 4, 10, 15, 11, 6, 11, 6]
theorem transfer0 (s : State) (h : goal (run s (route0 ++ source0))) :
    within s 23 :=
  rewrite23 route0 source0 solution0 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route0 ++ source0) i =
        run track (solution0 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route1 : List Move := [12, 13]
def source1 : List Move := [5, 3, 5, 1, 7, 5, 7, 14, 12, 9, 13, 15, 0, 5, 1, 6, 3, 14, 7, 4, 7, 14, 15]
def solution1 : List Move := [12, 3, 5, 1, 7, 5, 7, 14, 12, 9, 13, 15, 0, 5, 1, 6, 3, 14, 7, 4, 7, 14, 15]
theorem transfer1 (s : State) (h : goal (run s (route1 ++ source1))) :
    within s 23 :=
  rewrite23 route1 source1 solution1 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route1 ++ source1) i =
        run track (solution1 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route2 : List Move := [4, 13]
def source2 : List Move := [4, 6, 13, 9, 8, 1, 8, 12, 7, 4, 10, 6, 10, 14, 8, 5, 7, 12, 6, 12, 3, 6]
def solution2 : List Move := [12, 13, 6, 13, 9, 8, 1, 8, 12, 7, 4, 10, 6, 10, 14, 8, 5, 7, 12, 6, 12, 3, 6]
theorem transfer2 (s : State) (h : goal (run s (route2 ++ source2))) :
    within s 23 :=
  rewrite23 route2 source2 solution2 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route2 ++ source2) i =
        run track (solution2 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route3 : List Move := [4, 13]
def source3 : List Move := [12, 7, 5, 14, 15, 6, 4, 6, 4, 5, 2, 9, 0, 13, 2, 1, 8, 11, 14, 15, 11, 4, 7]
def solution3 : List Move := [13, 7, 5, 14, 15, 6, 4, 6, 4, 5, 2, 9, 0, 13, 2, 1, 8, 11, 14, 15, 11, 4, 7]
theorem transfer3 (s : State) (h : goal (run s (route3 ++ source3))) :
    within s 23 :=
  rewrite23 route3 source3 solution3 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route3 ++ source3) i =
        run track (solution3 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route4 : List Move := [4, 13]
def source4 : List Move := [12, 1, 2, 9, 3, 9, 12, 8, 2, 9, 7, 2, 4, 2, 8, 1, 11, 9, 13, 8, 5, 9, 10]
def solution4 : List Move := [13, 1, 2, 9, 3, 9, 12, 8, 2, 9, 7, 2, 4, 2, 8, 1, 11, 9, 13, 8, 5, 9, 10]
theorem transfer4 (s : State) (h : goal (run s (route4 ++ source4))) :
    within s 23 :=
  rewrite23 route4 source4 solution4 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route4 ++ source4) i =
        run track (solution4 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route5 : List Move := [4, 13]
def source5 : List Move := [12, 15, 11, 4, 10, 15, 11, 6, 4, 1, 5, 11, 7, 12, 1, 3, 5, 6, 12, 3, 7, 6, 11]
def solution5 : List Move := [13, 15, 11, 4, 10, 15, 11, 6, 4, 1, 5, 11, 7, 12, 1, 3, 5, 6, 12, 3, 7, 6, 11]
theorem transfer5 (s : State) (h : goal (run s (route5 ++ source5))) :
    within s 23 :=
  rewrite23 route5 source5 solution5 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route5 ++ source5) i =
        run track (solution5 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route6 : List Move := [4, 13]
def source6 : List Move := [12, 8, 1, 8, 15, 10, 12, 13, 15, 11, 10, 4, 10, 9, 4, 14, 2, 7, 3, 12, 3, 12]
def solution6 : List Move := [13, 8, 1, 8, 15, 10, 12, 13, 15, 11, 10, 4, 10, 9, 4, 14, 2, 7, 3, 12, 3, 12]
theorem transfer6 (s : State) (h : goal (run s (route6 ++ source6))) :
    within s 23 :=
  rewrite23 route6 source6 solution6 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route6 ++ source6) i =
        run track (solution6 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route7 : List Move := [4, 13]
def source7 : List Move := [13, 12, 10, 5, 11, 5, 6, 0, 10, 5, 15, 10, 14, 10, 0, 13, 3, 5, 1, 0, 9, 5, 2]
def solution7 : List Move := [5, 10, 5, 11, 5, 6, 0, 10, 5, 15, 10, 14, 10, 0, 13, 3, 5, 1, 0, 9, 5, 2]
theorem transfer7 (s : State) (h : goal (run s (route7 ++ source7))) :
    within s 23 :=
  rewrite23 route7 source7 solution7 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route7 ++ source7) i =
        run track (solution7 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route8 : List Move := [4, 13]
def source8 : List Move := [12, 7, 3, 14, 2, 7, 3, 12, 14, 13, 9, 3, 15, 6, 13, 11, 9, 12, 6, 11, 15, 12, 3]
def solution8 : List Move := [13, 7, 3, 14, 2, 7, 3, 12, 14, 13, 9, 3, 15, 6, 13, 11, 9, 12, 6, 11, 15, 12, 3]
theorem transfer8 (s : State) (h : goal (run s (route8 ++ source8))) :
    within s 23 :=
  rewrite23 route8 source8 solution8 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route8 ++ source8) i =
        run track (solution8 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route9 : List Move := [4, 13]
def source9 : List Move := [13, 12, 15, 5, 6, 15, 6, 2, 14, 7, 13, 7, 0, 6, 12, 3, 9, 6, 11, 7, 4, 15, 11]
def solution9 : List Move := [5, 15, 5, 6, 15, 6, 2, 14, 7, 13, 7, 0, 6, 12, 3, 9, 6, 11, 7, 4, 15, 11]
theorem transfer9 (s : State) (h : goal (run s (route9 ++ source9))) :
    within s 23 :=
  rewrite23 route9 source9 solution9 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route9 ++ source9) i =
        run track (solution9 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route10 : List Move := [4, 13]
def source10 : List Move := [12, 15, 9, 4, 7, 12, 14, 12, 14, 9, 10, 5, 8, 1, 10, 13, 0, 3, 4, 7, 3, 14, 15]
def solution10 : List Move := [13, 15, 9, 4, 7, 12, 14, 12, 14, 9, 10, 5, 8, 1, 10, 13, 0, 3, 4, 7, 3, 14, 15]
theorem transfer10 (s : State) (h : goal (run s (route10 ++ source10))) :
    within s 23 :=
  rewrite23 route10 source10 solution10 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route10 ++ source10) i =
        run track (solution10 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route11 : List Move := [4, 13]
def source11 : List Move := [13, 12, 0, 5, 8, 14, 15, 4, 1, 13, 10, 9, 5, 3, 8, 2, 0, 11, 12, 7, 6, 3]
def solution11 : List Move := [5, 0, 5, 8, 14, 15, 4, 1, 13, 10, 9, 5, 3, 8, 2, 0, 11, 12, 7, 6, 3]
theorem transfer11 (s : State) (h : goal (run s (route11 ++ source11))) :
    within s 23 :=
  rewrite23 route11 source11 solution11 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route11 ++ source11) i =
        run track (solution11 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route12 : List Move := [12, 13]
def source12 : List Move := [4, 15, 5, 1, 15, 11, 6, 15, 3, 4, 7, 5, 1, 11, 15, 1, 2, 5, 9, 5, 2, 1, 8]
def solution12 : List Move := [13, 15, 5, 1, 15, 11, 6, 15, 3, 4, 7, 5, 1, 11, 15, 1, 2, 5, 9, 5, 2, 1, 8]
theorem transfer12 (s : State) (h : goal (run s (route12 ++ source12))) :
    within s 23 :=
  rewrite23 route12 source12 solution12 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route12 ++ source12) i =
        run track (solution12 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route13 : List Move := [13, 0]
def source13 : List Move := [1, 5, 9, 13, 8, 3, 5, 9, 13, 9, 3, 6, 11, 9, 3, 6, 12, 14, 4, 14, 3]
def solution13 : List Move := [13, 0, 1, 5, 9, 13, 8, 3, 5, 9, 13, 9, 3, 6, 11, 9, 3, 6, 12, 14, 4, 14, 3]
theorem transfer13 (s : State) (h : goal (run s (route13 ++ source13))) :
    within s 23 :=
  rewrite23 route13 source13 solution13 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route13 ++ source13) i =
        run track (solution13 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route14 : List Move := [4, 13]
def source14 : List Move := [5, 12, 9, 13, 1, 7, 6, 12, 8, 5, 2, 0, 13, 11, 1, 10, 9, 3, 4, 14, 15, 11]
def solution14 : List Move := [9, 13, 1, 7, 6, 12, 8, 5, 2, 0, 13, 11, 1, 10, 9, 3, 4, 14, 15, 11]
theorem transfer14 (s : State) (h : goal (run s (route14 ++ source14))) :
    within s 23 :=
  rewrite23 route14 source14 solution14 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route14 ++ source14) i =
        run track (solution14 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route15 : List Move := [4, 13]
def source15 : List Move := [12, 6, 13, 8, 6, 3, 15, 6, 11, 12, 14, 13, 8, 3, 6, 8, 10, 13, 0, 13, 10, 8, 1]
def solution15 : List Move := [13, 6, 13, 8, 6, 3, 15, 6, 11, 12, 14, 13, 8, 3, 6, 8, 10, 13, 0, 13, 10, 8, 1]
theorem transfer15 (s : State) (h : goal (run s (route15 ++ source15))) :
    within s 23 :=
  rewrite23 route15 source15 solution15 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route15 ++ source15) i =
        run track (solution15 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route16 : List Move := [2, 3]
def source16 : List Move := [10, 6, 11, 6, 1, 4, 0, 7, 1, 5, 4, 8, 4, 3, 8, 2, 12, 9, 13, 0, 13, 0]
def solution16 : List Move := [3, 6, 11, 6, 1, 4, 0, 7, 1, 5, 4, 8, 4, 3, 8, 2, 12, 9, 13, 0, 13, 0]
theorem transfer16 (s : State) (h : goal (run s (route16 ++ source16))) :
    within s 23 :=
  rewrite23 route16 source16 solution16 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route16 ++ source16) i =
        run track (solution16 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route17 : List Move := [2, 3]
def source17 : List Move := [2, 0, 11, 15, 14, 7, 14, 10, 1, 2, 12, 0, 12, 8, 14, 3, 1, 10, 0, 10, 5, 0]
def solution17 : List Move := [3, 10, 0, 11, 15, 14, 7, 14, 10, 1, 2, 12, 0, 12, 8, 14, 3, 1, 10, 0, 10, 5, 0]
theorem transfer17 (s : State) (h : goal (run s (route17 ++ source17))) :
    within s 23 :=
  rewrite23 route17 source17 solution17 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route17 ++ source17) i =
        run track (solution17 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route18 : List Move := [2, 3]
def source18 : List Move := [10, 1, 3, 8, 9, 0, 2, 0, 2, 3, 4, 15, 6, 11, 4, 7, 14, 13, 8, 9, 13, 2, 1]
def solution18 : List Move := [3, 1, 3, 8, 9, 0, 2, 0, 2, 3, 4, 15, 6, 11, 4, 7, 14, 13, 8, 9, 13, 2, 1]
theorem transfer18 (s : State) (h : goal (run s (route18 ++ source18))) :
    within s 23 :=
  rewrite23 route18 source18 solution18 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route18 ++ source18) i =
        run track (solution18 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route19 : List Move := [3, 10]
def source19 : List Move := [11, 5, 6, 1, 15, 8, 12, 8, 5, 12, 6, 9, 11, 12, 13, 10, 0, 1, 5, 8, 9, 13, 8]
def solution19 : List Move := [10, 5, 1, 6, 15, 8, 12, 8, 5, 12, 6, 9, 11, 12, 13, 10, 0, 1, 5, 8, 9, 13, 8]
theorem transfer19 (s : State) (h : goal (run s (route19 ++ source19))) :
    within s 23 :=
  rewrite23 route19 source19 solution19 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route19 ++ source19) i =
        run track (solution19 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route20 : List Move := [2, 3]
def source20 : List Move := [10, 9, 13, 2, 12, 9, 13, 0, 2, 7, 3, 13, 1, 10, 7, 5, 3, 0, 10, 5, 1, 0, 13]
def solution20 : List Move := [3, 9, 13, 2, 12, 9, 13, 0, 2, 7, 3, 13, 1, 10, 7, 5, 3, 0, 10, 5, 1, 0, 13]
theorem transfer20 (s : State) (h : goal (run s (route20 ++ source20))) :
    within s 23 :=
  rewrite23 route20 source20 solution20 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route20 ++ source20) i =
        run track (solution20 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route21 : List Move := [2, 3]
def source21 : List Move := [10, 7, 4, 15, 5, 15, 10, 14, 4, 15, 1, 4, 2, 4, 14, 7, 13, 15, 11, 14, 3, 15, 12]
def solution21 : List Move := [3, 7, 4, 15, 5, 15, 10, 14, 4, 15, 1, 4, 2, 4, 14, 7, 13, 15, 11, 14, 3, 15, 12]
theorem transfer21 (s : State) (h : goal (run s (route21 ++ source21))) :
    within s 23 :=
  rewrite23 route21 source21 solution21 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route21 ++ source21) i =
        run track (solution21 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route22 : List Move := [3, 6]
def source22 : List Move := [14, 11, 7, 3, 9, 11, 1, 13, 15, 14, 4, 14, 7, 6, 8, 13, 8, 5, 3, 12, 6, 11, 15]
def solution22 : List Move := [7, 3, 9, 11, 1, 13, 15, 14, 4, 14, 7, 6, 8, 13, 8, 5, 3, 12, 6, 11, 15]
theorem transfer22 (s : State) (h : goal (run s (route22 ++ source22))) :
    within s 23 :=
  rewrite23 route22 source22 solution22 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route22 ++ source22) i =
        run track (solution22 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route23 : List Move := [3, 6]
def source23 : List Move := [14, 7, 1, 8, 12, 6, 0, 6, 3, 5, 8, 2, 7, 14, 5, 4, 2, 14, 8, 10, 9, 0, 10]
def solution23 : List Move := [3, 7, 1, 8, 12, 6, 0, 6, 3, 5, 8, 2, 7, 14, 5, 4, 2, 14, 8, 10, 9, 0, 10]
theorem transfer23 (s : State) (h : goal (run s (route23 ++ source23))) :
    within s 23 :=
  rewrite23 route23 source23 solution23 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route23 ++ source23) i =
        run track (solution23 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route24 : List Move := [3, 6]
def source24 : List Move := [14, 15, 4, 11, 13, 2, 12, 11, 5, 15, 4, 8, 11, 12, 10, 6, 5, 11, 5, 8, 5, 10, 1]
def solution24 : List Move := [3, 15, 4, 11, 13, 2, 12, 11, 5, 15, 4, 8, 11, 12, 10, 6, 5, 11, 5, 8, 5, 10, 1]
theorem transfer24 (s : State) (h : goal (run s (route24 ++ source24))) :
    within s 23 :=
  rewrite23 route24 source24 solution24 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route24 ++ source24) i =
        run track (solution24 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route25 : List Move := [2, 3]
def source25 : List Move := [2, 13, 15, 2, 9, 11, 7, 10, 6, 12, 7, 14, 0, 3, 6, 0, 13, 2, 8, 10, 8, 2]
def solution25 : List Move := [3, 10, 13, 15, 2, 9, 11, 7, 10, 6, 12, 7, 14, 0, 3, 6, 0, 13, 2, 8, 10, 8, 2]
theorem transfer25 (s : State) (h : goal (run s (route25 ++ source25))) :
    within s 23 :=
  rewrite23 route25 source25 solution25 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route25 ++ source25) i =
        run track (solution25 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route26 : List Move := [3, 6]
def source26 : List Move := [14, 5, 15, 1, 2, 5, 0, 12, 8, 5, 1, 6, 5, 8, 3, 7, 4, 6, 5, 6, 11, 14, 3]
def solution26 : List Move := [3, 5, 15, 1, 2, 5, 0, 12, 8, 5, 1, 6, 5, 8, 3, 7, 4, 6, 5, 6, 11, 14, 3]
theorem transfer26 (s : State) (h : goal (run s (route26 ++ source26))) :
    within s 23 :=
  rewrite23 route26 source26 solution26 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route26 ++ source26) i =
        run track (solution26 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route27 : List Move := [2, 3]
def source27 : List Move := [10, 14, 7, 14, 9, 12, 10, 11, 9, 13, 12, 2, 12, 15, 2, 8, 4, 1, 5, 10, 5, 10]
def solution27 : List Move := [3, 14, 7, 14, 9, 12, 10, 11, 9, 13, 12, 2, 12, 15, 2, 8, 4, 1, 5, 10, 5, 10]
theorem transfer27 (s : State) (h : goal (run s (route27 ++ source27))) :
    within s 23 :=
  rewrite23 route27 source27 solution27 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route27 ++ source27) i =
        run track (solution27 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route28 : List Move := [2, 3]
def source28 : List Move := [11, 10, 12, 3, 13, 3, 0, 6, 12, 3, 9, 12, 8, 12, 6, 11, 5, 3, 7, 6, 15, 3, 4]
def solution28 : List Move := [12, 3, 13, 3, 0, 6, 12, 3, 9, 12, 8, 12, 6, 11, 5, 3, 7, 6, 15, 3, 4]
theorem transfer28 (s : State) (h : goal (run s (route28 ++ source28))) :
    within s 23 :=
  rewrite23 route28 source28 solution28 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route28 ++ source28) i =
        run track (solution28 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route29 : List Move := [2, 3]
def source29 : List Move := [10, 1, 5, 8, 4, 1, 5, 10, 8, 11, 15, 5, 9, 0, 11, 13, 15, 10, 0, 13, 9, 10, 5]
def solution29 : List Move := [3, 1, 5, 8, 4, 1, 5, 10, 8, 11, 15, 5, 9, 0, 11, 13, 15, 10, 0, 13, 9, 10, 5]
theorem transfer29 (s : State) (h : goal (run s (route29 ++ source29))) :
    within s 23 :=
  rewrite23 route29 source29 solution29 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route29 ++ source29) i =
        run track (solution29 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route30 : List Move := [2, 3]
def source30 : List Move := [10, 9, 15, 2, 1, 10, 8, 10, 8, 15, 12, 3, 14, 7, 12, 11, 6, 5, 2, 1, 5, 8, 9]
def solution30 : List Move := [3, 9, 15, 2, 1, 10, 8, 10, 8, 15, 12, 3, 14, 7, 12, 11, 6, 5, 2, 1, 5, 8, 9]
theorem transfer30 (s : State) (h : goal (run s (route30 ++ source30))) :
    within s 23 :=
  rewrite23 route30 source30 solution30 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route30 ++ source30) i =
        run track (solution30 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route31 : List Move := [2, 3]
def source31 : List Move := [11, 10, 9, 3, 0, 9, 0, 4, 8, 1, 11, 1, 6, 0, 10, 5, 15, 0, 13, 1, 2, 9, 13]
def solution31 : List Move := [9, 3, 0, 9, 0, 4, 8, 1, 11, 1, 6, 0, 10, 5, 15, 0, 13, 1, 2, 9, 13]
theorem transfer31 (s : State) (h : goal (run s (route31 ++ source31))) :
    within s 23 :=
  rewrite23 route31 source31 solution31 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route31 ++ source31) i =
        run track (solution31 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route32 : List Move := [11, 0]
def source32 : List Move := [0, 15, 12, 8, 12, 2, 12, 1, 5, 12, 0, 12, 10, 12, 0, 2, 5, 2, 9, 5, 2]
def solution32 : List Move := [11, 8, 15, 12, 8, 12, 2, 12, 1, 5, 12, 0, 12, 10, 12, 0, 2, 5, 2, 9, 5, 2]
theorem transfer32 (s : State) (h : goal (run s (route32 ++ source32))) :
    within s 23 :=
  rewrite23 route32 source32 solution32 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route32 ++ source32) i =
        run track (solution32 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route33 : List Move := [11, 0]
def source33 : List Move := [8, 11, 14, 4, 7, 4, 9, 13, 1, 10, 13, 2, 13, 12, 15, 12, 6, 3, 15]
def solution33 : List Move := [3, 14, 4, 7, 4, 9, 13, 1, 10, 13, 2, 13, 12, 15, 12, 6, 3, 15]
theorem transfer33 (s : State) (h : goal (run s (route33 ++ source33))) :
    within s 23 :=
  rewrite23 route33 source33 solution33 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route33 ++ source33) i =
        run track (solution33 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route34 : List Move := [2, 11]
def source34 : List Move := [10, 15, 11, 7, 11, 7, 1, 5, 2, 9, 13, 10, 15, 3, 15, 3, 13, 8, 13, 1, 13, 0, 9]
def solution34 : List Move := [11, 15, 11, 7, 11, 7, 1, 5, 2, 9, 13, 10, 15, 3, 15, 3, 13, 8, 13, 1, 13, 0, 9]
theorem transfer34 (s : State) (h : goal (run s (route34 ++ source34))) :
    within s 23 :=
  rewrite23 route34 source34 solution34 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route34 ++ source34) i =
        run track (solution34 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route35 : List Move := [11, 15, 4, 0]
def source35 : List Move := [8, 5, 5, 12, 14, 3, 12, 9, 2, 8, 1, 10, 0, 4, 11, 6, 10, 13, 8, 2, 13, 0]
def solution35 : List Move := [11, 15, 13, 14, 3, 12, 9, 2, 8, 1, 10, 0, 4, 11, 6, 10, 13, 8, 2, 13, 0]
theorem transfer35 (s : State) (h : goal (run s (route35 ++ source35))) :
    within s 23 :=
  rewrite23 route35 source35 solution35 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route35 ++ source35) i =
        run track (solution35 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route36 : List Move := [11, 15, 1, 6]
def source36 : List Move := [1, 14, 12, 7, 14, 13, 0, 10, 5, 8, 2, 6, 15, 4, 8, 9, 10, 0, 9, 2]
def solution36 : List Move := [11, 15, 9, 12, 7, 14, 13, 0, 10, 5, 8, 2, 6, 15, 4, 8, 9, 10, 0, 9, 2]
theorem transfer36 (s : State) (h : goal (run s (route36 ++ source36))) :
    within s 23 :=
  rewrite23 route36 source36 solution36 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route36 ++ source36) i =
        run track (solution36 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route37 : List Move := [2, 11]
def source37 : List Move := [3, 9, 7, 1, 12, 13, 0, 10, 14, 5, 8, 4, 11, 15, 13, 0, 2, 1, 5, 10, 9, 8]
def solution37 : List Move := [2, 9, 7, 1, 12, 13, 0, 10, 14, 5, 8, 4, 11, 15, 13, 0, 2, 1, 5, 10, 9, 8]
theorem transfer37 (s : State) (h : goal (run s (route37 ++ source37))) :
    within s 23 :=
  rewrite23 route37 source37 solution37 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route37 ++ source37) i =
        run track (solution37 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route38 : List Move := [2, 11]
def source38 : List Move := [10, 15, 11, 6, 15, 6, 10, 9, 10, 13, 1, 10, 5, 14, 7, 6, 10, 5, 10, 13, 10, 6, 3]
def solution38 : List Move := [11, 15, 11, 6, 15, 6, 10, 9, 10, 13, 1, 10, 5, 14, 7, 6, 10, 5, 10, 13, 10, 6, 3]
theorem transfer38 (s : State) (h : goal (run s (route38 ++ source38))) :
    within s 23 :=
  rewrite23 route38 source38 solution38 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route38 ++ source38) i =
        run track (solution38 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route39 : List Move := [11, 0]
def source39 : List Move := [8, 3, 15, 12, 11, 4, 8, 2, 0, 10, 12, 3, 2, 8, 13, 10, 0, 5, 4, 7, 11, 15]
def solution39 : List Move := [15, 12, 11, 4, 8, 2, 0, 10, 12, 3, 2, 8, 13, 10, 0, 5, 4, 7, 11, 15]
theorem transfer39 (s : State) (h : goal (run s (route39 ++ source39))) :
    within s 23 :=
  rewrite23 route39 source39 solution39 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route39 ++ source39) i =
        run track (solution39 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route40 : List Move := [11, 7, 2]
def source40 : List Move := [11, 10, 11, 4, 14, 15, 1, 14, 5, 9, 0, 5, 8, 5, 6, 7, 6, 12, 11, 7]
def solution40 : List Move := [11, 7, 3, 4, 14, 15, 1, 14, 5, 9, 0, 5, 8, 5, 6, 7, 6, 12, 11, 7]
theorem transfer40 (s : State) (h : goal (run s (route40 ++ source40))) :
    within s 23 :=
  rewrite23 route40 source40 solution40 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route40 ++ source40) i =
        run track (solution40 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route41 : List Move := [2, 11]
def source41 : List Move := [10, 15, 11, 6, 7, 9, 2, 13, 9, 10, 5, 9, 15, 14, 3, 0, 10, 5, 8, 10, 13, 10]
def solution41 : List Move := [11, 15, 11, 6, 7, 9, 2, 13, 9, 10, 5, 9, 15, 14, 3, 0, 10, 5, 8, 10, 13, 10]
theorem transfer41 (s : State) (h : goal (run s (route41 ++ source41))) :
    within s 23 :=
  rewrite23 route41 source41 solution41 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route41 ++ source41) i =
        run track (solution41 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route42 : List Move := [2, 11]
def source42 : List Move := [10, 13, 0, 9, 15, 6, 8, 9, 7, 13, 0, 12, 9, 8, 14, 2, 7, 9, 7, 12, 7, 14, 3]
def solution42 : List Move := [11, 13, 0, 9, 15, 6, 8, 9, 7, 13, 0, 12, 9, 8, 14, 2, 7, 9, 7, 12, 7, 14, 3]
theorem transfer42 (s : State) (h : goal (run s (route42 ++ source42))) :
    within s 23 :=
  rewrite23 route42 source42 solution42 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route42 ++ source42) i =
        run track (solution42 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route43 : List Move := [2, 11]
def source43 : List Move := [10, 7, 13, 3, 6, 7, 4, 8, 12, 7, 3, 2, 7, 12, 1, 5, 0, 2, 7, 2, 9, 10, 1]
def solution43 : List Move := [11, 7, 13, 3, 6, 7, 4, 8, 12, 7, 3, 2, 7, 12, 1, 5, 0, 2, 7, 2, 9, 10, 1]
theorem transfer43 (s : State) (h : goal (run s (route43 ++ source43))) :
    within s 23 :=
  rewrite23 route43 source43 solution43 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route43 ++ source43) i =
        run track (solution43 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route44 : List Move := [11, 7, 2]
def source44 : List Move := [10, 9, 4, 2, 11, 12, 10, 12, 2, 7, 13, 7, 1, 0, 15, 2, 15, 0, 13, 2, 5, 9]
def solution44 : List Move := [11, 7, 9, 4, 2, 11, 12, 10, 12, 2, 7, 13, 7, 1, 0, 15, 2, 15, 0, 13, 2, 5, 9]
theorem transfer44 (s : State) (h : goal (run s (route44 ++ source44))) :
    within s 23 :=
  rewrite23 route44 source44 solution44 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route44 ++ source44) i =
        run track (solution44 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route45 : List Move := [2, 11]
def source45 : List Move := [10, 5, 3, 12, 8, 2, 4, 2, 1, 7, 12, 6, 5, 10, 7, 0, 6, 10, 12, 14, 11, 4, 14]
def solution45 : List Move := [11, 5, 3, 12, 8, 2, 4, 2, 1, 7, 12, 6, 5, 10, 7, 0, 6, 10, 12, 14, 11, 4, 14]
theorem transfer45 (s : State) (h : goal (run s (route45 ++ source45))) :
    within s 23 :=
  rewrite23 route45 source45 solution45 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route45 ++ source45) i =
        run track (solution45 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route46 : List Move := [2, 11]
def source46 : List Move := [2, 3, 14, 13, 9, 10, 11, 14, 12, 14, 9, 11, 0, 1, 11, 12, 10, 9, 8, 9, 8, 9, 0]
def solution46 : List Move := [10, 14, 13, 9, 10, 11, 14, 12, 14, 9, 11, 0, 1, 11, 12, 10, 9, 8, 9, 8, 9, 0]
theorem transfer46 (s : State) (h : goal (run s (route46 ++ source46))) :
    within s 23 :=
  rewrite23 route46 source46 solution46 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route46 ++ source46) i =
        run track (solution46 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route47 : List Move := [0, 15]
def source47 : List Move := [15, 8, 6, 3, 8, 3, 5, 6, 7, 12, 3, 5, 11, 7, 4, 10, 6, 7, 14, 3, 7, 6, 11]
def solution47 : List Move := [7, 6, 3, 8, 3, 5, 6, 7, 12, 3, 5, 11, 7, 4, 10, 6, 7, 14, 3, 7, 6, 11]
theorem transfer47 (s : State) (h : goal (run s (route47 ++ source47))) :
    within s 23 :=
  rewrite23 route47 source47 solution47 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route47 ++ source47) i =
        run track (solution47 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route48 : List Move := [0, 15]
def source48 : List Move := [8, 6, 0, 12, 14, 3, 9, 8, 12, 8, 14, 0, 4, 11, 6, 5, 6, 4, 11, 7, 14, 15]
def solution48 : List Move := [15, 6, 0, 12, 14, 3, 9, 8, 12, 8, 14, 0, 4, 11, 6, 5, 6, 4, 11, 7, 14, 15]
theorem transfer48 (s : State) (h : goal (run s (route48 ++ source48))) :
    within s 23 :=
  rewrite23 route48 source48 solution48 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route48 ++ source48) i =
        run track (solution48 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route49 : List Move := [0, 15]
def source49 : List Move := [8, 6, 12, 1, 5, 0, 13, 0, 6, 15, 14, 2, 12, 2, 4, 0, 9, 15, 6, 12, 6, 11, 12]
def solution49 : List Move := [15, 6, 12, 1, 5, 0, 13, 0, 6, 15, 14, 2, 12, 2, 4, 0, 9, 15, 6, 12, 6, 11, 12]
theorem transfer49 (s : State) (h : goal (run s (route49 ++ source49))) :
    within s 23 :=
  rewrite23 route49 source49 solution49 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route49 ++ source49) i =
        run track (solution49 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route50 : List Move := [0, 15]
def source50 : List Move := [8, 12, 6, 13, 9, 8, 1, 8, 12, 7, 4, 10, 6, 10, 14, 8, 5, 7, 12, 6, 12, 3, 6]
def solution50 : List Move := [15, 12, 6, 13, 9, 8, 1, 8, 12, 7, 4, 10, 6, 10, 14, 8, 5, 7, 12, 6, 12, 3, 6]
theorem transfer50 (s : State) (h : goal (run s (route50 ++ source50))) :
    within s 23 :=
  rewrite23 route50 source50 solution50 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route50 ++ source50) i =
        run track (solution50 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route51 : List Move := [0, 15]
def source51 : List Move := [8, 12, 8, 6, 4, 11, 5, 0, 6, 0, 4, 8, 14, 3, 12, 9, 12, 14, 3, 15, 4, 7]
def solution51 : List Move := [15, 12, 8, 6, 4, 11, 5, 0, 6, 0, 4, 8, 14, 3, 12, 9, 12, 14, 3, 15, 4, 7]
theorem transfer51 (s : State) (h : goal (run s (route51 ++ source51))) :
    within s 23 :=
  rewrite23 route51 source51 solution51 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route51 ++ source51) i =
        run track (solution51 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route52 : List Move := [0, 15]
def source52 : List Move := [7, 8, 12, 11, 0, 11, 9, 12, 15, 6, 11, 9, 3, 15, 14, 2, 12, 15, 4, 11, 15, 12, 3]
def solution52 : List Move := [12, 11, 0, 11, 9, 12, 15, 6, 11, 9, 3, 15, 14, 2, 12, 15, 4, 11, 15, 12, 3]
theorem transfer52 (s : State) (h : goal (run s (route52 ++ source52))) :
    within s 23 :=
  rewrite23 route52 source52 solution52 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route52 ++ source52) i =
        run track (solution52 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route53 : List Move := [15, 2, 11]
def source53 : List Move := [10, 9, 1, 2, 1, 10, 9, 6, 4, 3, 9, 6, 2, 0, 10, 1, 8, 14, 11, 12, 14, 11]
def solution53 : List Move := [15, 2, 11, 1, 10, 9, 6, 4, 3, 9, 6, 2, 0, 10, 1, 8, 14, 11, 12, 14, 11]
theorem transfer53 (s : State) (h : goal (run s (route53 ++ source53))) :
    within s 23 :=
  rewrite23 route53 source53 solution53 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route53 ++ source53) i =
        run track (solution53 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route54 : List Move := [0, 15]
def source54 : List Move := [7, 8, 7, 5, 4, 1, 8, 2, 13, 0, 10, 9, 12, 7, 3, 9, 13, 8, 2, 0, 1, 10, 5]
def solution54 : List Move := [7, 4, 5, 1, 8, 2, 13, 0, 10, 9, 12, 7, 3, 9, 13, 8, 2, 0, 1, 10, 5]
theorem transfer54 (s : State) (h : goal (run s (route54 ++ source54))) :
    within s 23 :=
  rewrite23 route54 source54 solution54 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route54 ++ source54) i =
        run track (solution54 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route55 : List Move := [0, 15]
def source55 : List Move := [7, 8, 6, 3, 2, 13, 10, 8, 5, 0, 11, 14, 15, 3, 8, 13, 8, 9, 5, 9, 8, 9]
def solution55 : List Move := [6, 2, 3, 13, 10, 8, 5, 0, 11, 14, 15, 3, 8, 13, 8, 9, 5, 9, 8, 9]
theorem transfer55 (s : State) (h : goal (run s (route55 ++ source55))) :
    within s 23 :=
  rewrite23 route55 source55 solution55 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route55 ++ source55) i =
        run track (solution55 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route56 : List Move := [0, 15]
def source56 : List Move := [7, 8, 6, 12, 8, 9, 10, 8, 10, 8, 1, 10, 4, 14, 15, 3, 8, 5, 8, 13, 2, 8, 10]
def solution56 : List Move := [6, 12, 8, 9, 10, 8, 10, 8, 1, 10, 4, 14, 15, 3, 8, 5, 8, 13, 2, 8, 10]
theorem transfer56 (s : State) (h : goal (run s (route56 ++ source56))) :
    within s 23 :=
  rewrite23 route56 source56 solution56 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route56 ++ source56) i =
        run track (solution56 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route57 : List Move := [15, 3, 4, 0]
def source57 : List Move := [8, 4, 14, 15, 13, 0, 5, 8, 6, 3, 5, 8, 10, 13, 0, 2, 11, 14, 7, 6, 4]
def solution57 : List Move := [15, 3, 12, 14, 15, 13, 0, 5, 8, 6, 3, 5, 8, 10, 13, 0, 2, 11, 14, 7, 6, 4]
theorem transfer57 (s : State) (h : goal (run s (route57 ++ source57))) :
    within s 23 :=
  rewrite23 route57 source57 solution57 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route57 ++ source57) i =
        run track (solution57 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route58 : List Move := [0, 15]
def source58 : List Move := [0, 8, 8, 10, 8, 2, 0, 15, 12, 11, 0, 15, 10, 9, 2, 8, 1, 7, 3, 4, 7, 3]
def solution58 : List Move := [15, 10, 8, 2, 0, 15, 12, 11, 0, 15, 10, 9, 2, 8, 1, 7, 3, 4, 7, 3]
theorem transfer58 (s : State) (h : goal (run s (route58 ++ source58))) :
    within s 23 :=
  rewrite23 route58 source58 solution58 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route58 ++ source58) i =
        run track (solution58 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route59 : List Move := [0, 15]
def source59 : List Move := [8, 10, 9, 5, 1, 4, 13, 0, 2, 3, 14, 13, 12, 8, 9, 7, 4, 14, 11, 15, 14, 7, 11]
def solution59 : List Move := [15, 10, 9, 5, 1, 4, 13, 0, 2, 3, 14, 13, 12, 8, 9, 7, 4, 14, 11, 15, 14, 7, 11]
theorem transfer59 (s : State) (h : goal (run s (route59 ++ source59))) :
    within s 23 :=
  rewrite23 route59 source59 solution59 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route59 ++ source59) i =
        run track (solution59 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route60 : List Move := [0, 15]
def source60 : List Move := [8, 4, 1, 4, 8, 13, 7, 1, 10, 12, 9, 8, 9, 3, 7, 14, 0, 2, 5, 8, 13, 9, 2]
def solution60 : List Move := [15, 4, 1, 4, 8, 13, 7, 1, 10, 12, 9, 8, 9, 3, 7, 14, 0, 2, 5, 8, 13, 9, 2]
theorem transfer60 (s : State) (h : goal (run s (route60 ++ source60))) :
    within s 23 :=
  rewrite23 route60 source60 solution60 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route60 ++ source60) i =
        run track (solution60 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route61 : List Move := [0, 4]
def source61 : List Move := [4, 10, 4, 3, 13, 12, 0, 7, 10, 13, 10, 5, 7, 14, 10, 0, 14, 3, 14, 15, 6, 4]
def solution61 : List Move := [0, 12, 10, 4, 3, 13, 12, 0, 7, 10, 13, 10, 5, 7, 14, 10, 0, 14, 3, 14, 15, 6, 4]
theorem transfer61 (s : State) (h : goal (run s (route61 ++ source61))) :
    within s 23 :=
  rewrite23 route61 source61 solution61 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route61 ++ source61) i =
        run track (solution61 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route62 : List Move := [0, 4]
def source62 : List Move := [12, 15, 10, 7, 3, 8, 15, 1, 6, 10, 8, 10, 0, 6, 12, 10, 1, 12, 3, 12, 14, 4, 7]
def solution62 : List Move := [0, 15, 10, 7, 3, 8, 15, 1, 6, 10, 8, 10, 0, 6, 12, 10, 1, 12, 3, 12, 14, 4, 7]
theorem transfer62 (s : State) (h : goal (run s (route62 ++ source62))) :
    within s 23 :=
  rewrite23 route62 source62 solution62 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route62 ++ source62) i =
        run track (solution62 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route63 : List Move := [0, 7]
def source63 : List Move := [8, 14, 12, 0, 14, 0, 5, 14, 7, 0, 9, 8, 10, 9, 3, 13, 15, 4, 7, 4, 11, 6, 12]
def solution63 : List Move := [7, 14, 12, 0, 14, 0, 5, 14, 7, 0, 9, 8, 10, 9, 3, 13, 15, 4, 7, 4, 11, 6, 12]
theorem transfer63 (s : State) (h : goal (run s (route63 ++ source63))) :
    within s 23 :=
  rewrite23 route63 source63 solution63 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route63 ++ source63) i =
        run track (solution63 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route64 : List Move := [2, 3]
def source64 : List Move := [3, 11, 1, 11, 14, 2, 3, 13, 12, 1, 2, 1, 10, 12, 7, 1, 13, 7, 14, 7, 4, 15, 11]
def solution64 : List Move := [2, 3, 1, 11, 14, 2, 3, 13, 12, 1, 2, 1, 10, 12, 7, 1, 13, 7, 14, 7, 4, 15, 11]
theorem transfer64 (s : State) (h : goal (run s (route64 ++ source64))) :
    within s 23 :=
  rewrite23 route64 source64 solution64 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route64 ++ source64) i =
        run track (solution64 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route65 : List Move := [2, 3]
def source65 : List Move := [11, 7, 1, 15, 14, 0, 7, 10, 11, 1, 0, 1, 8, 11, 4, 1, 10, 4, 14, 4, 3, 12, 15]
def solution65 : List Move := [2, 7, 1, 15, 14, 0, 7, 10, 11, 1, 0, 1, 8, 11, 4, 1, 10, 4, 14, 4, 3, 12, 15]
theorem transfer65 (s : State) (h : goal (run s (route65 ++ source65))) :
    within s 23 :=
  rewrite23 route65 source65 solution65 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route65 ++ source65) i =
        run track (solution65 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route66 : List Move := [0, 15]
def source66 : List Move := [14, 13, 4, 6, 5, 6, 13, 11, 1, 11, 8, 10, 3, 13, 3, 10, 1, 13, 9, 0]
def solution66 : List Move := [0, 15, 14, 13, 4, 6, 5, 6, 13, 11, 1, 11, 8, 10, 3, 13, 3, 10, 1, 13, 9, 0]
theorem transfer66 (s : State) (h : goal (run s (route66 ++ source66))) :
    within s 23 :=
  rewrite23 route66 source66 solution66 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route66 ++ source66) i =
        run track (solution66 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route67 : List Move := [8, 15]
def source67 : List Move := [7, 4, 3, 7, 10, 8, 9, 12, 1, 0, 10, 7, 0, 4, 14, 15, 5, 0, 2, 1, 13, 2, 5]
def solution67 : List Move := [8, 4, 3, 7, 10, 8, 9, 12, 1, 0, 10, 7, 0, 4, 14, 15, 5, 0, 2, 1, 13, 2, 5]
theorem transfer67 (s : State) (h : goal (run s (route67 ++ source67))) :
    within s 23 :=
  rewrite23 route67 source67 solution67 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route67 ++ source67) i =
        run track (solution67 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route68 : List Move := [8, 15]
def source68 : List Move := [2, 9, 11, 6, 10, 9, 3, 8, 2, 15, 9, 10, 14, 5, 3, 9, 3, 15, 3, 14, 4]
def solution68 : List Move := [8, 15, 2, 9, 11, 6, 10, 9, 3, 8, 2, 15, 9, 10, 14, 5, 3, 9, 3, 15, 3, 14, 4]
theorem transfer68 (s : State) (h : goal (run s (route68 ++ source68))) :
    within s 23 :=
  rewrite23 route68 source68 solution68 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route68 ++ source68) i =
        run track (solution68 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route69 : List Move := [15, 3, 5]
def source69 : List Move := [13, 9, 7, 5, 12, 15, 13, 15, 5, 3, 8, 3, 1, 2, 11, 5, 11, 2, 8, 5, 0, 9]
def solution69 : List Move := [15, 3, 9, 7, 5, 12, 15, 13, 15, 5, 3, 8, 3, 1, 2, 11, 5, 11, 2, 8, 5, 0, 9]
theorem transfer69 (s : State) (h : goal (run s (route69 ++ source69))) :
    within s 23 :=
  rewrite23 route69 source69 solution69 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route69 ++ source69) i =
        run track (solution69 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route70 : List Move := [15, 11, 1, 14]
def source70 : List Move := [9, 15, 12, 7, 8, 9, 2, 5, 11, 12, 2, 6, 15, 9, 11, 10, 0, 13, 1, 8, 9, 2]
def solution70 : List Move := [12, 15, 11, 14, 8, 9, 2, 5, 11, 12, 2, 6, 15, 9, 11, 10, 0, 13, 1, 8, 9, 2]
theorem transfer70 (s : State) (h : goal (run s (route70 ++ source70))) :
    within s 23 :=
  rewrite23 route70 source70 solution70 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route70 ++ source70) i =
        run track (solution70 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route71 : List Move := [6, 9]
def source71 : List Move := [14, 8, 1, 4, 10, 15, 9, 7, 3, 5, 11, 7, 11, 9, 6, 2, 5, 9, 15, 6, 11, 12, 11]
def solution71 : List Move := [9, 8, 1, 4, 10, 15, 9, 7, 3, 5, 11, 7, 11, 9, 6, 2, 5, 9, 15, 6, 11, 12, 11]
theorem transfer71 (s : State) (h : goal (run s (route71 ++ source71))) :
    within s 23 :=
  rewrite23 route71 source71 solution71 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route71 ++ source71) i =
        run track (solution71 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route72 : List Move := [6, 9]
def source72 : List Move := [14, 7, 14, 0, 7, 9, 0, 2, 4, 15, 9, 15, 12, 10, 5, 2, 7, 1, 5, 10, 0, 13, 8]
def solution72 : List Move := [9, 7, 14, 0, 7, 9, 0, 2, 4, 15, 9, 15, 12, 10, 5, 2, 7, 1, 5, 10, 0, 13, 8]
theorem transfer72 (s : State) (h : goal (run s (route72 ++ source72))) :
    within s 23 :=
  rewrite23 route72 source72 solution72 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route72 ++ source72) i =
        run track (solution72 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route73 : List Move := [6, 9]
def source73 : List Move := [1, 4, 0, 10, 3, 9, 8, 2, 6, 5, 0, 14, 5, 10, 6, 5, 1, 13, 2, 5, 9, 0, 2]
def solution73 : List Move := [6, 4, 0, 10, 3, 9, 8, 2, 6, 5, 0, 14, 5, 10, 6, 5, 1, 13, 2, 5, 9, 0, 2]
theorem transfer73 (s : State) (h : goal (run s (route73 ++ source73))) :
    within s 23 :=
  rewrite23 route73 source73 solution73 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route73 ++ source73) i =
        run track (solution73 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route74 : List Move := [9, 0]
def source74 : List Move := [8, 13, 0, 7, 13, 8, 13, 6, 2, 5, 8, 11, 9, 3, 5, 15, 12, 10, 8, 10, 5, 0, 13]
def solution74 : List Move := [9, 13, 0, 7, 13, 8, 13, 6, 2, 5, 8, 11, 9, 3, 5, 15, 12, 10, 8, 10, 5, 0, 13]
theorem transfer74 (s : State) (h : goal (run s (route74 ++ source74))) :
    within s 23 :=
  rewrite23 route74 source74 solution74 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route74 ++ source74) i =
        run track (solution74 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route75 : List Move := [6, 9]
def source75 : List Move := [6, 14, 7, 11, 6, 0, 12, 13, 2, 12, 0, 13, 12, 15, 14, 2, 4, 0, 7, 12, 7, 4, 7]
def solution75 : List Move := [6, 9, 7, 11, 6, 0, 12, 13, 2, 12, 0, 13, 12, 15, 14, 2, 4, 0, 7, 12, 7, 4, 7]
theorem transfer75 (s : State) (h : goal (run s (route75 ++ source75))) :
    within s 23 :=
  rewrite23 route75 source75 solution75 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route75 ++ source75) i =
        run track (solution75 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route76 : List Move := [1, 11, 0]
def source76 : List Move := [8, 0, 9, 15, 2, 5, 7, 1, 15, 11, 0, 12, 1, 12, 15, 0, 10, 13, 8, 2, 5, 10]
def solution76 : List Move := [1, 11, 0, 9, 15, 2, 5, 7, 1, 15, 11, 0, 12, 1, 12, 15, 0, 10, 13, 8, 2, 5, 10]
theorem transfer76 (s : State) (h : goal (run s (route76 ++ source76))) :
    within s 23 :=
  rewrite23 route76 source76 solution76 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route76 ++ source76) i =
        run track (solution76 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route77 : List Move := [1, 14]
def source77 : List Move := [9, 3, 6, 4, 8, 11, 13, 7, 14, 12, 15, 2, 14, 5, 3, 14, 0, 13, 2, 13, 0, 10, 0]
def solution77 : List Move := [14, 3, 6, 4, 8, 11, 13, 7, 14, 12, 15, 2, 14, 5, 3, 14, 0, 13, 2, 13, 0, 10, 0]
theorem transfer77 (s : State) (h : goal (run s (route77 ++ source77))) :
    within s 23 :=
  rewrite23 route77 source77 solution77 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route77 ++ source77) i =
        run track (solution77 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route78 : List Move := [1, 4]
def source78 : List Move := [12, 15, 4, 8, 15, 5, 8, 10, 14, 7, 5, 7, 6, 2, 9, 10, 15, 13, 9, 2, 8, 1, 0]
def solution78 : List Move := [1, 15, 4, 8, 15, 5, 8, 10, 14, 7, 5, 7, 6, 2, 9, 10, 15, 13, 9, 2, 8, 1, 0]
theorem transfer78 (s : State) (h : goal (run s (route78 ++ source78))) :
    within s 23 :=
  rewrite23 route78 source78 solution78 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route78 ++ source78) i =
        run track (solution78 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route79 : List Move := [1, 0]
def source79 : List Move := [8, 1, 8, 15, 1, 0, 1, 12, 10, 9, 0, 3, 5, 11, 9, 7, 6, 2, 0, 2, 9, 8, 1]
def solution79 : List Move := [9, 8, 15, 1, 0, 1, 12, 10, 9, 0, 3, 5, 11, 9, 7, 6, 2, 0, 2, 9, 8, 1]
theorem transfer79 (s : State) (h : goal (run s (route79 ++ source79))) :
    within s 23 :=
  rewrite23 route79 source79 solution79 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route79 ++ source79) i =
        run track (solution79 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route80 : List Move := [1, 4]
def source80 : List Move := [12, 7, 13, 3, 12, 15, 12, 3, 4, 9, 7, 4, 8, 7, 9, 11, 12, 6, 2, 9, 2, 5, 9]
def solution80 : List Move := [1, 7, 13, 3, 12, 15, 12, 3, 4, 9, 7, 4, 8, 7, 9, 11, 12, 6, 2, 9, 2, 5, 9]
theorem transfer80 (s : State) (h : goal (run s (route80 ++ source80))) :
    within s 23 :=
  rewrite23 route80 source80 solution80 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route80 ++ source80) i =
        run track (solution80 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route81 : List Move := [11, 1, 8, 1]
def source81 : List Move := [9, 13, 9, 2, 9, 5, 3, 15, 6, 8, 2, 1, 13, 4, 10, 12, 9, 6, 11, 12, 14]
def solution81 : List Move := [11, 1, 8, 13, 9, 2, 9, 5, 3, 15, 6, 8, 2, 1, 13, 4, 10, 12, 9, 6, 11, 12, 14]
theorem transfer81 (s : State) (h : goal (run s (route81 ++ source81))) :
    within s 23 :=
  rewrite23 route81 source81 solution81 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route81 ++ source81) i =
        run track (solution81 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route82 : List Move := [11, 0]
def source82 : List Move := [8, 4, 15, 8, 4, 7, 4, 10, 14, 12, 7, 1, 3, 9, 12, 0, 5, 6, 7, 6, 12, 15, 4]
def solution82 : List Move := [11, 4, 8, 15, 4, 7, 4, 10, 14, 12, 7, 1, 3, 9, 12, 0, 5, 6, 7, 6, 12, 15, 4]
theorem transfer82 (s : State) (h : goal (run s (route82 ++ source82))) :
    within s 23 :=
  rewrite23 route82 source82 solution82 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route82 ++ source82) i =
        run track (solution82 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route83 : List Move := [2, 11]
def source83 : List Move := [10, 0, 15, 12, 1, 12, 10, 9, 2, 6, 4, 1, 13, 14, 4, 10, 4, 10, 1, 8, 2, 5, 9]
def solution83 : List Move := [11, 0, 15, 12, 1, 12, 10, 9, 2, 6, 4, 1, 13, 14, 4, 10, 4, 10, 1, 8, 2, 5, 9]
theorem transfer83 (s : State) (h : goal (run s (route83 ++ source83))) :
    within s 23 :=
  rewrite23 route83 source83 solution83 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route83 ++ source83) i =
        run track (solution83 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route84 : List Move := [2, 11]
def source84 : List Move := [10, 8, 2, 15, 8, 3, 15, 14, 13, 0, 3, 0, 5, 6, 12, 14, 8, 11, 12, 6, 15, 4, 7]
def solution84 : List Move := [11, 8, 2, 15, 8, 3, 15, 14, 13, 0, 3, 0, 5, 6, 12, 14, 8, 11, 12, 6, 15, 4, 7]
theorem transfer84 (s : State) (h : goal (run s (route84 ++ source84))) :
    within s 23 :=
  rewrite23 route84 source84 solution84 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route84 ++ source84) i =
        run track (solution84 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route85 : List Move := [2, 11]
def source85 : List Move := [2, 8, 1, 10, 15, 5, 4, 14, 5, 15, 4, 5, 0, 2, 14, 13, 15, 8, 5, 8, 13, 8]
def solution85 : List Move := [10, 11, 8, 1, 10, 15, 5, 4, 14, 5, 15, 4, 5, 0, 2, 14, 13, 15, 8, 5, 8, 13, 8]
theorem transfer85 (s : State) (h : goal (run s (route85 ++ source85))) :
    within s 23 :=
  rewrite23 route85 source85 solution85 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route85 ++ source85) i =
        run track (solution85 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route86 : List Move := [1, 3]
def source86 : List Move := [11, 1, 5, 6, 7, 5, 10, 15, 5, 1, 4, 1, 2, 15, 13, 9, 12, 7, 10, 0, 5, 9, 10]
def solution86 : List Move := [9, 5, 6, 7, 5, 10, 15, 5, 1, 4, 1, 2, 15, 13, 9, 12, 7, 10, 0, 5, 9, 10]
theorem transfer86 (s : State) (h : goal (run s (route86 ++ source86))) :
    within s 23 :=
  rewrite23 route86 source86 solution86 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route86 ++ source86) i =
        run track (solution86 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route87 : List Move := [1, 6]
def source87 : List Move := [9, 0, 12, 13, 14, 13, 11, 4, 14, 13, 0, 10, 1, 3, 6, 8, 7, 4, 7, 12, 6, 3, 4]
def solution87 : List Move := [6, 0, 12, 13, 14, 13, 11, 4, 14, 13, 0, 10, 1, 3, 6, 8, 7, 4, 7, 12, 6, 3, 4]
theorem transfer87 (s : State) (h : goal (run s (route87 ++ source87))) :
    within s 23 :=
  rewrite23 route87 source87 solution87 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route87 ++ source87) i =
        run track (solution87 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route88 : List Move := [1, 3]
def source88 : List Move := [11, 14, 11, 4, 11, 6, 5, 8, 2, 15, 4, 3, 14, 1, 12, 9, 11, 2, 13, 9, 10]
def solution88 : List Move := [1, 14, 11, 4, 11, 6, 5, 8, 2, 15, 4, 3, 14, 1, 12, 9, 11, 2, 13, 9, 10]
theorem transfer88 (s : State) (h : goal (run s (route88 ++ source88))) :
    within s 23 :=
  rewrite23 route88 source88 solution88 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route88 ++ source88) i =
        run track (solution88 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route89 : List Move := [1, 3]
def source89 : List Move := [11, 5, 2, 4, 7, 2, 9, 15, 2, 5, 3, 5, 1, 15, 10, 13, 11, 7, 9, 0, 2, 13, 9]
def solution89 : List Move := [1, 5, 2, 4, 7, 2, 9, 15, 2, 5, 3, 5, 1, 15, 10, 13, 11, 7, 9, 0, 2, 13, 9]
theorem transfer89 (s : State) (h : goal (run s (route89 ++ source89))) :
    within s 23 :=
  rewrite23 route89 source89 solution89 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route89 ++ source89) i =
        run track (solution89 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route90 : List Move := [1, 6]
def source90 : List Move := [1, 7, 8, 2, 12, 11, 2, 1, 4, 0, 14, 2, 1, 15, 11, 5, 0, 2, 5, 0, 5, 8]
def solution90 : List Move := [6, 9, 7, 8, 2, 12, 11, 2, 1, 4, 0, 14, 2, 1, 15, 11, 5, 0, 2, 5, 0, 5, 8]
theorem transfer90 (s : State) (h : goal (run s (route90 ++ source90))) :
    within s 23 :=
  rewrite23 route90 source90 solution90 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route90 ++ source90) i =
        run track (solution90 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route91 : List Move := [1, 3]
def source91 : List Move := [3, 11, 13, 2, 14, 11, 12, 3, 8, 12, 9, 8, 4, 14, 11, 1, 4, 8, 2, 9, 0, 5, 9]
def solution91 : List Move := [1, 3, 13, 2, 14, 11, 12, 3, 8, 12, 9, 8, 4, 14, 11, 1, 4, 8, 2, 9, 0, 5, 9]
theorem transfer91 (s : State) (h : goal (run s (route91 ++ source91))) :
    within s 23 :=
  rewrite23 route91 source91 solution91 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route91 ++ source91) i =
        run track (solution91 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route92 : List Move := [1, 3]
def source92 : List Move := [3, 12, 6, 12, 3, 1, 8, 5, 15, 6, 4, 11, 2, 14, 10, 12, 5, 9, 10, 13]
def solution92 : List Move := [1, 11, 12, 6, 12, 3, 1, 8, 5, 15, 6, 4, 11, 2, 14, 10, 12, 5, 9, 10, 13]
theorem transfer92 (s : State) (h : goal (run s (route92 ++ source92))) :
    within s 23 :=
  rewrite23 route92 source92 solution92 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route92 ++ source92) i =
        run track (solution92 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route93 : List Move := [1, 6]
def source93 : List Move := [1, 7, 0, 10, 4, 7, 10, 7, 10, 5, 6, 7, 8, 10, 6, 9, 8, 1, 13, 8, 10, 5]
def solution93 : List Move := [6, 9, 0, 7, 10, 4, 7, 10, 7, 10, 5, 6, 7, 8, 10, 6, 9, 8, 1, 13, 8, 10, 5]
theorem transfer93 (s : State) (h : goal (run s (route93 ++ source93))) :
    within s 23 :=
  rewrite23 route93 source93 solution93 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route93 ++ source93) i =
        run track (solution93 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route94 : List Move := [1, 6]
def source94 : List Move := [1, 6, 15, 11, 8, 4, 8, 10, 7, 3, 15, 11, 1, 2, 4, 9, 5, 4, 3, 6, 12, 15, 12]
def solution94 : List Move := [9, 14, 15, 11, 8, 4, 8, 10, 7, 3, 15, 11, 1, 2, 4, 9, 5, 4, 3, 6, 12, 15, 12]
theorem transfer94 (s : State) (h : goal (run s (route94 ++ source94))) :
    within s 23 :=
  rewrite23 route94 source94 solution94 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route94 ++ source94) i =
        run track (solution94 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route95 : List Move := [1, 4]
def source95 : List Move := [4, 12, 11, 9, 5, 11, 15, 14, 4, 8, 3, 2, 13, 0, 5, 3, 8, 11, 14, 15, 11, 14, 4]
def solution95 : List Move := [1, 4, 11, 9, 5, 11, 15, 14, 4, 8, 3, 2, 13, 0, 5, 3, 8, 11, 14, 15, 11, 14, 4]
theorem transfer95 (s : State) (h : goal (run s (route95 ++ source95))) :
    within s 23 :=
  rewrite23 route95 source95 solution95 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route95 ++ source95) i =
        run track (solution95 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route96 : List Move := [1, 4]
def source96 : List Move := [4, 2, 13, 6, 4, 3, 12, 0, 3, 1, 0, 11, 6, 4, 9, 11, 0, 13, 1, 8, 10, 1]
def solution96 : List Move := [1, 12, 2, 13, 6, 4, 3, 12, 0, 3, 1, 0, 11, 6, 4, 9, 11, 0, 13, 1, 8, 10, 1]
theorem transfer96 (s : State) (h : goal (run s (route96 ++ source96))) :
    within s 23 :=
  rewrite23 route96 source96 solution96 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route96 ++ source96) i =
        run track (solution96 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route97 : List Move := [1, 14]
def source97 : List Move := [9, 12, 14, 5, 3, 13, 11, 5, 8, 3, 14, 13, 11, 14, 7, 14, 5, 2, 9, 5, 1, 13, 8]
def solution97 : List Move := [14, 12, 14, 5, 3, 13, 11, 5, 8, 3, 14, 13, 11, 14, 7, 14, 5, 2, 9, 5, 1, 13, 8]
theorem transfer97 (s : State) (h : goal (run s (route97 ++ source97))) :
    within s 23 :=
  rewrite23 route97 source97 solution97 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route97 ++ source97) i =
        run track (solution97 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route98 : List Move := [1, 3]
def source98 : List Move := [11, 9, 10, 14, 15, 10, 5, 7, 10, 9, 11, 9, 13, 7, 2, 1, 3, 15, 5, 8, 10, 1, 5]
def solution98 : List Move := [10, 14, 15, 10, 5, 7, 10, 9, 11, 9, 13, 7, 2, 1, 3, 15, 5, 8, 10, 1, 5]
theorem transfer98 (s : State) (h : goal (run s (route98 ++ source98))) :
    within s 23 :=
  rewrite23 route98 source98 solution98 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route98 ++ source98) i =
        run track (solution98 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route99 : List Move := [1, 6]
def source99 : List Move := [6, 9, 15, 8, 5, 11, 15, 5, 15, 5, 10, 14, 15, 0, 5, 14, 1, 0, 9, 2, 0, 5, 10]
def solution99 : List Move := [14, 8, 15, 5, 11, 15, 5, 15, 5, 10, 14, 15, 0, 5, 14, 1, 0, 9, 2, 0, 5, 10]
theorem transfer99 (s : State) (h : goal (run s (route99 ++ source99))) :
    within s 23 :=
  rewrite23 route99 source99 solution99 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route99 ++ source99) i =
        run track (solution99 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route100 : List Move := [1, 3]
def source100 : List Move := [3, 3, 4, 3, 14, 3, 12, 9, 0, 10, 7, 14, 11, 4, 13, 6, 5, 3, 10, 1, 5, 2]
def solution100 : List Move := [1, 4, 3, 14, 3, 12, 9, 0, 10, 7, 14, 11, 4, 13, 6, 5, 3, 10, 1, 5, 2]
theorem transfer100 (s : State) (h : goal (run s (route100 ++ source100))) :
    within s 23 :=
  rewrite23 route100 source100 solution100 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route100 ++ source100) i =
        run track (solution100 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route101 : List Move := [1, 6]
def source101 : List Move := [9, 7, 4, 0, 11, 0, 5, 15, 12, 7, 4, 9, 13, 11, 1, 10, 11, 12, 14, 3, 7, 3]
def solution101 : List Move := [6, 7, 4, 0, 11, 0, 5, 15, 12, 7, 4, 9, 13, 11, 1, 10, 11, 12, 14, 3, 7, 3]
theorem transfer101 (s : State) (h : goal (run s (route101 ++ source101))) :
    within s 23 :=
  rewrite23 route101 source101 solution101 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route101 ++ source101) i =
        run track (solution101 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route102 : List Move := [1, 6]
def source102 : List Move := [6, 9, 15, 0, 13, 3, 4, 13, 9, 11, 8, 6, 13, 9, 7, 4, 10, 8, 13, 10, 8, 10, 0]
def solution102 : List Move := [14, 0, 15, 13, 3, 4, 13, 9, 11, 8, 6, 13, 9, 7, 4, 10, 8, 13, 10, 8, 10, 0]
theorem transfer102 (s : State) (h : goal (run s (route102 ++ source102))) :
    within s 23 :=
  rewrite23 route102 source102 solution102 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route102 ++ source102) i =
        run track (solution102 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route103 : List Move := [1, 3]
def source103 : List Move := [10, 11, 13, 11, 15, 13, 1, 7, 13, 10, 12, 10, 9, 7, 5, 2, 4, 15, 1, 8, 13, 2, 1]
def solution103 : List Move := [1, 10, 13, 11, 15, 13, 1, 7, 13, 10, 12, 10, 9, 7, 5, 2, 4, 15, 1, 8, 13, 2, 1]
theorem transfer103 (s : State) (h : goal (run s (route103 ++ source103))) :
    within s 23 :=
  rewrite23 route103 source103 solution103 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route103 ++ source103) i =
        run track (solution103 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route104 : List Move := [1, 3]
def source104 : List Move := [3, 4, 1, 10, 4, 7, 6, 11, 0, 12, 13, 2, 8, 10, 12, 0, 4, 6, 7, 4, 6, 11]
def solution104 : List Move := [1, 11, 4, 1, 10, 4, 7, 6, 11, 0, 12, 13, 2, 8, 10, 12, 0, 4, 6, 7, 4, 6, 11]
theorem transfer104 (s : State) (h : goal (run s (route104 ++ source104))) :
    within s 23 :=
  rewrite23 route104 source104 solution104 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route104 ++ source104) i =
        run track (solution104 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route105 : List Move := [1, 6]
def source105 : List Move := [9, 0, 4, 8, 14, 7, 3, 12, 14, 5, 15, 9, 5, 2, 1, 3, 12, 6, 15, 11, 12, 7, 14]
def solution105 : List Move := [6, 0, 4, 8, 14, 7, 3, 12, 14, 5, 15, 9, 5, 2, 1, 3, 12, 6, 15, 11, 12, 7, 14]
theorem transfer105 (s : State) (h : goal (run s (route105 ++ source105))) :
    within s 23 :=
  rewrite23 route105 source105 solution105 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route105 ++ source105) i =
        run track (solution105 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route106 : List Move := [1, 14]
def source106 : List Move := [9, 12, 10, 5, 8, 5, 2, 8, 3, 12, 3, 12, 11, 12, 7, 0, 9, 13, 0, 2, 13, 0, 1]
def solution106 : List Move := [14, 12, 10, 5, 8, 5, 2, 8, 3, 12, 3, 12, 11, 12, 7, 0, 9, 13, 0, 2, 13, 0, 1]
theorem transfer106 (s : State) (h : goal (run s (route106 ++ source106))) :
    within s 23 :=
  rewrite23 route106 source106 solution106 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route106 ++ source106) i =
        run track (solution106 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route107 : List Move := [1, 3]
def source107 : List Move := [3, 3, 6, 4, 11, 4, 14, 10, 0, 13, 7, 11, 12, 6, 9, 3, 1, 4, 13, 2, 1, 5]
def solution107 : List Move := [1, 6, 4, 11, 4, 14, 10, 0, 13, 7, 11, 12, 6, 9, 3, 1, 4, 13, 2, 1, 5]
theorem transfer107 (s : State) (h : goal (run s (route107 ++ source107))) :
    within s 23 :=
  rewrite23 route107 source107 solution107 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route107 ++ source107) i =
        run track (solution107 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route108 : List Move := [5, 0]
def source108 : List Move := [8, 4, 15, 8, 4, 7, 4, 10, 14, 12, 7, 1, 3, 9, 12, 0, 5, 6, 7, 6, 12, 15, 4]
def solution108 : List Move := [4, 5, 8, 15, 4, 7, 4, 10, 14, 12, 7, 1, 3, 9, 12, 0, 5, 6, 7, 6, 12, 15, 4]
theorem transfer108 (s : State) (h : goal (run s (route108 ++ source108))) :
    within s 23 :=
  rewrite23 route108 source108 solution108 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route108 ++ source108) i =
        run track (solution108 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route109 : List Move := [5, 2]
def source109 : List Move := [10, 0, 11, 1, 10, 8, 10, 1, 2, 12, 0, 2, 15, 0, 12, 9, 10, 5, 6, 12, 6, 3, 12]
def solution109 : List Move := [5, 0, 11, 1, 10, 8, 10, 1, 2, 12, 0, 2, 15, 0, 12, 9, 10, 5, 6, 12, 6, 3, 12]
theorem transfer109 (s : State) (h : goal (run s (route109 ++ source109))) :
    within s 23 :=
  rewrite23 route109 source109 solution109 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route109 ++ source109) i =
        run track (solution109 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route110 : List Move := [5, 9, 0]
def source110 : List Move := [8, 7, 12, 8, 6, 3, 0, 4, 8, 9, 7, 10, 4, 10, 8, 7, 14, 11, 15, 6, 3, 14]
def solution110 : List Move := [5, 9, 7, 12, 8, 6, 3, 0, 4, 8, 9, 7, 10, 4, 10, 8, 7, 14, 11, 15, 6, 3, 14]
theorem transfer110 (s : State) (h : goal (run s (route110 ++ source110))) :
    within s 23 :=
  rewrite23 route110 source110 solution110 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route110 ++ source110) i =
        run track (solution110 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route111 : List Move := [1, 13, 0]
def source111 : List Move := [8, 7, 11, 8, 4, 6, 0, 3, 8, 13, 7, 9, 3, 9, 8, 7, 12, 14, 15, 4, 6, 12]
def solution111 : List Move := [1, 13, 7, 11, 8, 4, 6, 0, 3, 8, 13, 7, 9, 3, 9, 8, 7, 12, 14, 15, 4, 6, 12]
theorem transfer111 (s : State) (h : goal (run s (route111 ++ source111))) :
    within s 23 :=
  rewrite23 route111 source111 solution111 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route111 ++ source111) i =
        run track (solution111 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route112 : List Move := [1, 0]
def source112 : List Move := [8, 3, 15, 8, 3, 7, 3, 9, 12, 11, 7, 5, 6, 13, 11, 0, 2, 4, 7, 4, 11, 15, 3]
def solution112 : List Move := [1, 3, 8, 15, 3, 7, 3, 9, 12, 11, 7, 5, 6, 13, 11, 0, 2, 4, 7, 4, 11, 15, 3]
theorem transfer112 (s : State) (h : goal (run s (route112 ++ source112))) :
    within s 23 :=
  rewrite23 route112 source112 solution112 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route112 ++ source112) i =
        run track (solution112 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route113 : List Move := [1, 5, 0, 1]
def source113 : List Move := [1, 1, 2, 1, 13, 1, 10, 12, 7, 14, 0, 13, 9, 2, 11, 5, 3, 1, 14, 4, 3, 6]
def solution113 : List Move := [1, 5, 0, 2, 1, 13, 1, 10, 12, 7, 14, 0, 13, 9, 2, 11, 5, 3, 1, 14, 4, 3, 6]
theorem transfer113 (s : State) (h : goal (run s (route113 ++ source113))) :
    within s 23 :=
  rewrite23 route113 source113 solution113 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route113 ++ source113) i =
        run track (solution113 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route114 : List Move := [13, 2]
def source114 : List Move := [10, 0, 11, 1, 10, 8, 10, 1, 2, 12, 0, 2, 15, 0, 12, 9, 10, 5, 6, 12, 6, 3, 12]
def solution114 : List Move := [13, 0, 11, 1, 10, 8, 10, 1, 2, 12, 0, 2, 15, 0, 12, 9, 10, 5, 6, 12, 6, 3, 12]
theorem transfer114 (s : State) (h : goal (run s (route114 ++ source114))) :
    within s 23 :=
  rewrite23 route114 source114 solution114 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route114 ++ source114) i =
        run track (solution114 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route115 : List Move := [13, 9, 0]
def source115 : List Move := [8, 7, 12, 8, 6, 3, 0, 4, 8, 9, 7, 10, 4, 10, 8, 7, 14, 11, 15, 6, 3, 14]
def solution115 : List Move := [13, 9, 7, 12, 8, 6, 3, 0, 4, 8, 9, 7, 10, 4, 10, 8, 7, 14, 11, 15, 6, 3, 14]
theorem transfer115 (s : State) (h : goal (run s (route115 ++ source115))) :
    within s 23 :=
  rewrite23 route115 source115 solution115 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route115 ++ source115) i =
        run track (solution115 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route116 : List Move := [5, 6]
def source116 : List Move := [14, 15, 1, 11, 6, 7, 6, 11, 14, 5, 15, 14, 0, 15, 5, 3, 6, 12, 10, 5, 10, 9, 5]
def solution116 : List Move := [5, 15, 1, 11, 6, 7, 6, 11, 14, 5, 15, 14, 0, 15, 5, 3, 6, 12, 10, 5, 10, 9, 5]
theorem transfer116 (s : State) (h : goal (run s (route116 ++ source116))) :
    within s 23 :=
  rewrite23 route116 source116 solution116 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route116 ++ source116) i =
        run track (solution116 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route117 : List Move := [5, 6]
def source117 : List Move := [14, 7, 14, 0, 7, 9, 0, 2, 4, 15, 9, 15, 12, 10, 5, 2, 7, 1, 5, 10, 0, 13, 8]
def solution117 : List Move := [5, 7, 14, 0, 7, 9, 0, 2, 4, 15, 9, 15, 12, 10, 5, 2, 7, 1, 5, 10, 0, 13, 8]
theorem transfer117 (s : State) (h : goal (run s (route117 ++ source117))) :
    within s 23 :=
  rewrite23 route117 source117 solution117 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route117 ++ source117) i =
        run track (solution117 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route118 : List Move := [5, 0]
def source118 : List Move := [8, 13, 0, 7, 13, 8, 13, 6, 2, 5, 8, 11, 9, 3, 5, 15, 12, 10, 8, 10, 5, 0, 13]
def solution118 : List Move := [0, 7, 13, 8, 13, 6, 2, 5, 8, 11, 9, 3, 5, 15, 12, 10, 8, 10, 5, 0, 13]
theorem transfer118 (s : State) (h : goal (run s (route118 ++ source118))) :
    within s 23 :=
  rewrite23 route118 source118 solution118 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route118 ++ source118) i =
        run track (solution118 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route119 : List Move := [5, 3, 0]
def source119 : List Move := [8, 8, 5, 7, 10, 9, 15, 13, 7, 3, 8, 6, 13, 6, 7, 8, 2, 1, 0, 10, 9, 2]
def solution119 : List Move := [5, 3, 8, 5, 7, 10, 9, 15, 13, 7, 3, 8, 6, 13, 6, 7, 8, 2, 1, 0, 10, 9, 2]
theorem transfer119 (s : State) (h : goal (run s (route119 ++ source119))) :
    within s 23 :=
  rewrite23 route119 source119 solution119 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route119 ++ source119) i =
        run track (solution119 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route120 : List Move := [0, 15]
def source120 : List Move := [15, 0, 11, 15, 1, 3, 13, 11, 5, 7, 2, 12, 9, 5, 15, 9, 11, 8, 2, 1, 0, 1, 13]
def solution120 : List Move := [7, 8, 11, 15, 1, 3, 13, 11, 5, 7, 2, 12, 9, 5, 15, 9, 11, 8, 2, 1, 0, 1, 13]
theorem transfer120 (s : State) (h : goal (run s (route120 ++ source120))) :
    within s 23 :=
  rewrite23 route120 source120 solution120 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route120 ++ source120) i =
        run track (solution120 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route121 : List Move := [15, 13, 0]
def source121 : List Move := [8, 7, 11, 8, 4, 6, 0, 3, 8, 13, 7, 9, 3, 9, 8, 7, 12, 14, 15, 4, 6, 12]
def solution121 : List Move := [15, 13, 7, 11, 8, 4, 6, 0, 3, 8, 13, 7, 9, 3, 9, 8, 7, 12, 14, 15, 4, 6, 12]
theorem transfer121 (s : State) (h : goal (run s (route121 ++ source121))) :
    within s 23 :=
  rewrite23 route121 source121 solution121 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route121 ++ source121) i =
        run track (solution121 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route122 : List Move := [0, 15]
def source122 : List Move := [0, 1, 15, 8, 6, 15, 12, 10, 0, 6, 0, 2, 4, 11, 12, 8, 14, 11, 4, 15, 3, 7]
def solution122 : List Move := [8, 15, 1, 15, 8, 6, 15, 12, 10, 0, 6, 0, 2, 4, 11, 12, 8, 14, 11, 4, 15, 3, 7]
theorem transfer122 (s : State) (h : goal (run s (route122 ++ source122))) :
    within s 23 :=
  rewrite23 route122 source122 solution122 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route122 ++ source122) i =
        run track (solution122 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route123 : List Move := [15, 1]
def source123 : List Move := [9, 0, 15, 11, 5, 11, 9, 13, 1, 4, 3, 5, 10, 12, 3, 9, 3, 9, 5, 8, 1, 2, 13]
def solution123 : List Move := [0, 7, 11, 5, 11, 9, 13, 1, 4, 3, 5, 10, 12, 3, 9, 3, 9, 5, 8, 1, 2, 13]
theorem transfer123 (s : State) (h : goal (run s (route123 ++ source123))) :
    within s 23 :=
  rewrite23 route123 source123 solution123 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route123 ++ source123) i =
        run track (solution123 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route124 : List Move := [15, 5, 0, 1]
def source124 : List Move := [1, 1, 2, 1, 13, 1, 10, 12, 7, 14, 0, 13, 9, 2, 11, 5, 3, 1, 14, 4, 3, 6]
def solution124 : List Move := [15, 5, 0, 2, 1, 13, 1, 10, 12, 7, 14, 0, 13, 9, 2, 11, 5, 3, 1, 14, 4, 3, 6]
theorem transfer124 (s : State) (h : goal (run s (route124 ++ source124))) :
    within s 23 :=
  rewrite23 route124 source124 solution124 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route124 ++ source124) i =
        run track (solution124 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route125 : List Move := [15, 5, 0]
def source125 : List Move := [8, 15, 6, 0, 12, 11, 8, 14, 0, 5, 15, 2, 14, 2, 0, 15, 4, 3, 7, 12, 11, 4]
def solution125 : List Move := [15, 5, 15, 6, 0, 12, 11, 8, 14, 0, 5, 15, 2, 14, 2, 0, 15, 4, 3, 7, 12, 11, 4]
theorem transfer125 (s : State) (h : goal (run s (route125 ++ source125))) :
    within s 23 :=
  rewrite23 route125 source125 solution125 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route125 ++ source125) i =
        run track (solution125 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route126 : List Move := [15, 13, 8, 1]
def source126 : List Move := [1, 10, 5, 10, 1, 4, 15, 3, 8, 5, 2, 9, 6, 13, 14, 10, 3, 12, 14, 11]
def solution126 : List Move := [15, 13, 8, 9, 10, 5, 10, 1, 4, 15, 3, 8, 5, 2, 9, 6, 13, 14, 10, 3, 12, 14, 11]
theorem transfer126 (s : State) (h : goal (run s (route126 ++ source126))) :
    within s 23 :=
  rewrite23 route126 source126 solution126 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route126 ++ source126) i =
        run track (solution126 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route127 : List Move := [0, 15]
def source127 : List Move := [0, 8, 10, 7, 0, 11, 7, 4, 1, 8, 11, 8, 9, 12, 6, 4, 0, 3, 6, 12, 7, 14, 15]
def solution127 : List Move := [0, 15, 10, 7, 0, 11, 7, 4, 1, 8, 11, 8, 9, 12, 6, 4, 0, 3, 6, 12, 7, 14, 15]
theorem transfer127 (s : State) (h : goal (run s (route127 ++ source127))) :
    within s 23 :=
  rewrite23 route127 source127 solution127 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route127 ++ source127) i =
        run track (solution127 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route128 : List Move := [15, 10]
def source128 : List Move := [2, 8, 7, 6, 13, 6, 2, 5, 10, 12, 14, 13, 1, 4, 14, 2, 14, 2, 13, 0, 10, 9, 5]
def solution128 : List Move := [8, 6, 13, 6, 2, 5, 10, 12, 14, 13, 1, 4, 14, 2, 14, 2, 13, 0, 10, 9, 5]
theorem transfer128 (s : State) (h : goal (run s (route128 ++ source128))) :
    within s 23 :=
  rewrite23 route128 source128 solution128 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route128 ++ source128) i =
        run track (solution128 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route129 : List Move := [0, 15]
def source129 : List Move := [7, 6, 7, 10, 14, 5, 6, 13, 15, 9, 4, 2, 13, 7, 2, 6, 0, 9, 10, 8, 10, 5]
def solution129 : List Move := [0, 6, 7, 10, 14, 5, 6, 13, 15, 9, 4, 2, 13, 7, 2, 6, 0, 9, 10, 8, 10, 5]
theorem transfer129 (s : State) (h : goal (run s (route129 ++ source129))) :
    within s 23 :=
  rewrite23 route129 source129 solution129 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route129 ++ source129) i =
        run track (solution129 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route130 : List Move := [7, 4]
def source130 : List Move := [12, 7, 8, 9, 3, 9, 12, 11, 4, 2, 1, 3, 14, 10, 1, 12, 1, 12, 3, 15, 4, 6, 11]
def solution130 : List Move := [8, 15, 9, 3, 9, 12, 11, 4, 2, 1, 3, 14, 10, 1, 12, 1, 12, 3, 15, 4, 6, 11]
theorem transfer130 (s : State) (h : goal (run s (route130 ++ source130))) :
    within s 23 :=
  rewrite23 route130 source130 solution130 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route130 ++ source130) i =
        run track (solution130 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route131 : List Move := [7, 4]
def source131 : List Move := [12, 7, 13, 3, 12, 15, 12, 3, 4, 9, 7, 4, 8, 7, 9, 11, 12, 6, 2, 9, 2, 5, 9]
def solution131 : List Move := [15, 13, 3, 12, 15, 12, 3, 4, 9, 7, 4, 8, 7, 9, 11, 12, 6, 2, 9, 2, 5, 9]
theorem transfer131 (s : State) (h : goal (run s (route131 ++ source131))) :
    within s 23 :=
  rewrite23 route131 source131 solution131 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route131 ++ source131) i =
        run track (solution131 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route132 : List Move := [7, 6]
def source132 : List Move := [14, 15, 1, 11, 6, 7, 6, 11, 14, 5, 15, 14, 0, 15, 5, 3, 6, 12, 10, 5, 10, 9, 5]
def solution132 : List Move := [1, 11, 6, 7, 6, 11, 14, 5, 15, 14, 0, 15, 5, 3, 6, 12, 10, 5, 10, 9, 5]
theorem transfer132 (s : State) (h : goal (run s (route132 ++ source132))) :
    within s 23 :=
  rewrite23 route132 source132 solution132 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route132 ++ source132) i =
        run track (solution132 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route133 : List Move := [7, 14]
def source133 : List Move := [6, 15, 0, 5, 11, 5, 6, 3, 14, 10, 13, 11, 4, 2, 13, 6, 13, 6, 11, 7, 14, 12, 3]
def solution133 : List Move := [0, 5, 11, 5, 6, 3, 14, 10, 13, 11, 4, 2, 13, 6, 13, 6, 11, 7, 14, 12, 3]
theorem transfer133 (s : State) (h : goal (run s (route133 ++ source133))) :
    within s 23 :=
  rewrite23 route133 source133 solution133 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route133 ++ source133) i =
        run track (solution133 ++ []) i := by
      decide +kernel
    exact h) (by decide)

def route134 : List Move := [5, 9, 8, 1]
def source134 : List Move := [9, 10, 13, 1, 13, 2, 6, 15, 4, 8, 1, 5, 10, 3, 9, 11, 13, 4, 14, 11, 12]
def solution134 : List Move := [5, 9, 8, 10, 13, 1, 13, 2, 6, 15, 4, 8, 1, 5, 10, 3, 9, 11, 13, 4, 14, 11, 12]
theorem transfer134 (s : State) (h : goal (run s (route134 ++ source134))) :
    within s 23 :=
  rewrite23 route134 source134 solution134 [] h (by
    apply funext
    have h : ∀ i : Site, run track (route134 ++ source134) i =
        run track (solution134 ++ []) i := by
      decide +kernel
    exact h) (by decide)

#print axioms transfer0
end Fto.PooledActions
