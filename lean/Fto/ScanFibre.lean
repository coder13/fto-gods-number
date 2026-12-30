import Fto.BuildScatter

namespace Fto.Physical.ScanFibre
open Algebra Uniform Transposed Refinement DeepUniform SingleSide GroupedSieve BuildScatter

/-- Pack every rotation of every seed. False positives from repeated keys
are allowed. The last two words are padding. -/
noncomputable def rows (seeds : List Colours) (key : Colours → Nat)
    (layout : Fin 960 → Fin 960) : Masks :=
  masks (CornerSpan.table seeds) (bitmap key (CornerSpan.orbit seeds)) layout

variable {seeds ys : List Colours} {p : Plan} {key : Colours → Nat}
    {xs : List Captured.Pair} {u : State} {norm : Normalizers}
    {qs : List Route} {miss : Route → Colours → Nat}

/-- A compact capture in original column order. It suffices to visit
all possible scattered rows. No row need be unique in the scan. -/
structure Report (seeds ys : List Colours) (p : Plan) (key : Colours → Nat)
    (xs : List Captured.Pair) : Prop where
  visited : ∀ j z, z ∈ (CornerSpan.table seeds).failures → z ∘ CornerSpan.forward j ∈ ys
  nd : xs.Nodup
  checked : ∀ a ∈ xs, a.1 ∈ ys ∧ Captured.hit p (exactRows (rows seeds key id)) a = true
  size : (Grouped.scan ys (result p (rows seeds key order))).length ≤ xs.length

theorem scatterRows (seeds : List Colours) (key : Colours → Nat) :
    Scatter (CornerSpan.table seeds) (exactRows (rows seeds key id)) := by
  intro j z hz
  have h := (fromOrbit seeds key).1 (place j) z hz
  have eq := (fromOrbit seeds key).2 (z ∘ CornerSpan.forward j) (place j)
  rw [(layout j).1] at h eq
  exact eq.symm.trans h

theorem complete (report : Report seeds ys p key xs)
    {j z} (hz : z ∈ (CornerSpan.table seeds).failures)
    (hit : live p (exactRows (rows seeds key id)) j (z ∘ CornerSpan.forward j) = true) :
    (z ∘ CornerSpan.forward j,j) ∈ xs := by
  have bound := report.size
  unfold rows at bound
  rw [count (fromOrbit seeds key).2] at bound
  apply Classical.byContradiction
  intro h
  have nd := List.nodup_cons.mpr ⟨h,report.nd⟩
  have bad := Nat.le_trans (nd.length_le_of_subset (by
    intro a ha
    have pair : a.1 ∈ ys ∧ Captured.hit p (exactRows (rows seeds key id)) a = true := by
      rcases List.mem_cons.mp ha with rfl | ha
      · exact ⟨report.visited j z hz,hit⟩
      · exact report.checked a ha
    exact List.mem_filter.mpr ⟨List.mem_flatMap.mpr
      ⟨a.1,pair.1,List.mem_map.mpr ⟨a.2,List.mem_finRange _,rfl⟩⟩,pair.2⟩)) bound
  simp only [List.length_cons] at bad
  omega

theorem short (report : Report seeds ys p key xs)
    (cert : Uniform.Covers (CornerSpan.table seeds) norm)
    (routes : DeepShort.Routes (CornerSpan.table seeds) p (start u) norm)
    (proofs : ∀ q ∈ qs, Realizes (start u) norm q ∧ Sound norm miss q)
    (zero : ∀ j z, (z ∘ CornerSpan.forward j,j) ∈ xs → ∀ r,
      remaining qs miss p (CornerSpan.fixedPerm j) (CornerSpan.action r) z = 0) : Fibre32 u := by
  apply DeepShort.fibre32 (CornerSpan.decode seeds u) cert routes (scatterRows seeds key) proofs
  intro j z hz bit
  exact zero j z (complete report hz bit)

theorem empty (report : Report seeds ys p key [])
    (cert : Uniform.Covers (CornerSpan.table seeds) norm)
    (routes : DeepShort.Routes (CornerSpan.table seeds) p (start u) norm) : Fibre32 u := by
  apply short report cert routes (qs := []) (miss := fun _ _ => 0) (by simp)
  simp

theorem allShapes (report : Report seeds ys p key xs)
    (cert : AllShapes.Certified (CornerSpan.table seeds) norm)
    (routes : AllShapes.Routes (CornerSpan.table seeds) p (start u) norm)
    (proofs : ∀ q ∈ qs, Realizes (start u) norm q ∧ Sound norm miss q)
    (fallback : ∀ j z, (z ∘ CornerSpan.forward j,j) ∈ xs →
      ∀ r (e : Lift), let k := CornerSpan.fixedPerm j
                      let a := CornerSpan.action r
                      let s := start u (input p k a z) (inverseCorner k a) e
                      (remaining qs miss p k a z).testBit e.val = true →
                        legal s → Mixed.transferred s) : Fibre32 u := by
  apply DeepUniform.fibre32 (CornerSpan.decode seeds u) cert routes (scatterRows seeds key) proofs
  intro j z hz bit
  exact fallback j z (complete report hz bit)

end Fto.Physical.ScanFibre
