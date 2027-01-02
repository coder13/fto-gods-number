import Fto.Lower.FamilyWaveDual

/-! A universal seven-to-five face-turn replacement. -/
namespace Fto.Lower.GlobalCheckerMoveRewrite
open FamilyWaveDual

def long : List Move := [0,1,8,9,0,1,8]
def short : List Move := [1,0,9,8,1]

theorem sameSiteMap : ∀ i : Site, source long i = source short i := by
  decide +kernel

theorem replace (s : State) : run s long = run s short := by
  funext i
  rw [run_source, run_source, sameSiteMap]

end Fto.Lower.GlobalCheckerMoveRewrite
