import Fto.Lower.BlockPopulation
import Fto.Lower.GlobalCheckerOrbit

namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalSymmetrySchedule GlobalCheckerBBridge RotationPopulation
open GlobalCheckerOrbit (block blockTrans blockSymm)
open RegionMass (Region HasMass Sound)

def region (s : Position) : Region :=
  fun x => ∃ t : Member s, rank (RotationPopulation.normalize t.val) = x

theorem mass (s : Position) : HasMass (region s) 933120 := by
  let f := fun i j => rank (RotationPopulation.normalize (family s i j).val)
  have inj : ∀ i j a b, f i a = f j b → i = j ∧ a = b := by
    intro i j a b eq
    obtain ⟨r,e⟩ := (normalize_iff _ _).mp (rank_injective eq)
    have z := noRot (family s i a).property (family s j b).property r e
    subst r
    apply familyInj
    apply Subtype.ext
    refine Eq.trans ?_ e
    apply Subtype.ext
    funext p
    exact congrArg (family s i a).val.val (GlobalCheckerOrbit.rotZero p).symm
  obtain ⟨l,d,h,g⟩ := RegionMass.product f inj
  refine ⟨l,d,h,?_⟩
  intro x
  rw [g]
  constructor
  · rintro ⟨i,j,e⟩
    exact ⟨family s i j,e⟩
  · rintro ⟨t,e⟩
    obtain ⟨i,j,rfl⟩ := familyAll s t
    exact ⟨i,j,e⟩

theorem membership (s t : Position) :
    region s (rank (RotationPopulation.normalize t)) ↔ block s.val t.val := by
  constructor
  · rintro ⟨u,e⟩
    obtain ⟨r,h⟩ := (normalize_iff _ _).mp (rank_injective e)
    obtain ⟨w,g⟩ := u.property
    exact ⟨w,r,by rw [g]; exact congrArg Subtype.val h.symm⟩
  · rintro ⟨w,r,h⟩
    let u : Position := ⟨_,legal_run s.property (w.map bMove)⟩
    exact ⟨⟨u,⟨w,rfl⟩⟩,congrArg rank ((normalize_iff _ _).mpr ⟨r,Subtype.ext h.symm⟩)⟩

theorem overlap (s t : Position) :
    (∃ x, region s x ∧ region t x) ↔ block s.val t.val := by
  constructor
  · rintro ⟨x,h,⟨u,rfl⟩⟩
    have a := (membership s u.val).mp h
    have b := (membership t u.val).mp ⟨u,rfl⟩
    exact blockTrans a (blockSymm b)
  · intro h
    exact ⟨_,(membership _ _).mpr h,(membership t t).mpr (GlobalCheckerOrbit.blockRefl _)⟩

theorem transfer {s : Position} {n : Nat}
    (h : ∀ w : List Algebra.Shift, within (run s.val (w.map bMove)) n) :
    Sound (region s) n := by
  rintro _ ⟨t,rfl⟩
  obtain ⟨i,e⟩ := representative t.val
  refine ⟨i,congrArg rank e.symm,?_⟩
  rw [← e]
  apply (NativeRotation.within_rotation _ _ _).mpr
  obtain ⟨w,g⟩ := t.property
  exact (congrArg (fun x => within x n) g).mp (h w)

theorem short {s : Position} {n : Nat} (h : within s.val n) :
    Sound (region s) (n+11) := by
  apply transfer
  intro w
  apply adjacent _ 0 w (n:=n+1) (weaken h (by omega))
  exact prepend (u := [inverse (bMove 0)]) (n:=n)
    (by change within (step (step s.val (bMove 0)) (inverse (bMove 0))) n
        rwa [undo_step]) (by simp; omega)

theorem pair {s : Position} (d : List Algebra.Shift)
    (h : within s.val 13) (g : within (run s.val (d.map bMove)) 13)
    (diff : ¬ GlobalCheckerCornerCriterion.exceptional (Algebra.cWord d)) :
    HasMass (region s) 933120 ∧ Sound (region s) 23 :=
  ⟨mass s,transfer (fun w => twoEntryB s.val d w h g diff)⟩

#print axioms mass
#print axioms overlap
#print axioms short
#print axioms pair
end Fto.Lower.BlockLadder
