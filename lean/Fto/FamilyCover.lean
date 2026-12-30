import Fto.Twenty
import Fto.Family11
import Fto.Family15

namespace Fto.Fibre

def allTables := directBases ++ (extra11 ++ extra15)

theorem combinedCount : allTables.length = 157 := by
  rw [allTables, List.length_append, List.length_append, directCount, count11, count15]

theorem combinedChecked : allTables.all Tile.good = true := by
  simp only [allTables, List.all_append, directChecked, verified11, verified15, Bool.and_self]

set_option maxRecDepth 8192 in
set_option maxHeartbeats 50000000 in
theorem combinedRange : ∀ t ∈ allTables, ∀ i, t.state i < 60 := by decide +kernel

/-- The only membership test is on the edges and centres. All legal
corner completions have a checked 32-move solution. -/
theorem directAll {s : State} (hs : legal s) (h : matchesRows allTables s) : within s 32 :=
  rowsSolved allTables combinedChecked combinedRange hs h

end Fto.Fibre
