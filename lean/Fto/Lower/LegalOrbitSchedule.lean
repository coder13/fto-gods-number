import Fto.Frames
import Fto.Lower.LegalSymmetrySchedule

/-! Physical symmetry images remain legal in the fixed frame.
All twelve goal frames have reachability witnesses in `Frames`, so the
bounded and legal normalizers select the same physical representative. -/
namespace Fto.Lower.LegalOrbitSchedule
open Fto

theorem generator_legal (k : Orbit.Generator) {s : State} (hs : legal s) :
    legal (Orbit.act k s) := by
  obtain ⟨w, hw⟩ := hs
  have h0 : Orbit.frame 0 = solved := funext (by decide +kernel)
  have h : Orbit.act k solved = Orbit.frame (Orbit.rot k 0) := by
    rw [← h0]
    exact funext (Orbit.correct k 0)
  have hr := Fto.Physical.Frames.reachable (Orbit.rot k 0)
  have ht : legal (run (Orbit.act k solved) (w.map (Orbit.mv k))) := by
    rw [h]
    exact legal_run hr _
  rwa [← Orbit.equiv, hw] at ht

theorem orbit_legal {s t : State} (hs : legal s)
    (h : Orbit.From (· = s) t) : legal t := by
  induction h with
  | start he => exact he ▸ hs
  | change k _ ih => exact generator_legal k ih

theorem image_legal {s : State} (hs : legal s) (a : Symmetry.Index) :
    legal (Symmetry.act a s) :=
  orbit_legal hs (Symmetry.generated (Symmetry.legal_labels hs) a)

open PhysicalNormalization

def toBounded (x : LegalCoordinates.Position) : Bounded :=
  LegalSymmetrySchedule.bounded x

theorem normal_legal (x : LegalCoordinates.Position) : legal (normal (toBounded x)).val := by
  obtain ⟨a, ha⟩ := normal_related (toBounded x)
  rw [← ha]
  exact image_legal x.property a

/-- Both minimizations use the same rank and range over the same orbit. -/
theorem normal_agrees (x : LegalCoordinates.Position) :
    toBounded (LegalSymmetrySchedule.normal x) = normal (toBounded x) := by
  let y : LegalCoordinates.Position := ⟨_, normal_legal x⟩
  have hxy : LegalSymmetrySchedule.Related x y := normal_related (toBounded x)
  have he : LegalSymmetrySchedule.normal x = LegalSymmetrySchedule.normal y :=
    TargetPartition.same LegalSymmetrySchedule.Related LegalSymmetrySchedule.rank
      LegalSymmetrySchedule.refl @LegalSymmetrySchedule.symm @LegalSymmetrySchedule.trans
      LegalSymmetrySchedule.rank_injective hxy
  have hy : LegalSymmetrySchedule.normal y = y := by
    apply LegalSymmetrySchedule.rank_injective
    apply Nat.le_antisymm
    · exact TargetPartition.minimal _ _ _ y y (LegalSymmetrySchedule.refl y)
    · have h := TargetPartition.minimal PhysicalNormalization.Related PhysicalNormalization.rank
          PhysicalNormalization.refl (toBounded x) (toBounded (LegalSymmetrySchedule.normal y))
          (show PhysicalNormalization.Related (toBounded x) (toBounded (LegalSymmetrySchedule.normal y)) from by
            obtain ⟨a, ha⟩ := LegalSymmetrySchedule.related x
            exact LegalSymmetrySchedule.trans (show LegalSymmetrySchedule.Related x y from hxy)
              (LegalSymmetrySchedule.related y))
      exact h
  rw [hy] at he
  exact congrArg toBounded he

/-- The finite 576-comparison native filter on legal states agrees with
canonicality in the legal-coordinate schedule, including ties. -/
theorem canonical_iff (x : LegalCoordinates.Position) :
    LegalSymmetrySchedule.normal x = x ↔
      ∀ a : Symmetry.Index,
        PhysicalNormalization.rank (toBounded x) ≤
          PhysicalNormalization.rank
            ⟨Symmetry.act a x.val, Symmetry.legal_labels (image_legal x.property a)⟩ := by
  have he : LegalSymmetrySchedule.normal x = x ↔
      PhysicalNormalization.normal (toBounded x) = toBounded x := by
    rw [← normal_agrees]
    constructor
    · intro h
      rw [h]
    · intro h
      apply LegalSymmetrySchedule.rank_injective
      exact congrArg PhysicalNormalization.rank h
  rw [he, PhysicalNormalization.normal_fixed_iff]
  rfl

/-- Strict lexicographic comparison in native byte order, which starts
with the twelve edges, then centres, then corners. -/
def Precedes (x y : Bounded) : Prop :=
  ∃ j : Site, x.val (prioritySite j) < y.val (prioritySite j) ∧
    ∀ i : Site, i.val < j.val → x.val (prioritySite i) = y.val (prioritySite i)

