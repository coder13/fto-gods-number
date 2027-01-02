import Fto.Lower.GlobalCheckerBBridge

/-! Checkerboard blocks modulo free site rotations. The relation is
defined on states, including states outside the legal orbit. -/
namespace Fto.Lower.GlobalCheckerOrbit
open Fto Fto.Algebra Fto.Lower.GlobalCheckerBBridge
set_option maxHeartbeats 200000000

def rot (r : Fin 12) (i : Site) : Site := Fin.ofNat 60 (readSite (frameRow r.val) i)
def rotate (r : Fin 12) (s : State) : State := s ∘ rot r

theorem rotZero : ∀ i, rot 0 i = i := by decide +kernel
theorem rotComp : ∀ r t : Fin 12, ∃ u : Fin 12, ∀ i, rot r (rot t i) = rot u i := by
  decide +kernel
theorem rotInv : ∀ r : Fin 12, ∃ t : Fin 12,
    ∀ i, rot r (rot t i) = i ∧ rot t (rot r i) = i := by
  decide +kernel
theorem liftAll : ∀ (r : Fin 12) (m : Move), ∃ n : Move,
    ∀ i, src m (rot r i) = rot r (src n i) := by decide +kernel
theorem pullB : ∀ (r : Fin 12) (m : Shift), ∃ n : Shift,
    ∀ i, rot r (src (bMove m) i) = src (bMove n) (rot r i) := by
  decide +kernel

noncomputable def liftMove (r : Fin 12) (m : Move) : Move := (liftAll r m).choose
noncomputable def pullMove (r : Fin 12) (m : Shift) : Shift := (pullB r m).choose

theorem rotateComp (r t : Fin 12) (s : State) :
    ∃ u, rotate t (rotate r s) = rotate u s := by
  obtain ⟨u,h⟩ := rotComp r t
  exact ⟨u,funext fun i => congrArg s (h i)⟩

theorem rotateInverse (r t : Fin 12) (h : ∀ i, rot r (rot t i) = i)
    (s : State) : rotate t (rotate r s) = s :=
  funext fun i => congrArg s (h i)

theorem runRotate (r : Fin 12) (s : State) (w : List Move) :
    run (rotate r s) (w.map (liftMove r)) = rotate r (run s w) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step (rotate r s) (liftMove r m)) (w.map (liftMove r)) =
      rotate r (run (step s m) w)
    have h : step (rotate r s) (liftMove r m) = rotate r (step s m) := by
      funext i
      exact congrArg s ((liftAll r m).choose_spec i).symm
    rw [h, ih]

theorem runRotateB (r : Fin 12) (s : State) (w : List Shift) :
    run (rotate r s) (w.map bMove) =
      rotate r (run s ((w.map (pullMove r)).map bMove)) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step (rotate r s) (bMove m)) (w.map bMove) =
      rotate r (run (step s (bMove (pullMove r m))) ((w.map (pullMove r)).map bMove))
    have h : step (rotate r s) (bMove m) =
        rotate r (step s (bMove (pullMove r m))) := by
      funext i
      exact congrArg s ((pullB r m).choose_spec i)
    rw [h, ih]

theorem withinRotate {s : State} {n : Nat} (r : Fin 12) (h : within s n) :
    within (rotate r s) n := by
  obtain ⟨w,hw,t,ht⟩ := h
  refine ⟨w.map (liftMove r), by simpa using hw, ?_⟩
  rw [runRotate, ht]
  obtain ⟨u,hu⟩ := rotComp t r
  refine ⟨u, ?_⟩
  funext i
  exact congrArg solved (hu i)

def block (s t : State) : Prop :=
  ∃ (w : List Shift) (r : Fin 12), t = rotate r (run s (w.map bMove))

theorem blockRefl (s : State) : block s s := by
  exact ⟨[],0,(funext fun i => congrArg s (rotZero i)).symm⟩

theorem blockTrans {s t u : State} (h : block s t) (k : block t u) : block s u := by
  obtain ⟨v,r,rfl⟩ := h
  obtain ⟨w,q,rfl⟩ := k
  rw [runRotateB]
  obtain ⟨p,hp⟩ := rotateComp r q (run (run s (v.map bMove))
    (((w.map (pullMove r)).map bMove)))
  refine ⟨v ++ w.map (pullMove r),p,?_⟩
  rw [List.map_append,run_append]
  exact hp

theorem blockSymm {s t : State} (h : block s t) : block t s := by
  obtain ⟨w,r,rfl⟩ := h
  obtain ⟨q,hq⟩ := rotInv r
  have backRot : rotate q (rotate r (run s (w.map bMove))) = run s (w.map bMove) :=
    rotateInverse r q (fun i => (hq i).1) _
  have e : rotate q
      (run (rotate r (run s (w.map bMove)))
        ((((back w).map (pullMove q))).map bMove)) = s := by
    rw [← runRotateB, backRot, backB]
  exact ⟨(back w).map (pullMove q),q,e.symm⟩

def blocks : Setoid State := ⟨block, ⟨blockRefl, @blockSymm, @blockTrans⟩⟩

theorem coverBlock {s : State} {n : Nat}
    (h : ∀ w : List Shift, within (run s (w.map bMove)) n)
    {t : State} (ht : block s t) : within t n := by
  obtain ⟨w,r,rfl⟩ := ht
  exact withinRotate r (h w)

theorem alignedBlock (r t : Fin 12) (u v : List Move) (d : List Shift)
    (hu : u.length ≤ 13) (hv : v.length ≤ 13)
    (eq : run (run (Fto.Orbit.frame r) u) (d.map bMove) =
      run (Fto.Orbit.frame t) v)
    (different : ¬ Fto.Lower.GlobalCheckerCornerCriterion.exceptional (cWord d))
    {x : State} (hx : block (run (Fto.Orbit.frame r) u) x) : within x 23 :=
  coverBlock (fun w => coverAligned r t u v d w hu hv eq different) hx

end Fto.Lower.GlobalCheckerOrbit
