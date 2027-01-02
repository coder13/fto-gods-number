import Fto.Lower.Shared
import Fto.Lower.Stabilizer
import Fto.Lower.Check

/-!
A transporter maps the query body to an already checked representative.
Only the corner keys of that representative need to be mapped back.
No stabilizer enumeration, canonical tie breaking or symmetry of the gate
is required. A prefix action must still be undone after returning the keys.
-/
namespace Fto.Lower.Shared
open Orbit

private theorem maskedBody (s : State) : body (body s) = body s := by
  funext i
  by_cases h : i.val < 24 <;> simp [body,h]

private theorem maskedCorners (s : State) : corners (corners s) = corners s := by
  funext i
  by_cases h : i.val < 24 <;> simp [corners,h]

/-- For membership queries, just move the requested key to the representative. -/
theorem transport {d : Nat} {b rep : State} {keys : State → Prop}
    (gs : List Generator) (eq : body (transform gs b) = rep)
    (row : Row d rep keys) :
    Row d b (fun k => keys (corners (transform gs k))) := by
  intro s hb h
  rw [transform_corners gs (maskedCorners s)]
  apply row
  · rw [← eq,← hb]
    exact transform_body gs (maskedBody s).symm
  · exact Orbit.expand (fun _ e => e.symm ▸ h) _ (transform_related gs s)

/-- Inverse written using only the native generators. -/
def back : List Generator → List Generator
  | [] => []
  | g :: gs => back gs ++ (if g == 0 || g == 2 then [g,g] else [g])

private theorem cancel_one (g : Generator) {s : State} (hs : Bounded s) :
    transform (if g == 0 || g == 2 then [g,g] else [g]) (act g s) = s := by
  have hp : ∀ g i,
      (if g == 0 || g == 2 then pos g (pos g (pos g i)) else pos g (pos g i)) = i :=
    by decide +kernel
  have hc : ∀ g (j : Site),
      (if g == 0 || g == 2 then col g (col g (col g j.val)) else col g (col g j.val)) = j.val :=
    by decide +kernel
  funext i
  have p := hp g i
  have c := hc g ⟨s i,hs i⟩
  cases ht : (g == 0 || g == 2) <;> simp [ht] at p c ⊢ <;>
    simp [transform,act,p,c]

theorem cancel (gs : List Generator) {s : State} (hs : Bounded s) :
    transform (back gs) (transform gs s) = s := by
  induction gs generalizing s with
  | nil => rfl
  | cons g gs ih =>
    rw [back]
    change transform _ (transform gs (act g s)) = _
    rw [show ∀ a b t, transform (a ++ b) t = transform b (transform a t)
          from fun _ _ _ => List.foldl_append,ih (bounded_act g hs)]
    exact cancel_one g hs

private theorem bounded_of_within {s : State} {d : Nat} (h : within s d) : Bounded s := by
  obtain ⟨w,_,r,e⟩ := h
  rw [(run_eq _ _ _).mp e]
  have aux : ∀ (v : List Move) (t : State), Bounded t → Bounded (run t v) := by
    intro v
    induction v with
    | nil => exact fun _ ht => ht
    | cons m v ih => exact fun t ht => ih (step t m) fun i => ht (src m i)
  exact aux _ _ ((by decide +kernel : ∀ r i, frame r i < 60) r)

/-- For enumeration, pull the representative bucket back once. Extra keys
need no bounds proof because only genuine solutions need to round trip. -/
theorem transport_bucket {d : Nat} {b rep : State} {bucket : List State}
    (gs : List Generator) (eq : body (transform gs b) = rep)
    (row : Row d rep (· ∈ bucket)) :
    Row d b (· ∈ bucket.map (fun k => corners (transform (back gs) k))) := by
  intro s hb h
  refine List.mem_map.mpr ⟨_,transport gs eq row s hb h,?_⟩
  rw [transform_corners gs (maskedCorners s),
      transform_corners (back gs) (maskedCorners _),cancel gs (bounded_of_within h)]

#print axioms transport
#print axioms transport_bucket
end Fto.Lower.Shared

namespace Fto.Lower.Shared.OrbitExample
open Orbit

/-- Transport each directed turn to turn zero while fixing frame zero.
These are the same paths used for reverse seeding. -/
private def toR : Move → List Generator
  | 1 => [2]
  | 2 => [3,2,2]
  | 3 => [5]
  | 4 => [3,5]
  | 5 => [2,2]
  | 6 => [5,2,2]
  | 7 => [2,3,5]
  | 8 => [4,2]
  | 9 => [2,4,2]
  | 10 => [3,2,2,4,2]
  | 11 => [4,5]
  | 12 => [3,4,5]
  | 13 => [2,2,4,2]
  | 14 => [4,2,3,5]
  | 15 => [2,3,4,5]
  | _ => []

private def child (m : Move) := body (step (frame 0) m)
private def onlyKey := corners (step (frame 0) 0)

private def keyMatch (k : State) :=
  (List.finRange 60).all (fun i => k i == onlyKey i)

/-- The only search in this example. -/
private theorem single : Row 1 (child 0) (· ∈ [onlyKey]) := by
  let pass := fun (_ : Nat) (_ : State) => true
  have checked : audit pass keyMatch 1 (child 0) [] = true := by decide +kernel
  have safe : Safe (fun n b => pass n b = true) := fun _ _ => rfl
  intro s hb h
  have hit := of_tree safe (audit_sound checked) s hb h
  apply List.mem_singleton.mpr
  funext i
  exact beq_iff_eq.mp (List.all_eq_true.mp hit i (List.mem_finRange i))

set_option maxHeartbeats 10000000 in
private theorem same : ∀ m, body (transform (toR m) (child m)) = child 0 := by
  intro m
  funext i
  exact (by decide +kernel : ∀ m i, body (transform (toR m) (child m)) i = child 0 i) m i

set_option maxHeartbeats 10000000 in
theorem distinct : ∀ m n, child m = child n → m = n := by
  have witness : ∀ m n, m = n ∨ ∃ i, child m i ≠ child n i := by decide +kernel
  intro m n h
  rcases witness m n with e | ⟨i,ne⟩
  · exact e
  · exact False.elim (ne (congrFun h i))

theorem sixteen (m : Move) :
    Row 1 (child m) (· ∈ [corners (transform (back (toR m)) onlyKey)]) :=
  transport_bucket (toR m) (same m) single

#print axioms distinct
#print axioms sixteen
end Fto.Lower.Shared.OrbitExample
