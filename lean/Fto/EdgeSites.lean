import Fto.Unshuffle

namespace Fto.Physical.ProductGraph.EdgeSites
open Projection Unshuffle
set_option maxHeartbeats 8000000
set_option maxRecDepth 8192

/-- Solver position order, in native site numbers. -/
def site (i : Fin 12) : Site :=
  [29,31,30,28,35,34,33,32,25,27,26,24].getD i.val 0

/-- Solver order within each of the four triples. -/
def tp (f : Fin 4) (j : Fin 3) : Nat :=
  [32,26,24,35,25,27,31,28,33,29,30,34].getD (3*f.val + j.val) 0

def flat (i : Fin 12) := tp ⟨i.val / 3,by omega⟩ ⟨i.val % 3,by omega⟩

theorem cover : ∀ j, edge j → ∃ i, site i = j := by decide +kernel
theorem isEdge : ∀ i, edge (site i) := by decide +kernel
theorem injective : ∀ i j, site i = site j → i = j := by decide +kernel
theorem range : ∀ f j, 24 ≤ tp f j ∧ tp f j < 36 := by decide +kernel
theorem small : ∀ f j, tp f j < 60 := by decide +kernel

def apply (w : List (Fin 11)) : Fin 12 → Fin 12 :=
  w.foldr (fun j acc => swap 12 j ∘ acc) id

theorem turn (m : Move) (h : m = 0 ∨ m = 3) :
    ∃ w : List (Fin 11), w.length % 2 = 0 ∧ ∀ i, src m (site i) = site (apply w i) := by
  rcases h with rfl | rfl
  · exact ⟨[7,6,5,4,5,6,7,8],by decide +kernel⟩
  · exact ⟨[3,2,0,1,2,3],by decide +kernel⟩

private def positions (k : Gen) : List (Fin 11) :=
  match k.val with
  | 0 | 2 => [7,8,9,10,6,7,8,5,3,4,5,6,7,8,2,3,4,5,1,2,3,0]
  | 1 | 3 => [10,9,8,9,10,7,8,9,10,6,7,8,9,5,6,7,8,9,10,4,5,6,7,8,9,3,4,5,6,7,8,9,10,2,3,4,5,6,7,8,9,10,1,2,3,4,5,6,7,8,9,0,1,2,3,4,5,6,7,8,9,10]
  | _ => [7,8,9,6,7,8,3,4,5,6,7,2,3,4,1,2,3]

private def colors (k : Gen) : List (Fin 11) :=
  match k.val with
  | 0 => []
  | 1 => []
  | 2 => [8,9,10,7,8,9,10,6,7,8,5,6,7,4,5,6,7,3,4,5,1,0]
  | 3 => [10,9,10,8,9,10,7,8,9,10,6,7,8,9,10,5,6,7,8,9,10,4,5,6,7,8,9,10,3,4,5,6,7,8,9,10,2,3,4,5,6,7,8,9,10,1,2,3,4,5,6,7,8,9,10,0,1,2,3,4,5,6,7,8,9,10]
  | _ => [10,5,6,7,4,5,6,3,4,5,0]

theorem frame (k : Gen) : ∃ p c : List (Fin 11), p.length % 2 = c.length % 2 ∧
    ∀ i, Orbit.pos (gen k) (site i) = site (apply p i) ∧
      Orbit.col (gen k) (flat i) = flat (apply c i) := by
  have check : ∀ g : Gen, (positions g).length % 2 = (colors g).length % 2 ∧
      ∀ i, Orbit.pos (gen g) (site i) = site (apply (positions g) i) ∧
        Orbit.col (gen g) (flat i) = flat (apply (colors g) i) := by decide +kernel
  exact ⟨_,_,check k⟩

theorem solve : ∃ w : List (Fin 11), w.length % 2 = 1 ∧
    ∀ i, solved (site i) = flat (apply w i) := by
  exact ⟨[8,9,10,7,8,6,5,6,7,8,9,10,4,5,6,7,8,9,3,4,5,6,2,3,4,5,6,7,8,9,10,1,2,3,4,5,6,7,8,9,0,1,2,3,4,5,6],by decide +kernel⟩

end Fto.Physical.ProductGraph.EdgeSites
