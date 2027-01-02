import Fto.Lower.EdgeLadder
namespace Fto.Lower.EdgeLadder
set_option maxHeartbeats 6000000
set_option maxRecDepth 4096
theorem stage10 : Bank 1 [9, 8, 7, 6, 5, 4, 3, 2, 1, 0] := one _

def paths9 (i : Fin 3) : List Move := (#[[14, 4, 0, 12, 6], [13, 8, 4, 3, 0, 11, 12, 0, 5], []] : Array (List Move))[i.val]!
def target9 (i : Fin 3) : Fin 12 := (#[11, 10, 9] : Array (Fin 12))[i.val]!
theorem stage9 : Bank 3 [8, 7, 6, 5, 4, 3, 2, 1, 0] := by
  exact extend (probe:=9) paths9 target9 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage10

def paths8 (i : Fin 4) : List Move := (#[[14, 4, 0, 12, 6], [2, 6, 4, 0, 12, 14, 10], [14, 10, 12, 0, 4, 2, 6], [2, 6, 0, 6, 0, 14, 8, 14, 10]] : Array (List Move))[i.val]!
def target8 (i : Fin 4) : Fin 12 := (#[8, 9, 11, 10] : Array (Fin 12))[i.val]!
theorem stage8 : Bank 12 [7, 6, 5, 4, 3, 2, 1, 0] := by
  exact extend (probe:=8) paths8 target8 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage9

def paths7 (i : Fin 5) : List Move := (#[[14, 4, 0, 12, 6], [14, 9, 4, 0, 12, 1, 6], [14, 11, 4, 0, 12, 3, 6], [4, 0, 11, 0, 3, 8, 12], [11, 2, 6, 4, 0, 12, 14, 10, 3]] : Array (List Move))[i.val]!
def target7 (i : Fin 5) : Fin 12 := (#[7, 11, 10, 9, 8] : Array (Fin 12))[i.val]!
theorem stage7 : Bank 60 [6, 5, 4, 3, 2, 1, 0] := by
  exact extend (probe:=7) paths7 target7 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage8

def paths6 (i : Fin 6) : List Move := (#[[14, 4, 0, 12, 6], [13, 14, 4, 0, 12, 6, 5], [8, 5, 4, 3, 0, 11, 12, 13, 0], [14, 5, 4, 3, 0, 11, 12, 13, 6], [13, 14, 9, 4, 0, 12, 1, 6, 5], [13, 14, 10, 12, 0, 4, 2, 6, 5]] : Array (List Move))[i.val]!
def target6 (i : Fin 6) : Fin 12 := (#[6, 9, 11, 10, 7, 8] : Array (Fin 12))[i.val]!
theorem stage6 : Bank 360 [5, 4, 3, 2, 1, 0] := by
  exact extend (probe:=6) paths6 target6 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage7

def paths5 (i : Fin 7) : List Move := (#[[14, 4, 0, 12, 6], [4, 0, 3, 0, 11, 8, 12], [8, 4, 3, 0, 11, 12, 0], [14, 4, 3, 0, 11, 12, 6], [0, 3, 0, 3, 0, 11, 8, 11, 8], [10, 12, 0, 3, 0, 11, 8, 4, 2], [5, 14, 8, 3, 0, 11, 0, 6, 13]] : Array (List Move))[i.val]!
def target5 (i : Fin 7) : Fin 12 := (#[5, 9, 11, 10, 7, 8, 6] : Array (Fin 12))[i.val]!
theorem stage5 : Bank 2520 [4, 3, 2, 1, 0] := by
  exact extend (probe:=5) paths5 target5 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage6

def paths4 (i : Fin 8) : List Move := (#[[14, 4, 0, 12, 6], [14, 1, 4, 0, 12, 9, 6], [8, 1, 4, 3, 0, 11, 12, 9, 0], [4, 8, 1, 4, 0, 12, 9, 0, 12], [8, 11, 1, 4, 0, 12, 9, 3, 0], [14, 9, 11, 4, 0, 12, 3, 1, 6], [8, 5, 1, 4, 3, 0, 11, 12, 9, 13, 0], [10, 12, 8, 1, 4, 0, 12, 9, 0, 4, 2]] : Array (List Move))[i.val]!
def target4 (i : Fin 8) : Fin 12 := (#[4, 11, 5, 9, 7, 10, 6, 8] : Array (Fin 12))[i.val]!
theorem stage4 : Bank 20160 [3, 2, 1, 0] := by
  exact extend (probe:=4) paths4 target4 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage5

def paths3 (i : Fin 9) : List Move := (#[[14, 0, 6], [14, 3, 0, 11, 6], [14, 4, 0, 12, 6], [14, 11, 0, 3, 6], [0, 4, 3, 0, 11, 12, 8], [14, 5, 3, 0, 11, 13, 6], [13, 14, 3, 0, 11, 6, 5], [14, 9, 11, 0, 3, 1, 6], [14, 7, 5, 3, 0, 11, 13, 15, 6]] : Array (List Move))[i.val]!
def target3 (i : Fin 9) : Fin 12 := (#[11, 5, 3, 7, 9, 6, 10, 4, 8] : Array (Fin 12))[i.val]!
theorem stage3 : Bank 181440 [2, 1, 0] := by
  exact extend (probe:=3) paths3 target3 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage4

def paths2 (i : Fin 10) : List Move := (#[[6, 0, 14], [14, 0, 6], [6, 4, 0, 12, 14], [0, 6, 3, 0, 11, 14, 8], [6, 8, 3, 0, 11, 0, 14], [14, 13, 3, 0, 11, 5, 6], [6, 1, 4, 0, 12, 9, 14], [9, 6, 4, 0, 12, 14, 1], [6, 10, 12, 0, 4, 2, 14], [6, 8, 5, 3, 0, 11, 13, 0, 14]] : Array (List Move))[i.val]!
def target2 (i : Fin 10) : Fin 12 := (#[3, 2, 9, 11, 5, 10, 4, 7, 8, 6] : Array (Fin 12))[i.val]!
theorem stage2 : Bank 1814400 [1, 0] := by
  exact extend (probe:=2) paths2 target2 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage3

def paths1 (i : Fin 11) : List Move := (#[[0], [4, 0, 12], [6, 0, 14], [8, 3, 0, 11, 0], [1, 4, 0, 12, 9], [9, 4, 0, 12, 1], [0, 6, 0, 14, 8], [10, 12, 0, 4, 2], [0, 14, 0, 6, 8], [8, 5, 3, 0, 11, 13, 0], [11, 8, 3, 0, 11, 0, 3]] : Array (List Move))[i.val]!
def target1 (i : Fin 11) : Fin 12 := (#[3, 9, 1, 5, 4, 7, 2, 8, 10, 6, 11] : Array (Fin 12))[i.val]!
theorem stage1 : Bank 19958400 [0] := by
  exact extend (probe:=1) paths1 target1 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage2

def paths0 (i : Fin 12) : List Move := (#[[0], [12, 0, 4], [12, 3, 0, 11, 4], [10, 6, 0, 14, 2], [12, 11, 0, 3, 4], [0, 12, 0, 4, 8], [12, 5, 3, 0, 11, 13, 4], [13, 12, 3, 0, 11, 4, 5], [10, 6, 4, 0, 12, 14, 2], [12, 8, 6, 0, 14, 0, 4], [10, 12, 6, 0, 14, 4, 2], [12, 9, 11, 0, 3, 1, 4]] : Array (List Move))[i.val]!
def target0 (i : Fin 12) : Fin 12 := (#[0, 11, 5, 3, 7, 1, 6, 10, 9, 2, 8, 4] : Array (Fin 12))[i.val]!
theorem stage0 : Bank 239500800 [] := by
  exact extend (probe:=0) paths0 target0 (by decide +kernel)
    (by decide +kernel) (by decide +kernel) stage1

#print axioms stage0
end Fto.Lower.EdgeLadder
