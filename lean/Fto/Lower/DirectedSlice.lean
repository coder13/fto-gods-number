import Fto.Lower.FreshStripes
namespace Fto.Lower.DirectedSlice
open LegalCoordinates LegalSymmetrySchedule LegalEdges BlockLadder
open RegionMass (HasMass Region Sound)
open NearRectangle
abbrev Offset := Fin 81

def slice (s : Position) (i : Offset) : Region := fun x =>
  ∃ t : Member s, row t.val.val = row (start s i).val ∧
    rank (RotationPopulation.normalize t.val) = x

theorem sameMember {s : Position} {u v : Member s}
    (e : rank (RotationPopulation.normalize u.val) =
      rank (RotationPopulation.normalize v.val)) : u = v := by
  obtain ⟨r,h⟩ := (RotationPopulation.normalize_iff _ _).mp (rank_injective e)
  have z := noRot u.property v.property r h
  subst r
  apply Subtype.ext
  refine Eq.trans ?_ h
  apply Subtype.ext
  funext j
  exact congrArg u.val.val (GlobalCheckerOrbit.rotZero j).symm

theorem size (s : Position) (i : Offset) : HasMass (slice s i) 11520 := by
  let f := fun j => rank (RotationPopulation.normalize (family s i j).val)
  refine ⟨(List.finRange 11520).map f,?_,by simp,?_⟩
  · apply List.pairwise_map.mpr
    exact (List.nodup_finRange _).imp (fun ne eq => ne (familyInj s (sameMember eq)).2)
  · intro x
    simp only [List.mem_map,List.mem_finRange,true_and]
    constructor
    · rintro ⟨j,rfl⟩
      exact ⟨family s i j,((Classical.choose_spec (stage0 (start s i))).2.1 j).1,rfl⟩
    · rintro ⟨u,h,rfl⟩
      obtain ⟨a,j,rfl⟩ := familyAll s u
      have e := different s ((((Classical.choose_spec (stage0 (start s a))).2.1 j).1.symm).trans h)
      subst a
      exact ⟨j,rfl⟩

def kept (s : Position) (i : Offset) : Region :=
  fun x => slice s i x ∧ ¬ (i ∈ NearBlock.offsets ∧ NearBlock.key s i = x)

theorem inPatch (s : Position) (i : Offset) (x : Nat) (h : kept s i x) : NearBlock.patch s x := by
  obtain ⟨⟨u,he,rfl⟩,avoid⟩ := h
  refine ⟨⟨u,rfl⟩,?_⟩
  rintro ⟨a,ha,eq⟩
  let t : Member s := ⟨NearBlock.endpoint s (NearBlock.route a),⟨_,rfl⟩⟩
  have hc : t = u := sameMember eq
  have hh : row t.val.val = row (start s a).val := NearBlock.edgeRow s a
  have e := different s (hh.symm.trans ((congrArg (fun j : Member s => row j.val.val) hc).trans he))
  subst a
  exact avoid ⟨ha,eq⟩

def price (i : Offset) := if i ∈ NearBlock.offsets then 11519 else 11520
theorem keptSize (s : Position) (i : Offset) : HasMass (kept s i) (price i) := by
  unfold kept
  by_cases hi : i ∈ NearBlock.offsets
  · simp only [price,hi,true_and,ite_true]
    have unit : HasMass (fun x => NearBlock.key s i = x) 1 :=
      ⟨[NearBlock.key s i],by simp,by simp,by simp [eq_comm]⟩
    apply RegionMass.subtract (size s i) unit
    rintro x rfl
    exact ⟨⟨NearBlock.endpoint s (NearBlock.route i),⟨_,rfl⟩⟩,NearBlock.edgeRow s i,rfl⟩
  · simpa [price,hi] using size s i
open CheckerRectangle
theorem sumSlices (i : Offset) (l : List Position) (h : l.Pairwise apart) :
    HasMass (fun x => ∃ t ∈ l, kept t i x) (l.length*price i) := by
  induction l with
  | nil => exact ⟨[],by simp,by simp,by simp⟩
  | cons s l ih =>
    obtain ⟨sep,d⟩ := List.pairwise_cons.mp h
    have e : (fun x => ∃ t ∈ s::l, kept t i x) =
        (fun x => kept s i x ∨ ∃ t ∈ l, kept t i x) := by funext x; simp
    rw [e,List.length_cons,Nat.succ_mul,Nat.add_comm]
    apply RegionMass.disjoint (keptSize s i) (ih d)
    rintro x p ⟨t,ht,q⟩
    exact sep t ht ((overlap s t).mp ⟨x,(inPatch s i x p).1,(inPatch t i x q).1⟩)

def part (r : NearRectangle.Input) (i : Offset) : Region := fun x => ∃ t, anchor r t ∧ kept t i x
theorem priced (r : NearRectangle.Input × Bool) (h : r ∈ FreshStripes.selected) (i : Offset) :
    HasMass (part r.1 i) (11519*price i) ∧ Sound (part r.1 i) 23 := by
  have sep : Trim.Separates (base r.1) r.1.a := by
    have a := List.all_eq_true.mp FreshStripes.verified r h
    unfold FreshStripes.ok at a
    split at a
    · have v : NearRectangle.valid r.1 := of_decide_eq_true a
      exact Trim.forward _ _ (fun _ _ => v _ _)
    · exact NearReverse.accepted r.1 a
  have hs : within (base r.1).val 3 := by
    refine ⟨Fto.Lower.undo [r.1.u,r.1.v,r.1.w],by rw [undo_length];exact Nat.le_refl _,?_⟩
    change goal (run (run solved _) _)
    rw [run_undo]
    exact ⟨0,funext (by decide +kernel)⟩
  obtain ⟨l,d,p,f,_⟩ := Trim.partialBy _ _ sep hs
  have e : part r.1 i = (fun x => ∃ t ∈ l, kept t i x) := by
    funext x
    simp only [part,anchor,f]
  refine ⟨by rw [e,← d];exact sumSlices i l p,?_⟩
  rintro x ⟨t,ht,y⟩
  exact (FreshStripes.covered r h).2 x ⟨t,ht,inPatch t i x y⟩
#print axioms priced
end Fto.Lower.DirectedSlice
