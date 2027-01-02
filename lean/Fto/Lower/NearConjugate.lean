import Fto.Lower.NearPair
namespace Fto.Lower.NearConjugate
open NearRectangle LegalCoordinates LegalEdges BlockLadder Algebra GlobalCheckerBBridge
open CheckerRectangle (mark markRun rowSame)

def aligned (i j : Input) :=
  i.a = j.a ∧ mark (base i).val = mark (base j).val ∧
    row (run (base j).val ((path j.a).map move)) =
    row (run (base i).val ((path i.a).map move))

theorem forced {i j : Input} (ok : valid i) (a : aligned i j)
    {s t : Position} (h : anchor i s) (g : anchor j t)
    (b : GlobalCheckerOrbit.block s.val t.val) :
    ∃ w d : List Shift, eWord w = i.a ∧
      run (run (run (base i).val (w.map move)) (d.map bMove)) ((back w).map move) =
      (base j).val := by
  obtain ⟨w,ew,_,hw⟩ := h
  obtain ⟨v,ev,_,hv⟩ := g
  obtain ⟨ea,hm,hr⟩ := a
  have pathEq : ∀ a, eWord (path a) = a := by decide +kernel
  have eq : row t.val = row s.val := by
    rw [← hv,← hw]
    exact (rowSame _ (ev.trans (pathEq _).symm)).trans
      (hr.trans (rowSame _ ((pathEq _).trans ew.symm)))
  have c : cWord w = cWord v := by
    funext k
    apply ok
    have e := CheckerRectangle.held eq b k
    rw [← hw,← hv,markRun,markRun,← hm] at e
    exact e
  obtain ⟨d,r,e⟩ := b
  have z := fixedRot eq d r e
  subst r
  have f : run s.val (d.map bMove) = t.val := by
    funext k
    exact (congrArg (run s.val (d.map bMove)) (GlobalCheckerOrbit.rotZero k).symm).trans
      (congrFun e.symm k)
  refine ⟨w,d,ew,?_⟩
  rw [hw,f,← hv,← sameRun c (ew.trans (ea.trans ev.symm)) (base j).val,run_back]

def left : Input := ⟨3,4,7,30⟩
def right : Input := ⟨3,7,4,30⟩

theorem exampleAligned : aligned left right ∧ NearPair.key left = NearPair.key right := by
  refine ⟨⟨rfl,funext ?_,funext ?_⟩,by decide +kernel⟩
  · exact (by decide +kernel : ∀ k, mark (base left).val k = mark (base right).val k)
  · exact (by decide +kernel : ∀ k, row (run (base right).val ((path right.a).map move)) k =
      row (run (base left).val ((path left.a).map move)) k)

#print axioms forced
#print axioms exampleAligned
end Fto.Lower.NearConjugate