theorem priority_surjective (i : Site) : ∃ j, prioritySite j = i := by
  refine ⟨⟨(i.val + 36) % 60, Nat.mod_lt _ (by decide)⟩, ?_⟩
  apply Fin.ext
  have hi := i.isLt
  change (((i.val + 36) % 60) + 24) % 60 = i.val
  omega

theorem precedes_rank {x y : Bounded} (h : Precedes x y) : rank x < rank y := by
  obtain ⟨j, hj, hh⟩ := h
  exact rank_lt_first x y j hj hh

private theorem least (p : Nat → Prop) (h : ∃ n, p n) :
    ∃ n, p n ∧ ∀ m, p m → n ≤ m := by
  classical
  have aux : ∀ n, p n → ∃ k, p k ∧ ∀ m, p m → k ≤ m := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro hn
      by_cases e : ∃ m, m < n ∧ p m
      · obtain ⟨m, hm, hp⟩ := e
        exact ih m hm hp
      · exact ⟨n, hn, fun m hm => Nat.le_of_not_gt (fun hlt => e ⟨m, hlt, hm⟩)⟩
  obtain ⟨n, hn⟩ := h
  exact aux n hn

theorem precedes_total {x y : Bounded} (h : x ≠ y) :
    Precedes x y ∨ Precedes y x := by
  classical
  have hd : ∃ n : Nat, ∃ i : Site, i.val = n ∧
      x.val (prioritySite i) ≠ y.val (prioritySite i) := by
    apply Classical.byContradiction
    intro hn
    apply h
    apply Subtype.ext
    funext i
    obtain ⟨j, hj⟩ := priority_surjective i
    apply Classical.byContradiction
    intro hi
    apply hn
    exact ⟨j.val, j, rfl, by rwa [hj]⟩
  obtain ⟨n, ⟨j, hj, hjd⟩, hmin⟩ := least _ hd
  have hh : ∀ i : Site, i.val < j.val →
      x.val (prioritySite i) = y.val (prioritySite i) := by
    intro i hi
    apply Classical.byContradiction
    intro hn
    have hl := hmin i.val (show ∃ k : Site, k.val = i.val ∧
        x.val (prioritySite k) ≠ y.val (prioritySite k) from ⟨i, rfl, hn⟩)
    omega
  rcases Nat.lt_or_gt_of_ne hjd with hlt | hgt
  · exact Or.inl ⟨j, hlt, hh⟩
  · exact Or.inr ⟨j, hgt, fun i hi => (hh i hi).symm⟩

/-- The numerical rank and the native first-differing-byte order coincide. -/
theorem rank_lt_iff (x y : Bounded) : rank x < rank y ↔ Precedes x y := by
  constructor
  · intro h
    have hn : x ≠ y := fun he => by subst y; exact (Nat.lt_irrefl _ h)
    rcases precedes_total hn with hxy | hyx
    · exact hxy
    · exact False.elim (Nat.lt_asymm h (precedes_rank hyx))
  · exact precedes_rank

/-- A legal state survives exactly when no symmetry produces a smaller
native-priority byte sequence. -/
theorem canonical_native (x : LegalCoordinates.Position) :
    LegalSymmetrySchedule.normal x = x ↔
      ∀ a : Symmetry.Index,
        ¬ Precedes
          ⟨Symmetry.act a x.val, Symmetry.legal_labels (image_legal x.property a)⟩
          (toBounded x) := by
  rw [canonical_iff]
  constructor
  · intro h a hp
    exact (Nat.not_lt_of_ge (h a)) (precedes_rank hp)
  · intro h a
    exact Nat.le_of_not_gt (fun hl => h a ((rank_lt_iff _ _).mp hl))

/-- The first 36 priority bytes are the edges and both centre palettes.
The remaining 24 bytes describe the corners. -/
def BodyEq (x y : Bounded) : Prop :=
  ∀ i : Site, i.val < 36 → x.val (prioritySite i) = y.val (prioritySite i)

def BodyLess (x y : Bounded) : Prop :=
  ∃ j : Site, j.val < 36 ∧ x.val (prioritySite j) < y.val (prioritySite j) ∧
    ∀ i : Site, i.val < j.val → x.val (prioritySite i) = y.val (prioritySite i)

def CornerLess (x y : Bounded) : Prop :=
  ∃ j : Site, 36 ≤ j.val ∧ x.val (prioritySite j) < y.val (prioritySite j) ∧
    ∀ i : Site, i.val < j.val → x.val (prioritySite i) = y.val (prioritySite i)

theorem precedes_split (x y : Bounded) :
    Precedes x y ↔ BodyLess x y ∨ (BodyEq x y ∧ CornerLess x y) := by
  constructor
  · rintro ⟨j, hj, hh⟩
    by_cases h : j.val < 36
    · exact Or.inl ⟨j, h, hj, hh⟩
    · exact Or.inr ⟨fun i hi => hh i (by omega),
        ⟨j, Nat.le_of_not_gt h, hj, hh⟩⟩
  · intro h
    rcases h with ⟨j, _, hj, hh⟩ | ⟨_, j, _, hj, hh⟩
    · exact ⟨j, hj, hh⟩
    · exact ⟨j, hj, hh⟩

