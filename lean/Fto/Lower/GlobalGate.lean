import Fto.Model

/-! A mandatory, variable-time checkpoint for either alternating centre set.
The search must retain the full row and the actual remaining budget. -/
namespace Fto.Lower.GlobalGate

def side (i : Site) : Bool :=
  decide (i.val < 45 ∨ (51 ≤ i.val ∧ i.val < 54))

/-- At least one centre palette agrees with some solved frame. -/
def aligned (s : State) : Prop :=
  ∃ (a : Bool) (f : State), goal f ∧
    ∀ i : Site, 36 ≤ i.val → side i = a → s i = f i

def near (s : State) (d : Nat) : Prop :=
  ∃ u : List Move, u.length ≤ d ∧ aligned (run s u)

theorem goal_aligned {s : State} (g : goal s) : aligned s :=
  ⟨true, s, g, fun _ _ _ => rfl⟩

theorem project {s : State} {n : Nat} (h : within s n) : near s n := by
  obtain ⟨u,l,g⟩ := h
  exact ⟨u,l,goal_aligned g⟩

theorem prepend_near {s : State} {d : Nat} (p : List Move) (h : near (run s p) d) :
    near s (p.length + d) := by
  obtain ⟨u,l,g⟩ := h
  exact ⟨p ++ u, by rw [List.length_append]; omega, by rw [run_append]; exact g⟩

/-- Every position up to and including the end of p lies outside the gate. -/
def outside (s : State) (d : Nat) (p : List Move) : Prop :=
  ∀ i, i ≤ p.length → ¬ near (run s (p.take i)) d

theorem first {s : State} {d : Nat} {w : List Move}
    (start : ¬ near s d) (finish : goal (run s w)) :
    ∃ p m q, w = p ++ m :: q ∧ outside s d p ∧ near (step (run s p) m) d := by
  classical
  induction w generalizing s with
  | nil => exact (start (project ⟨[],Nat.zero_le _,finish⟩)).elim
  | cons m w ih =>
    by_cases h : near (step s m) d
    · refine ⟨[],m,w,rfl,?_,h⟩
      intro i _
      simpa [run] using start
    · obtain ⟨p,b,q,hp,o,a⟩ := ih h finish
      refine ⟨m :: p,b,q,by rw [hp]; rfl,?_,a⟩
      intro i l
      cases i with
      | zero => exact start
      | succ j => exact o j (Nat.le_of_succ_le_succ l)

/-- Crossing from above d lands at exact projected distance d. -/
theorem exact_entry {s : State} {m : Move} {d : Nat}
    (before : ¬ near s d) (after : near (step s m) d) :
    near s (d+1) ∧ ∀ j, j < d → ¬ near (step s m) j := by
  constructor
  · simpa [Nat.add_comm] using (prepend_near (s:=s) (d:=d) [m] after)
  · intro j lt h
    obtain ⟨u,l,g⟩ := h
    exact before ⟨m :: u, by rw [List.length_cons]; omega, g⟩

/-- A complete two-phase search criterion. The prefix ends just before
the crossing turn. Any start already inside needs separate treatment. -/
theorem split {s : State} {d n : Nat} (start : ¬ near s d) :
    within s n ↔ ∃ (p : List Move) (m : Move) (r : Nat),
      outside s d p ∧ near (run s p) (d+1) ∧ near (step (run s p) m) d ∧
      d ≤ r ∧ p.length + 1 + r ≤ n ∧ within (step (run s p) m) r := by
  constructor
  · rintro ⟨w,l,g⟩
    obtain ⟨p,m,q,rfl,o,a⟩ := first start g
    have before : ¬ near (run s p) d := by simpa using o p.length (Nat.le_refl _)
    obtain ⟨b,e⟩ := exact_entry before a
    rw [run_append] at g
    have v : within (step (run s p) m) q.length := ⟨q,Nat.le_refl _,g⟩
    refine ⟨p,m,q.length,o,b,a,?_,?_,v⟩
    · exact Nat.le_of_not_lt (fun lt => e _ lt (project v))
    · rw [List.length_append,List.length_cons] at l
      omega
  · rintro ⟨p,m,r,_,_,_,_,l,q,hq,g⟩
    exact ⟨p ++ m :: q, by rw [List.length_append,List.length_cons]; omega,
      by rw [run_append]; exact g⟩

set_option maxHeartbeats 4000000 in
theorem palette_closed : ∀ m : Move, ∀ i : Site, 36 ≤ i.val →
    36 ≤ (src m i).val ∧ side (src m i) = side i := by decide +kernel

/-- Centre-only computations can safely predict the time of a crossing. -/
theorem same_near {s t : State} (agree : ∀ i : Site, 36 ≤ i.val → s i = t i)
    {d : Nat} (h : near s d) : near t d := by
  obtain ⟨w,l,a,f,g,r⟩ := h
  refine ⟨w,l,a,f,g,?_⟩
  have eq : ∀ i : Site, 36 ≤ i.val → run s w i = run t w i := by
    clear r l
    induction w generalizing s t with
    | nil => exact agree
    | cons m w ih =>
      exact ih (s:=step s m) (t:=step t m)
        (fun i hi => agree (src m i) (palette_closed m i hi).1)
  intro i hi ha
  exact (eq i hi).symm.trans (r i hi ha)

/-- Keep a cheaper arrival whenever the entire crossing state agrees.
The replacement prefix need not itself be a first crossing. -/
theorem reuse {s : State} {p q : List Move} {n : Nat}
    (same : run s p = run s q) (cheap : q.length ≤ p.length)
    (h : within (run s p) (n - p.length)) :
    within (run s q) (n - q.length) := by
  rw [← same]
  exact weaken h (by omega)

end Fto.Lower.GlobalGate
