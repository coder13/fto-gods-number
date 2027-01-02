import Fto.Rare29Join

namespace Fto.Physical.RepairFrontier
open Projection SingleSide ProductGraph Algebra Coverage

/-- A frontier may overestimate the outstanding shifts. The argument needs
only positive solutions outside it, at the specified remaining budget. -/
abbrev Misses := Nat → State → Prop

def Entry (s : State) := ∃ j, canon (false,s) = target j

def Sound (miss : Misses) : Prop :=
  ∀ n t, framed t → Entry t → ¬ miss n t → within t n

def Alternative (miss : Misses) (n : Nat) (s : State) :=
  ∃ w : Word, w.length ≤ n ∧ Entry (run s w) ∧ ¬ miss (n-w.length) (run s w)

theorem alternative {miss : Misses} (db : Sound miss) {s n} (hs : framed s)
    (h : Alternative miss n s) : within s n := by
  obtain ⟨w,hw,entry,covered⟩ := h
  exact prepend (db _ _ (framed_run hs w) entry covered) (by omega)

/-- Check only previously surviving points when adding short detours.
The detour may leave the target set. No monotonicity or shortest path
assumption is required, even if the smaller budgets use different data. -/
theorem refine {old new : Misses} (db : Sound old)
    (cleared : ∀ n t, framed t → Entry t → old n t → ¬ new n t →
      Alternative old n t) : Sound new := by
  intro n t ht he done
  by_cases live : old n t
  · exact alternative db ht (cleared n t ht he live done)
  · exact db n t ht he live

def rewind (s : State) (w : Word) := run s (w.reverse.map inverse)

theorem cancel (s : State) (w : Word) : rewind (run s w) w = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change rewind (run (step s m) w) (m :: w) = s
    simp only [rewind,List.reverse_cons,List.map_append,List.map_cons,List.map_nil,run_append]
    change step (rewind (run (step s m) w) w) (inverse m) = s
    rw [ih,undo_step]

private theorem together {s t} (h : Same false s t) (w : Word) :
    Same false (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih => exact ih (h.turn m)

private theorem enters {s t} (hs : Entry s) (same : Same false s t) : Entry t := by
  obtain ⟨j,hj⟩ := hs
  exact ⟨j,(sameClass.mpr (Related.raw same.symm)).trans hj⟩

/-- One common word for the entire projection. The expensive second test
is indexed by the remaining *terminal* points, pulled back along the word.
At each such point use a direct certificate or any other affordable route. -/
def Plan (miss : Misses) (n : Nat) (u : State) :=
  ∃ w : Word, w.length ≤ n ∧ Entry (run u w) ∧
    ∀ y, framed y → Same false (run u w) y → miss (n-w.length) y →
      within (rewind y w) n ∨ Alternative miss n (rewind y w)

theorem allLifts {miss : Misses} (db : Sound miss) {n u} (plan : Plan miss n u)
    {t} (ht : framed t) (h : Same false u t) : within t n := by
  obtain ⟨w,hw,entry,check⟩ := plan
  have same := together h w
  by_cases live : miss (n-w.length) (run t w)
  · have hit := check _ (framed_run ht w) same live
    rw [cancel] at hit
    exact hit.elim id (alternative db ht)
  · exact alternative db ht ⟨w,hw,enters entry same,live⟩

/-- For 31 only ranks 9 and 10 outside the deferred list need plans.
For 30 add rank 8, and for 29 add rank 7. Both checkerboards in the list
are handled by the kernel-checked 29-turn join, including rank eleven. -/
theorem reduce {n : Nat} (low : 29 ≤ n) (high : n ≤ 31)
    {d : Slot → Fin 11} (desc : Downhill d) (phase : Trapezoid.PhaseTwo)
    {miss : Misses} (db : Sound miss)
    (plans : ∀ q, n-22 ≤ (ProductGraph.budget d q).val →
      (ProductGraph.budget d q).val ≤ 10 → q ∉ rareSlots →
      Plan miss n ((concrete d).rep q)) : upper n := by
  intro s hs
  apply Classical.byContradiction
  intro bad
  apply bad
  refine weaken (RareJoin.both29 (d := d) hs ?_) low
  intro b
  obtain ⟨q,hq⟩ := traced (complete d) hs b
  have eq := sameClass.mpr hq.info.1.symm
  by_cases pending : q ∈ rareSlots
  · exact ⟨q,pending,hq⟩
  have ne : (ProductGraph.budget d q).val ≠ 11 := by
    intro h
    apply pending
    rcases lastRank h with rfl | rfl | rfl <;> decide +kernel
  by_cases cheap : (ProductGraph.budget d q).val + 23 ≤ n
  · have short : (ProductGraph.budget d q).val ≤ 9 := by omega
    obtain ⟨j,k,hk,path⟩ := shallow (descend desc) q short
    change k ≤ (ProductGraph.budget d q).val at hk
    obtain ⟨w,hw,hit⟩ := realize path b s eq
    exact False.elim (bad (prepend (Trapezoid.base phase j _ _ (legal_run hs w) hit) (by omega)))
  obtain ⟨t,ho,raw⟩ := RawOrbit.lift (sameClass.mp eq) hs
  have cover := allLifts db (plans q (by omega) (by omega) pending)
    (toFrame ⟨s,hs,ho⟩) raw.symm
  exact False.elim (bad (RawOrbit.undo hs ho cover))

end Fto.Physical.RepairFrontier
