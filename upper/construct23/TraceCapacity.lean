import Fto.Lower.Normal

/-! A list-cardinality certificate for projected trace-word upper bounds.
The finite enumeration and legal inventory sizes are separate premises. -/
namespace Fto.Construct23.TraceCapacity
open Fto Fto.Lower

def back (w : List Move) := w.reverse.map inverse

theorem back_length (w : List Move) : (back w).length = w.length := by
  simp [back]

theorem run_back (w : List Move) (s : State) : run (run s w) (back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    have e : back (m :: w) = back w ++ [inverse m] := by
      simp [back, List.reverse_cons, List.map_append]
    rw [e, run_append]
    change run (run (run (step s m) w) (back w)) [inverse m] = s
    rw [ih]
    exact undo_step s m

/-- Any solution gives a normal outward word of the same or smaller cost,
    starting at the actual goal frame of the solution. -/
theorem outward {s : State} {d : Nat} (h : within s d) :
    ∃ g w, goal g ∧ w.length ≤ d ∧ normal w ∧ run g w = s := by
  obtain ⟨u,hu,hg⟩ := h
  obtain ⟨v,hv,he,hn⟩ := normalize (run s u) (back u)
  exact ⟨run s u,v,hg,by rw [back_length] at hv; omega,hn,
    he.trans (run_back u s)⟩

/-- A list of endpoints, with multiplicities. Filtering is by the actual
    physical predicate, not a promise that the endpoints are distinct. -/
noncomputable def endpoints (gs : List State) (ws : List (List Move))
    (p : State → Prop) : List State := by
  classical
  exact gs.flatMap fun g => (ws.filter fun w => decide (p (run g w))).map (run g)

/-- Completeness of the projected enumeration plus normalization bounds any
    distinct inventory of solved states in the slice by its word count. -/
theorem inventory_le (gs : List State) (ws : List (List Move))
    (p : State → Prop) (xs : List State) (d : Nat)
    (goals : ∀ g, goal g → g ∈ gs)
    (words : ∀ w, w.length ≤ d → normal w → w ∈ ws)
    (distinct : xs.Nodup) (in_slice : ∀ s ∈ xs, p s)
    (solved_slice : ∀ s ∈ xs, within s d) :
    xs.length ≤ (endpoints gs ws p).length := by
  classical
  apply distinct.length_le_of_subset
  intro s hs
  obtain ⟨g,w,hg,hw,hn,he⟩ := outward (solved_slice s hs)
  unfold endpoints
  apply List.mem_flatMap.mpr
  refine ⟨g, goals g hg, ?_⟩
  apply List.mem_map.mpr
  refine ⟨w, ?_, he⟩
  apply List.mem_filter.mpr
  exact ⟨words w hw hn, decide_eq_true (he ▸ in_slice s hs)⟩

/-- Enumerate all spellings accepted by the physical adjacent-move rule.
    This definition is for specification, not large-depth evaluation. -/
def follows (m : Move) : List Move → Bool
  | [] => true
  | b :: _ => allow m b

def traceWords : Nat → List (List Move)
  | 0 => [[]]
  | n + 1 => [] :: (List.finRange 16).flatMap (fun m =>
      ((traceWords n).filter (follows m)).map (m :: ·))

theorem normal_tail {m : Move} {w : List Move} (h : normal (m :: w)) : normal w := by
  intro p a b q e
  exact h (m :: p) a b q (by simp [e])

theorem follows_of_normal (m : Move) (w : List Move) (h : normal (m :: w)) :
    follows m w = true := by
  cases w with
  | nil => rfl
  | cons b q => exact h [] m b q rfl

theorem traceWords_complete (n : Nat) (w : List Move) (len : w.length ≤ n)
    (norm : normal w) : w ∈ traceWords n := by
  induction n generalizing w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [traceWords]
  | succ n ih =>
    cases w with
    | nil => simp [traceWords]
    | cons m w =>
      have hw : w ∈ traceWords n := ih w (by simp at len; omega) (normal_tail norm)
      have hf := follows_of_normal m w norm
      change m :: w ∈ [] :: _
      apply List.mem_cons_of_mem
      apply List.mem_flatMap.mpr
      refine ⟨m, List.mem_finRange m, ?_⟩
      exact List.mem_map.mpr ⟨w, List.mem_filter.mpr ⟨hw,hf⟩,rfl⟩

theorem normal_cons_of (m : Move) (w : List Move) (h : normal w)
    (hf : follows m w = true) : normal (m :: w) := by
  intro p a b q e
  cases p with
  | nil =>
    cases w with
    | nil => simp at e
    | cons x xs =>
      simp only [List.nil_append, List.cons.injEq] at e
      obtain ⟨rfl,rfl,rfl⟩ := e
      exact hf
  | cons x p =>
    simp only [List.cons_append, List.cons.injEq] at e
    obtain ⟨_,e⟩ := e
    exact h p a b q e

theorem traceWords_sound (n : Nat) (w : List Move) (h : w ∈ traceWords n) :
    w.length ≤ n ∧ normal w := by
  induction n generalizing w with
  | zero =>
    have e : w = [] := by simpa [traceWords] using h
    subst w
    exact ⟨by decide, by intro p a b q e; cases p <;> simp at e⟩
  | succ n ih =>
    change w ∈ [] :: _ at h
    rcases List.mem_cons.mp h with e | h
    · subst w
      exact ⟨by simp, by intro p a b q e; cases p <;> simp at e⟩
    obtain ⟨m,_,h⟩ := List.mem_flatMap.mp h
    obtain ⟨v,hv,rfl⟩ := List.mem_map.mp h
    obtain ⟨hv,hf⟩ := List.mem_filter.mp hv
    obtain ⟨hl,hn⟩ := ih v hv
    exact ⟨by simp; omega, normal_cons_of m v hn hf⟩

theorem traceWords_iff (n : Nat) (w : List Move) :
    w ∈ traceWords n ↔ w.length ≤ n ∧ normal w :=
  ⟨traceWords_sound n w, fun h => traceWords_complete n w h.1 h.2⟩

def physicalFrames : List State := (List.finRange 12).map fun r i =>
  solved (Fin.ofNat 60 (readSite (frameRow r.val) i))

theorem goals_complete (g : State) (h : goal g) : g ∈ physicalFrames := by
  obtain ⟨r,rfl⟩ := h
  exact List.mem_map.mpr ⟨r,List.mem_finRange r,rfl⟩

/-- A concrete physical-model obstruction, conditional on a distinct legal
    inventory and an upper bound on the filtered trace endpoint list. -/
theorem not_uniform (p : State → Prop) (xs : List State) (d cap : Nat)
    (distinct : xs.Nodup) (inventory : ∀ s ∈ xs, legal s ∧ p s)
    (count : (endpoints physicalFrames (traceWords d) p).length ≤ cap)
    (large : cap < xs.length) :
    ¬ (∀ s, legal s → p s → within s d) := by
  intro solve
  have h := inventory_le physicalFrames (traceWords d) p xs d
    goals_complete (traceWords_complete d) distinct
    (fun s hs => (inventory s hs).2)
    (fun s hs => solve s (inventory s hs).1 (inventory s hs).2)
  omega

/-- Numerical specialization of the 224 obstruction. Both the native
    count bound and a distinct legal inventory remain explicit premises. -/
theorem no_twenty (p : State → Prop) (xs : List State)
    (distinct : xs.Nodup) (inventory : ∀ s ∈ xs, legal s ∧ p s)
    (count : (endpoints physicalFrames (traceWords 20) p).length ≤
      758663001030963674)
    (size : 1019744590233600000 ≤ xs.length) :
    ¬ (∀ s, legal s → p s → within s 20) :=
  not_uniform p xs 20 758663001030963674 distinct inventory count
    (by omega)

theorem deficit_arithmetic :
    758663001030963674 + 261081589202636326 = 1019744590233600000 := by
  decide +kernel

#print axioms no_twenty
#print axioms deficit_arithmetic
#print axioms traceWords_iff
#print axioms traceWords_complete
#print axioms goals_complete
#print axioms not_uniform
#print axioms run_back
#print axioms outward
#print axioms inventory_le
end Fto.Construct23.TraceCapacity
