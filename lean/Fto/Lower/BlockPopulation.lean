import Fto.Lower.BlockEdges
namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalEdges GlobalCheckerBBridge RotationPopulation
open Fto.Algebra (Shift tipSite cWord c_flip eWord)
open CornerLadder (Tip fst snd tag distinguish)

def probe (i : Tip) : Tip :=
  (#[0,6,10,2,4,11,3,7,8,1,5,9] : Array Tip)[i.val]!

theorem probeSites : ∀ i, fst (probe i) = p (tipSite 0 i) ∧
    snd (probe i) = p (tipSite 1 (Algebra.flip i)) := by decide +kernel

theorem tags (s : State) (w : List Shift) (i : Tip) :
    tag (run s (w.map bMove)) (probe i) = tag s (probe (cWord w i)) := by
  simp only [tag,(probeSites _).1,(probeSites _).2,tipBridge,c_flip]

theorem separate (s t u : Position) (w v : List Shift)
    (hw : run s.val (w.map bMove) = t.val) (hv : run s.val (v.map bMove) = u.val)
    (he : eWord w = eWord v)
    (hc : cornerRank t.val t.property = cornerRank u.val u.property) : t = u := by
  have eq : Fto.Fibre.sameCorners t.val u.val := by
    intro i hi
    have a := cornerRank_spec _ t.property i hi
    rw [hc] at a
    exact a.trans (cornerRank_spec _ u.property i hi).symm
  have same : cWord w = cWord v := by
    funext i
    have inj : ∀ i j, probe i = probe j → i = j := by decide +kernel
    apply inj
    apply distinguish s
    rw [← tags,← tags,hw,hv]
    have lt : ∀ j, (fst j).val < 24 ∧ (snd j).val < 24 := by decide +kernel
    exact Prod.ext (eq _ (lt _).1) (eq _ (lt _).2)
  exact Subtype.ext (hw.symm.trans ((sameB same he s.val).trans hv))

abbrev Member (s : Position) := {t : Position // Reach s.val t.val}

noncomputable def number {s : Position} (t : Member s) : Fin 933120 :=
  let a := eWord (Classical.choose t.property)
  let b := cornerRank t.val.val t.val.property
  ⟨a.val * 11520 + b.val,by omega⟩

theorem numberInj (s : Position) : Function.Injective (@number s) := by
  intro t u h
  have e := congrArg Fin.val h
  dsimp only [number] at e
  apply Subtype.ext
  apply separate s _ _ _ _ (Classical.choose_spec t.property) (Classical.choose_spec u.property)
  · apply Fin.ext; omega
  · apply Fin.ext; omega

noncomputable def family (s : Position) (i : Fin 81) (j : Fin 11520) : Member s :=
  ⟨Classical.choose (stage0 (start s i)) j,
   join (show Reach s.val (start s i).val from ⟨path i,rfl⟩)
     (((Classical.choose_spec (stage0 (start s i))).2.1 j).2)⟩

theorem familyInj (s : Position) {i j a b} (h : family s i a = family s j b) :
    i = j ∧ a = b := by
  have e := congrArg Subtype.val h
  have eq := different s ((((Classical.choose_spec (stage0 (start s i))).2.1 a).1.symm.trans
    (congrArg (fun x : Position => row x.val) e)).trans
      ((Classical.choose_spec (stage0 (start s j))).2.1 b).1)
  subst j
  exact ⟨rfl,(Classical.choose_spec (stage0 (start s i))).1 e⟩

theorem familyAll (s : Position) (t : Member s) : ∃ i a, family s i a = t := by
  let x := fun n : Fin 933120 => (⟨n.val / 11520,by omega⟩ : Fin 81)
  let y := fun n : Fin 933120 => (⟨n.val % 11520,by omega⟩ : Fin 11520)
  let f := fun n => number (family s (x n) (y n))
  have inj : Function.Injective f := by
    intro i j eq
    obtain ⟨a,b⟩ := familyInj s (i:=x i) (j:=x j) (a:=y i) (b:=y j) (numberInj s eq)
    have u := congrArg Fin.val a
    have v := congrArg Fin.val b
    dsimp only [x,y] at u v
    apply Fin.ext
    omega
  obtain ⟨n,h⟩ := CornerLadder.onto f inj (number t)
  exact ⟨x n,y n,numberInj s h⟩

#print axioms familyAll
end Fto.Lower.BlockLadder
