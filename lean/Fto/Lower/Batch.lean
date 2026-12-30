import Fto.Lower.Normal
import Fto.Orbit

/-! The batch key consists of 12 edge and 24 centre sites. Masked states
use zero outside their part, so the native step function works unchanged. -/
namespace Fto.Lower

def body (s : State) : State := fun i => if i.val < 24 then 0 else s i
def corners (s : State) : State := fun i => if i.val < 24 then s i else 0

set_option maxHeartbeats 3000000 in
private theorem blocks : ∀ m i, (src m i).val < 24 ↔ i.val < 24 := by decide +kernel

theorem body_step (s : State) (m : Move) : body (step s m) = step (body s) m := by
  funext i
  simp [body,step,blocks]

theorem corners_step (s : State) (m : Move) : corners (step s m) = step (corners s) m := by
  funext i
  simp [corners,step,blocks]

theorem body_run (s : State) (w : List Move) : body (run s w) = run (body s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact (ih (step s m)).trans (congrArg (fun t => run t w) (body_step s m))

theorem corners_run (s : State) (w : List Move) : corners (run s w) = run (corners s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact (ih (step s m)).trans (congrArg (fun t => run t w) (corners_step s m))

theorem parts {s t : State} (hb : body s = body t) (hc : corners s = corners t) : s = t := by
  funext i
  by_cases h : i.val < 24
  · simpa [corners,h] using congrFun hc i
  · simpa [body,h] using congrFun hb i

def undo (w : List Move) := w.reverse.map inverse

theorem undo_length (w : List Move) : (undo w).length = w.length := by simp [undo]

theorem undo_undo (w : List Move) : undo (undo w) = w := by
  have h : inverse ∘ inverse = id := funext (by decide +kernel : ∀ m, inverse (inverse m) = m)
  simp [undo,List.map_reverse,List.map_map,h]

theorem run_undo (s : State) (w : List Move) : run (run s w) (undo w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    have h : undo (m :: w) = undo w ++ [inverse m] := by simp [undo]
    rw [h,run_append]
    change step (run (run (step s m) w) (undo w)) (inverse m) = _
    rw [ih,undo_step]

theorem run_eq (s t : State) (w : List Move) : run s w = t ↔ s = run t (undo w) := by
  constructor
  · rintro rfl
    exact (run_undo s w).symm
  · rintro rfl
    simpa only [undo_undo] using run_undo t (undo w)

/-- Each matching frame contributes precisely one possible initial corner key. -/
def key (r : Fin 12) (w : List Move) := run (corners (Orbit.frame r)) (undo w)

theorem match_iff (s : State) (w : List Move) (r : Fin 12) :
    run s w = Orbit.frame r ↔
    run (body s) w = body (Orbit.frame r) ∧ corners s = key r w := by
  rw [key,← run_eq,← body_run,← corners_run]
  exact ⟨fun e => ⟨congrArg body e,congrArg corners e⟩,fun h => parts h.1 h.2⟩

def covered (b : State) (n : Nat) (k : State) :=
  ∃ (w : List Move) (r : Fin 12), w.length ≤ n ∧ normal w ∧
    run b w = body (Orbit.frame r) ∧ k = key r w

/-- A single enumeration on b answers every query with that batch key. -/
theorem batch_iff {s b : State} (hb : body s = b) (n : Nat) :
    within s n ↔ covered b n (corners s) := by
  subst b
  constructor
  · rintro ⟨w,le,r,e⟩
    obtain ⟨v,vl,ve,vn⟩ := normalize s w
    exact ⟨v,r,Nat.le_trans vl le,vn,(match_iff s v r).mp (ve.trans e)⟩
  · rintro ⟨w,r,le,_,h⟩
    exact ⟨w,le,r,(match_iff s w r).mpr h⟩

end Fto.Lower
