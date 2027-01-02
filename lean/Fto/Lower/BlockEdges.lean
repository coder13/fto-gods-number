import Fto.Lower.BlockLadderData
import Fto.Lower.RegionMass

namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalEdges GlobalCheckerBBridge Fto.LocalMoveRelations
open Fto.Algebra (Shift)
open RotationPopulation NativeRotation

def part (i : Fin 12) := (#[1,3,3,1,2,0,2,0,2,1,3,0] : Array Nat)[i.val]!
def atEdge (j : Site) := Fin.ofNat 12 (j.val-24)
def dest (w : List Shift) (i : Fin 12) := atEdge (address (w.map bMove) (site i))

theorem dest_spec (w : List Shift) (i : Fin 12) :
    address (w.map bMove) (site i) = site (dest w i) ∧ part (dest w i) = part i := by
  have step : ∀ m j, src (bMove m) (site j) = site (dest [m] j) ∧
      part (dest [m] j) = part j := by decide +kernel
  induction w with
  | nil => exact (by decide +kernel : ∀ k, site k = site (dest [] k) ∧ part (dest [] k) = part k) i
  | cons m w ih =>
    have e : address ((m::w).map bMove) (site i) = src (bMove m) (site (dest w i)) :=
      congrArg (src (bMove m)) ih.1
    have d : dest (m::w) i = dest [m] (dest w i) := congrArg atEdge e
    rw [d,e]
    exact ⟨(step m _).1, (step m _).2.trans ih.2⟩

theorem read (s : Position) (w : List Shift) (i : Fin 12) :
    row (run s.val (w.map bMove)) i = row s.val (dest w i) := by
  simp only [row,run_apply,(dest_spec w i).1]

theorem noRot {s t u : Position} (ht : Reach s.val t.val) (hu : Reach s.val u.val)
    (r : Fin 12) (eq : rotate r t = u) : r = 0 := by
  have audit : ∀ a : Fin 12, a = 0 ∨ ∃ i j, rot a (site i) = site j ∧ part i ≠ part j :=
    by decide +kernel
  rcases audit r with e|⟨i,j,h,ne⟩
  · exact e
  obtain ⟨v,hv⟩ := ht
  obtain ⟨w,hw⟩ := hu
  have same : row s.val (dest w i) = row s.val (dest v j) := by
    rw [← read,← read,hw,hv,← eq]
    exact congrArg t.val h
  exact False.elim (ne (((dest_spec w i).2.symm.trans
    (congrArg part (legal_injective s.property same))).trans (dest_spec v j).2))

def digit (n k : Nat) : List Shift :=
  match n % 3 with
  | 0 => []
  | 1 => [Fin.ofNat 8 k]
  | _ => [Fin.ofNat 8 (k+4)]

def path (i : Fin 81) :=
  digit i.val 0 ++ digit (i.val / 3) 1 ++ digit (i.val / 9) 2 ++ digit (i.val / 27) 3

def trit (i : Fin 12) := (#[0,0,1,1,0,0,1,1,2,2,2,2] : Array Nat)[i.val]!

def decode (f : Fin 12 → Fin 12) :=
  trit (f 5) + 3 * (trit (f 0) + 3 * (trit (f 4) + 3 * trit (f 1)))

theorem restore : ∀ i, decode (dest (path i)) = i.val := by decide +kernel

def start (s : Position) (i : Fin 81) : Position := ⟨_,legal_run s.property ((path i).map bMove)⟩

theorem different (s : Position) : Function.Injective (fun i => row (start s i).val) := by
  intro i j eq
  have h : dest (path i) = dest (path j) := by
    funext a
    apply legal_injective s.property
    rw [← read,← read]
    exact congrFun eq a
  exact Fin.ext ((restore i).symm.trans ((congrArg decode h).trans (restore j)))
#print axioms noRot
#print axioms different
end Fto.Lower.BlockLadder
