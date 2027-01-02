import Fto.Lower.TrimRectangle

namespace Fto.Lower.NearBlock
open LegalCoordinates LegalEdges GlobalCheckerBBridge BlockLadder Algebra
open RotationPopulation LegalSymmetrySchedule CheckerRectangle GlobalCheckerSwap
open RegionMass (Region Sound HasMass)

theorem existsPath (a : Edge) :
    ∃ w : List Shift, eWord w = a ∧ cWord w = cWord (Trim.exception a) := by
  obtain ⟨w,hw,inj⟩ := choices a
  obtain ⟨i,h⟩ := Trim.onto w inj (Trim.exception a)
  exact ⟨w i,hw i,h⟩

noncomputable def route (a : Edge) := Classical.choose (existsPath a)
theorem spec (a : Edge) : eWord (route a) = a ∧ cWord (route a) = cWord (Trim.exception a) := Classical.choose_spec (existsPath a)

def endpoint (s : Position) (w : List Shift) : Position :=
  ⟨_,legal_run s.property (w.map bMove)⟩

noncomputable def key (s : Position) (a : Edge) :=
  rank (RotationPopulation.normalize (endpoint s (route a)))

theorem edgeRow (s : Position) (a : Edge) :
    row (endpoint s (route a)).val = row (BlockLadder.start s a).val := by
  have cov : ∀ i, ∃ f j, site i = p (ringSite 0 f j) := by decide +kernel
  have pathEq : ∀ e, eWord (path e) = e := by decide +kernel
  funext i
  obtain ⟨f,j,h⟩ := cov i
  unfold row
  rw [h]
  change run s.val _ _ = run s.val _ _
  rw [ringRead s.val (route a) f 0 j,ringRead s.val (path a) f 0 j,(spec a).1,pathEq]

theorem keyInj (s : Position) : Function.Injective (key s) := by
  intro a b e
  obtain ⟨r,h⟩ := (normalize_iff _ _).mp (rank_injective e)
  have hr := noRot (s:=s) (t:=endpoint s (route a)) (u:=endpoint s (route b))
    ⟨_,rfl⟩ ⟨_,rfl⟩ r h
  subst r
  have eq : (endpoint s (route a)).val = (endpoint s (route b)).val := by
    refine Eq.trans ?_ (congrArg Subtype.val h)
    funext i
    exact congrArg (endpoint s (route a)).val (GlobalCheckerOrbit.rotZero i).symm
  apply different s
  exact (edgeRow s a).symm.trans ((congrArg row eq).trans (edgeRow s b))

def offsets := Shell.tails.map Prod.snd
def hole (s : Position) : Region := fun n => ∃ a ∈ offsets, key s a = n
def patch (s : Position) : Region := fun n => region s n ∧ ¬hole s n

theorem holes (s : Position) : HasMass (hole s) 32 := by
  refine ⟨offsets.map (key s),?_,by rw [List.length_map];rfl,fun x => List.mem_map⟩
  exact List.pairwise_map.mpr ((by decide +kernel : offsets.Nodup).imp (fun ne eq => ne (keyInj s eq)))

theorem size (s : Position) : HasMass (patch s) 933088 := by
  apply RegionMass.subtract (mass s) (holes s)
  rintro _ ⟨a,_,rfl⟩
  exact ⟨⟨endpoint s (route a),⟨_,rfl⟩⟩,rfl⟩

theorem sound (s : Position) (hs : within s.val 13) : Sound (patch s) 23 := by
  rintro _ ⟨⟨t,rfl⟩,avoid⟩
  obtain ⟨i,e⟩ := representative t.val
  refine ⟨i,congrArg rank e.symm,?_⟩
  rw [← e]
  apply (NativeRotation.within_rotation _ _ _).mpr
  obtain ⟨w,h⟩ := t.property
  rcases Shell.sparse HA.valid w with bad|v
  · apply False.elim
    apply avoid
    refine ⟨eWord w,?_,?_⟩
    · obtain ⟨q,hq,_,eq⟩ := bad
      exact List.mem_map.mpr ⟨q,hq,eq.symm⟩
    · have eq : endpoint s (route (eWord w)) = t.val := by
        apply Subtype.ext
        exact (sameB ((spec _).2.trans (Trim.uniqueTail _ bad).symm) (spec (eWord w)).1 s.val).trans h
      unfold key
      rw [eq]
  · change within t.val.val 23
    rw [← h]
    exact (swapBWithin _ w 23).mp (Shell.via _ (swapWithin hs) w v)

#print axioms size
#print axioms sound
end Fto.Lower.NearBlock
