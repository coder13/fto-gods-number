import Fto.Lower.NearRectangle
namespace Fto.Lower.NearReverse
open LegalCoordinates LegalEdges GlobalCheckerBBridge BlockLadder Algebra
open CheckerRectangle NearRectangle

def opposite (s : State) := mark (s ∘ p)

theorem fixed {w v : List Shift} (s : State) (e : eWord w = eWord v) :
    opposite (run s (w.map move)) = opposite (run s (v.map move)) := by
  have cover : ∀ i, ∃ f j, p (tipSite 2 i) = ringSite 1 f j := by decide +kernel
  have same (i : Tip) : run s (w.map move) (p (tipSite 2 i)) =
      run s (v.map move) (p (tipSite 2 i)) := by
    obtain ⟨f,j,g⟩ := cover i
    rw [g,rings,rings,e]
  funext i
  exact Prod.ext (same _) (same _)

def tag (s : State) (i : Tip) := (s (tipSite 0 i),s (tipSite 1 (Algebra.flip i)))

theorem unique (s : Position) : Function.Injective (tag s.val) := by
  have lookup : ∀ i, ∃ j, tipSite 0 i = CornerLadder.snd j ∧
      tipSite 1 (Algebra.flip i) = CornerLadder.fst j := by decide +kernel
  intro i k h
  obtain ⟨j,a,b⟩ := lookup i
  obtain ⟨l,c,d⟩ := lookup k
  unfold tag at h
  rw [a,b,c,d] at h
  have eq : j = l := CornerLadder.distinguish s (congrArg Prod.swap h)
  subst l
  exact (by decide +kernel : ∀ i k, tipSite 0 i = tipSite 0 k → i = k) i k (a.trans c.symm)

theorem backwards (s : Position) (a : Edge)
    (h : Function.Injective (opposite (run s.val ((path a).map move)))) :
    Trim.Separates s a := by
  intro w v hw hv b
  let u := fun r : List Shift => (⟨_,legal_run s.property (r.map move)⟩ : Position)
  obtain ⟨d,r,eq⟩ := b
  have z := fixedRot (s:=u w) (t:=u v) (rowSame _ (hv.trans hw.symm)) d r eq
  subst r
  have ed : run (u w).val (d.map bMove) = (u v).val := by
    funext j
    exact (congrArg (run (u w).val (d.map bMove)) (GlobalCheckerOrbit.rotZero j).symm).trans
      (congrFun eq.symm j)
  have pe : ∀ e, eWord (path e) = e := by decide +kernel
  have dc (i : Tip) : cWord d i = i := by
    apply h
    rw [fixed _ ((pe a).trans hw.symm)]
    have e : opposite (u w).val (cWord d i) = opposite (u v).val i := by
      rw [← ed]
      simp only [opposite,mark,Function.comp_apply,tipBridge,c_flip]
    exact e.trans (congrFun (fixed _ (hv.trans hw.symm)) i)
  have corners (x : Site) (hx : x.val < 24) : (u w).val x = (u v).val x := by
    have cover : ∀ j : Site, j.val < 24 → ∃ f i, j = p (tipSite f i) := by decide +kernel
    obtain ⟨f,i,rfl⟩ := cover x hx
    rw [← ed,tipBridge,dc]
  funext i
  apply unique s
  have lo : ∀ j, (tipSite 0 j).val < 24 ∧ (tipSite 1 j).val < 24 := by decide +kernel
  have same : tag (u w).val i = tag (u v).val i :=
    Prod.ext (corners _ (lo _).1) (corners _ (lo _).2)
  simpa only [tag,u,tips,c_flip] using same

def check (i : NearRectangle.Input) :=
  let f := opposite (run (base i).val ((path i.a).map move))
  decide ((List.finRange 12).map f).Nodup

theorem distinct {α β : Type} {f : α → β} {l : List α} (d : (l.map f).Nodup)
    {x y : α} (hx : x ∈ l) (hy : y ∈ l) (e : f x = f y) : x = y := by
  induction l with
  | nil => simp at hx
  | cons z l ih =>
    obtain ⟨h,g⟩ := List.nodup_cons.mp d
    rcases List.mem_cons.mp hx with rfl|a <;> rcases List.mem_cons.mp hy with rfl|b
    · rfl
    · exact False.elim (h (List.mem_map.mpr ⟨y,b,e.symm⟩))
    · exact False.elim (h (List.mem_map.mpr ⟨x,a,e⟩))
    · exact ih g a b

theorem accepted (i : NearRectangle.Input) (h : check i = true) :
    Trim.Separates (base i) i.a := by
  apply backwards
  unfold check at h
  have d := of_decide_eq_true h
  exact fun {x y} eq => distinct d (List.mem_finRange _) (List.mem_finRange _) eq

theorem compileRows (xs : List NearRectangle.Input) (ok : xs.all check = true)
    (d : (xs.map label).Nodup) :
    RegionMass.HasMass (area xs) (xs.length*(11519*933088)) ∧ RegionMass.Sound (area xs) 23 := by
  apply compileSeparated label _ xs (fun i h => accepted _ (List.all_eq_true.mp ok i h)) d
  intro i j t u h g b
  exact (owns g).symm.trans ((BlockRelabel.preserved b).trans (owns h))

#print axioms backwards
#print axioms compileRows
end Fto.Lower.NearReverse
