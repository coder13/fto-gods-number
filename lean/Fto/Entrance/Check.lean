import Fto.JoinData11

namespace Fto.Physical.Family
open Projection
set_option maxHeartbeats 60000000
set_option maxRecDepth 8192

/-- Check all B centres in the bucket selected by the cyclic edge key. -/
def entranceCovered (d : Join.Index) (s : State) :=
  (d.find (Join.key s)).any fun v =>
    decide (∀ i : Site, centre true i → readSite v i = s i)

def checkEntranceRow (d : Join.Index) (r : Join.Row) : Prop :=
  ∀ a : Symmetry.Rotation, ∀ b : Symmetry.Relabeling,
    let z := Symmetry.act (a,b) (readSite r.raw)
    24 ≤ z 45 → entranceCovered d z = true

end Fto.Physical.Family