def symImage (x : LegalCoordinates.Position) (a : Symmetry.Index) : Bounded :=
  ⟨Symmetry.act a x.val, Symmetry.legal_labels (image_legal x.property a)⟩

/-- First minimize the complete body. Among its stabilizer images,
minimize corners. This is the exact two-level native selection rule. -/
theorem canonical_body_corner (x : LegalCoordinates.Position) :
    LegalSymmetrySchedule.normal x = x ↔
      (∀ a, ¬ BodyLess (symImage x a) (toBounded x)) ∧
      (∀ a, BodyEq (symImage x a) (toBounded x) →
        ¬ CornerLess (symImage x a) (toBounded x)) := by
  rw [canonical_native]
  constructor
  · intro h
    exact ⟨fun a hb => h a ((precedes_split _ _).mpr (Or.inl hb)),
      fun a he hc => h a ((precedes_split _ _).mpr (Or.inr ⟨he, hc⟩))⟩
  · rintro ⟨hb, hc⟩ a hp
    rcases (precedes_split _ _).mp hp with h | ⟨he, h⟩
    · exact hb a h
    · exact hc a he h

/-- The physical symmetry action cannot move a corner site into the
edge/centre block. This finite check is over the actual native action. -/
private theorem body_pos : ∀ (r : Fin 12) (c : Fin 48) (i : Site),
    24 ≤ i.val → 24 ≤ (Symmetry.pos (r,c) i).val := by
  decide +kernel

private theorem priority_body (i : Site) :
    i.val < 36 ↔ 24 ≤ (prioritySite i).val := by
  have hi := i.isLt
  change i.val < 36 ↔ 24 ≤ (i.val + 24) % 60
  omega

theorem bodyEq_site {x y : Bounded} (h : BodyEq x y) (i : Site)
    (hi : 24 ≤ i.val) : x.val i = y.val i := by
  obtain ⟨j, hj⟩ := priority_surjective i
  have hj' : j.val < 36 := (priority_body j).mpr (hj ▸ hi)
  simpa only [hj] using h j hj'

/-- Thus transporting two targets with the same body by the same action
keeps their bodies equal. Corner choices cannot alter body ownership. -/
theorem bodyEq_transport {x y : Bounded} (h : BodyEq x y) (a : Symmetry.Index) :
    BodyEq (PhysicalNormalization.image a x) (PhysicalNormalization.image a y) := by
  intro i hi
  have hb := (priority_body i).mp hi
  have hp : 24 ≤ (Symmetry.pos a (prioritySite i)).val := body_pos a.1 a.2 _ hb
  exact congrArg (Symmetry.col a) (bodyEq_site h _ hp)

theorem bodyEq_refl (x : Bounded) : BodyEq x x := fun _ _ => rfl

theorem bodyEq_symm {x y : Bounded} (h : BodyEq x y) : BodyEq y x :=
  fun i hi => (h i hi).symm

theorem bodyEq_trans {x y z : Bounded} (h : BodyEq x y) (j : BodyEq y z) :
    BodyEq x z := fun i hi => (h i hi).trans (j i hi)

/-- The body stabilizer is independent of which corner assignment is
attached to the body. Hence its corner partition is safe to reuse. -/
theorem body_stabilizer_iff {x y : Bounded} (h : BodyEq x y) (a : Symmetry.Index) :
    BodyEq (PhysicalNormalization.image a x) x ↔
      BodyEq (PhysicalNormalization.image a y) y := by
  constructor
  · intro hx
    exact bodyEq_trans (bodyEq_symm (bodyEq_transport h a)) (bodyEq_trans hx h)
  · intro hy
    exact bodyEq_trans (bodyEq_transport h a) (bodyEq_trans hy (bodyEq_symm h))

/-- Once the body is fixed, distinct complete states differ in a corner. -/
theorem body_and_corner_injective {x y : Bounded} (hb : BodyEq x y)
    (hc : ∀ i : Site, 36 ≤ i.val → x.val (prioritySite i) = y.val (prioritySite i)) :
    x = y := by
  apply Subtype.ext
  funext i
  obtain ⟨j, hj⟩ := priority_surjective i
  rw [← hj]
  by_cases h : j.val < 36
  · exact hb j h
  · exact hc j (Nat.le_of_not_gt h)

#print axioms body_stabilizer_iff
#print axioms body_and_corner_injective
#print axioms bodyEq_transport
#print axioms canonical_body_corner
#print axioms rank_lt_iff
#print axioms image_legal
#print axioms normal_agrees
end Fto.Lower.LegalOrbitSchedule
