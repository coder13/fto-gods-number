import Fto.TwoAnchor.D01
import Fto.TwoAnchor.D02
import Fto.TwoAnchor.D03
import Fto.TwoAnchor.D04
import Fto.TwoAnchor.D05
import Fto.TwoAnchor.D06
import Fto.TwoAnchor.D07
import Fto.TwoAnchor.D08
import Fto.TwoAnchor.D09
import Fto.TwoAnchor.D10
import Fto.TwoAnchor.D11

namespace Fto.Physical.KeyBatch.TwoAnchor
open Algebra Coverage
set_option maxHeartbeats 30000000
set_option maxRecDepth 8192

def duos : List Duo := [D01, D02, D03, D04, D05, D06, D07, D08, D09, D10, D11]
theorem checked : duos.all Duo.ok = true := by
  simp only [duos,List.all_cons,List.all_nil,Bool.and_self,
    D01OK, D02OK, D03OK, D04OK, D05OK, D06OK, D07OK, D08OK, D09OK, D10OK, D11OK]

def pages := duos.map Duo.main
def entries := pages.flatMap Page.entries

theorem length : entries.length = 41217 := by
  have len (p : Page) : p.entries.length = p.count := by simp [Page.entries]
  rw [entries,List.length_flatMap]
  simp only [len]
  decide +kernel

theorem unique : entries.Nodup := by
  apply distinct
  · decide +kernel
  · decide +kernel

theorem covered (db : NineTest.Complete NineRoutes.db) {x : Entry}
    (h : x ∈ entries) (w : Block) :
    within (run (keyState x.1 x.2) (turns w)) 22 :=
  allShifts db checked h w

end Fto.Physical.KeyBatch.TwoAnchor
