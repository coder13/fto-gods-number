import Fto.Lower.CheckpointCapacity

/-! Capacity obstruction for a restricted corner/edge join with one
center-kernel action in any of three positions. Concrete inventory sizes
are native census inputs. This does not bound unrestricted solutions. -/
namespace Fto.Lower.CenterJoinCapacity
open Fto.Lower.CheckpointCapacity

def inventory {α κ γ : Type} (halfPairs shortPairs : List α)
    (small large : List κ) (plain : α → γ) (front middle back : α → κ → γ) :
    List γ :=
  halfPairs.map plain ++
    products front halfPairs small ++ products middle halfPairs small ++
    products back halfPairs small ++
    products front shortPairs large ++ products middle shortPairs large ++
    products back shortPairs large

theorem inventory_length {α κ γ : Type} (p q : List α) (s l : List κ)
    (base : α → γ) (f g h : α → κ → γ) :
    (inventory p q s l base f g h).length =
      p.length + 3 * (p.length * s.length) + 3 * (q.length * l.length) := by
  simp only [inventory, List.length_append, List.length_map, products_length]
  omega

theorem capacity {α κ γ : Type} (p q : List α) (s l : List κ)
    (base : α → γ) (f g h : α → κ → γ) (targets : List γ)
    (unique : targets.Nodup)
    (covered : targets ⊆ inventory p q s l base f g h) :
    targets.length ≤ p.length + 3 * (p.length * s.length) + 3 * (q.length * l.length) := by
  have := unique.length_le_of_subset covered
  rw [inventory_length] at this
  exact this

-- The short inventory excludes pairs of two depth-six halves when the
-- kernel action costs twelve. The census and path grammar are separate inputs.
def halfCount : Nat := 6295329
def shortCount : Nat := 6295329^2 - 5808384^2
def cap : Nat := halfCount^2 + 3 * (halfCount^2 * (5136+6736)) + 3 * (shortCount * 93084)
def fixedFrameDomain : Nat := 2759049216000 * 136604160000

theorem numeric_cap : cap = 3057410596101854517 := by decide
theorem twelve_frames_insufficient : 12 * cap * 10000 < fixedFrameDomain := by decide

#print axioms capacity
#print axioms twelve_frames_insufficient
end Fto.Lower.CenterJoinCapacity
