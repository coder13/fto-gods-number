import Fto.Lower.Neighbor

/-! Transfer a solution across a turn after commuting any prefix.
This is the general prefix version of the one-turn neighbour rules. -/
namespace Fto.NeighborPrefix

/-- Native commuting-face table, independently checked on all 60 sites. -/
def commMask (m : Move) : Nat :=
  (#[33153,16962,3084,3084,12336,12336,16962,33153,33153,16962,3084,3084,12336,12336,16962,33153] : Array Nat)[m.val]!

def commutes (m a : Move) : Bool := (commMask m / 2^a.val % 2) == 1

set_option maxHeartbeats 80000000 in
theorem commutes_src : ∀ (m a : Move) (i : Site), commutes m a = true →
    src m (src a i) = src a (src m i) := by decide +kernel

theorem commutes_step (m a : Move) (h : commutes m a = true) (x : State) :
    step (step x m) a = step (step x a) m :=
  funext fun i => congrArg x (commutes_src m a i h)

theorem slide (s : State) (m : Move) (u : List Move)
    (comm : ∀ a ∈ u, ∀ x : State, step (step x m) a = step (step x a) m) :
    run (step s m) u = step (run s u) m := by
  induction u generalizing s with
  | nil => rfl
  | cons a u ih =>
    change run (step (step s m) a) u = step (run (step s a) u) m
    rw [comm a (by simp) s]
    exact ih _ (fun b hb => comm b (by simp [hb]))

/-- A source solution with a commuting prefix and a cancelling turn
provides a solution one turn shorter at the neighbouring state. -/
theorem cancelPrefix {s : State} (m : Move) (u w : List Move)
    (comm : ∀ a ∈ u, ∀ x : State, step (step x m) a = step (step x a) m)
    (h : goal (run s (u ++ m :: w))) :
    within (step s m) (u.length + w.length) := by
  refine ⟨u ++ w, by simp, ?_⟩
  rw [run_append, slide s m u comm]
  rw [run_append] at h
  exact h

/-- The other turn on the same face combines with the incoming turn. -/
theorem combinePrefix {s : State} (m : Move) (u w : List Move)
    (comm : ∀ a ∈ u, ∀ x : State, step (step x m) a = step (step x a) m)
    (h : goal (run s (u ++ inverse m :: w))) :
    within (step s m) (u.length + 1 + w.length) := by
  refine ⟨u ++ m :: w, by simp; omega, ?_⟩
  rw [run_append, slide s m u comm]
  change goal (run (step (step (run s u) m) m) w)
  rw [double_step]
  rw [run_append] at h
  exact h

/-- A source solution with spare turn budget can always be transferred. -/
theorem spare {s : State} {n : Nat} (m : Move)
    (h : within (step s m) n) : within s (n+1) := by
  have k := Fto.neighbor_within h (inverse m)
  rwa [undo_step] at k

/-- Reroute a source solution across one turn, sliding through a
commuting prefix until the first turn on the incoming face. -/
def reroute (m : Move) : List Move → Option (List Move)
  | [] => none
  | a :: w =>
    if a = m then some w
    else if a = inverse m then some (m :: w)
    else if commutes m a then (reroute m w).map (a :: ·)
    else none

theorem reroute_run (m : Move) (w : List Move) {v : List Move}
    (h : reroute m w = some v) (s : State) :
    run (step s m) v = run s w := by
  induction w generalizing s v with
  | nil => simp [reroute] at h
  | cons a w ih =>
    by_cases hm : a = m
    · subst a
      simp [reroute] at h
      subst v
      rfl
    · by_cases hi : a = inverse m
      · subst a
        simp [reroute, hm] at h
        subst v
        change run (step (step s m) m) w = run (step s (inverse m)) w
        rw [double_step]
      · by_cases hc : commutes m a = true
        · simp [reroute, hm, hi, hc] at h
          obtain ⟨z, hz, rfl⟩ := h
          change run (step (step s m) a) z = run (step s a) w
          rw [commutes_step m a hc]
          exact ih hz _
        · simp [reroute, hm, hi, hc] at h

theorem reroute_length (m : Move) (w : List Move) {v : List Move}
    (h : reroute m w = some v) : v.length ≤ w.length := by
  induction w generalizing v with
  | nil => simp [reroute] at h
  | cons a w ih =>
    by_cases hm : a = m
    · simp [reroute, hm] at h
      subst v
      simp
    · by_cases hi : a = inverse m
      · subst a
        simp [reroute, hm] at h
        subst v
        simp
      · by_cases hc : commutes m a = true
        · simp [reroute, hm, hi, hc] at h
          obtain ⟨z, hz, rfl⟩ := h
          simpa using Nat.succ_le_succ (ih hz)
        · simp [reroute, hm, hi, hc] at h

theorem reroute23 {s : State} (m : Move) (w v : List Move)
    (hw : goal (run s w)) (hl : w.length ≤ 23)
    (hr : reroute m w = some v) : within (step s m) 23 :=
  ⟨v, Nat.le_trans (reroute_length m w hr) hl, by rw [reroute_run m w hr]; exact hw⟩

/-- A spare turn or a successful commuting-prefix reroute transfers a
bounded source solution to its neighbour. -/
def transfer (m : Move) (w : List Move) : Option (List Move) :=
  if w.length ≤ 22 then some (inverse m :: w) else reroute m w

theorem transfer_run (m : Move) (w : List Move) {v : List Move}
    (h : transfer m w = some v) (s : State) :
    run (step s m) v = run s w := by
  by_cases hl : w.length ≤ 22
  · simp [transfer, hl] at h
    subst v
    change run (step (step s m) (inverse m)) w = run s w
    rw [undo_step]
  · exact reroute_run m w (by simpa [transfer, hl] using h) s

theorem transfer23 {s : State} (m : Move) (w v : List Move)
    (hw : goal (run s w)) (hl : w.length ≤ 23)
    (ht : transfer m w = some v) : within (step s m) 23 := by
  refine ⟨v, ?_, ?_⟩
  · by_cases h : w.length ≤ 22
    · simp [transfer, h] at ht
      subst v
      simp only [List.length_cons]
      omega
    · exact Nat.le_trans (reroute_length m w (by simpa [transfer, h] using ht)) hl
  · rw [transfer_run m w ht]
    exact hw

theorem commutes_inverse : ∀ m a, commutes m a = commutes (inverse m) a := by
  decide +kernel

#print axioms commutes_src
#print axioms commutes_step
#print axioms slide
#print axioms cancelPrefix
#print axioms combinePrefix
#print axioms spare
#print axioms reroute_run
#print axioms reroute_length
#print axioms reroute23
#print axioms transfer23
#print axioms commutes_inverse
end Fto.NeighborPrefix
