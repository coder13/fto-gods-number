import Fto.Lower.GlobalPivot

/-! Triangle checkpoints for exact FTO search. The third vertex costs
one extra turn, which can be recovered at a labelled join. -/
namespace Fto.Lower.GlobalPivot

def Triangle (P : State → Prop) : Prop :=
  ∀ x, legal x → ∀ m, P x ∨ P (step x m) ∨ P (step x (inverse m))

/-- A conservative implementation can keep any vertex with a failed local
cover check. This also makes sense outside the edge catalogue. -/
def guarded (P : State → Prop) (x : State) : Prop :=
  P x ∨ ∃ m, ¬ P (step x m) ∧ ¬ P (step x (inverse m))

theorem guardedCover (P) : Triangle (guarded P) := by
  intro x _ m
  by_cases h : P (step x m)
  · exact .inr (.inl (.inl h))
  by_cases h' : P (step x (inverse m))
  · exact .inr (.inr (.inl h'))
  exact .inl (.inr ⟨m,h,h'⟩)

private theorem flip {m : Move} {v : List Move} (h : normal (m :: v)) :
    normal (inverse m :: v) := by
  intro p a b q eq
  cases p with
  | nil =>
    simp only [List.nil_append,List.cons.injEq] at eq
    obtain ⟨rfl,rfl⟩ := eq
    have same : ∀ i j, allow (inverse i) j = allow i j := by decide +kernel
    rw [same]
    exact h [] m b q rfl
  | cons t r =>
    simp only [List.cons_append,List.cons.injEq] at eq
    exact h (m :: r) a b q (by rw [List.cons_append,eq.2])

private theorem twice (x : State) (m : Move) :
    step (step x m) m = step x (inverse m) := by
  have h := undo_step (step (step x m) m) m
  rw [triple_step] at h
  exact h.symm

theorem triangleCover {P} (tri : Triangle P) : Cover P 1 := by
  intro x hx
  rcases tri x hx 0 with h|h|h
  · exact ⟨[], by decide, h⟩
  · exact ⟨[0], by decide, h⟩
  · exact ⟨[inverse 0], by decide, h⟩

/-- A solution missing both ordinary cuts can be split at the opposite
vertex. Both halves must use the same move at their shared boundary. -/
def Joined (P : State → Prop) (a b : Nat) (x : State) : Prop :=
  ∃ (u v : List Move) (m : Move), u.length ≤ a ∧ v.length ≤ b ∧
    P (step (run x u) m) ∧ normal (m :: v) ∧
    ¬ P (run x u) ∧ ¬ P (step (step (run x u) m) m) ∧
    goal (run (step (run x u) m) (m :: v))

theorem compress {P a b x} (h : Joined P a b x) : within x (a + 1 + b) := by
  obtain ⟨u,v,m,hu,hv,_,_,_,_,sol⟩ := h
  refine ⟨u ++ inverse m :: v, ?_, ?_⟩
  · rw [List.length_append,List.length_cons]; omega
  · rw [run_append]
    change goal (run (step (run x u) (inverse m)) v)
    rw [← twice]
    exact sol

private theorem splitAt {P a b x} (tri : Triangle P) (hx : legal x)
    (s : List Move) (len : s.length = a + 1 + b) (sol : goal (run x s)) (hn : normal s) :
    Via P a (1+b) x ∨ Via P (a+1) b x ∨ Joined P a b x := by
  let u := s.take a
  have hu : u.length = a := by simp only [u,List.length_take]; omega
  have eq : u ++ s.drop a = s := List.take_append_drop _ _
  cases hd : s.drop a with
  | nil =>
    have := congrArg List.length hd
    rw [List.length_drop,List.length_nil] at this
    omega
  | cons m v =>
    rw [hd] at eq
    have hv := congrArg List.length eq
    rw [List.length_append,List.length_cons] at hv
    rw [← eq,run_append] at sol
    by_cases h : P (run x u)
    · exact .inl ⟨u,by omega,h,m::v,by rw [List.length_cons]; omega,sol⟩
    by_cases h' : P (step (run x u) m)
    · right; left
      refine ⟨u ++ [m], by simp; omega, ?_⟩
      rw [run_append]
      exact ⟨h',v,by omega,sol⟩
    · right; right
      have hit := ((tri _ (legal_run hx u) m).resolve_left h).resolve_left h'
      have tail : normal (m :: v) := by
        intro p i j q e
        exact hn (u ++ p) i j q (by rw [List.append_assoc,← e,eq])
      refine ⟨u,v,inverse m,by omega,by omega,hit,flip tail,h,?_⟩
      have inv : ∀ t, inverse (inverse t) = t := by decide +kernel
      change ¬ P (step (step (run x u) (inverse m)) (inverse m)) ∧
        goal (run (step (step (run x u) (inverse m)) (inverse m)) v)
      rw [twice,inv]
      exact ⟨h',sol⟩

theorem spare {P a b x} (tri : Triangle P) (hx : legal x)
    (h : within x (a + 1 + b)) : Via P (a+1) (1+b) x := by
  obtain ⟨t,ht,goalT⟩ := h
  obtain ⟨s,hs,eq,hn⟩ := normalize x t
  have sol : goal (run x s) := eq.symm ▸ goalT
  by_cases len : s.length = a + 1 + b
  · rcases splitAt tri hx s len sol hn with ⟨u,hu,p,w⟩|⟨u,hu,p,w⟩|⟨u,v,m,hu,hv,p,_,_,_,w⟩
    · exact ⟨u,by omega,p,w⟩
    · exact ⟨u,hu,p,weaken w (by omega)⟩
    · refine ⟨u ++ [m],by simp; omega,?_⟩
      rw [run_append]
      exact ⟨p,m::v,by rw [List.length_cons]; omega,w⟩
  · exact short (triangleCover tri) (by omega) (by omega) hx ⟨s,by omega,sol⟩

theorem exactSearch {P a b x} (tri : Triangle P) (ha : 0 < a) (hx : legal x) :
    within x (a+1+b) ↔ Via P a (1+b) x ∨ Via P (a+1) b x ∨ Joined P a b x := by
  constructor
  · rintro ⟨t,ht,goalT⟩
    obtain ⟨s,hs,eq,hn⟩ := normalize x t
    have sol : goal (run x s) := eq.symm ▸ goalT
    by_cases len : s.length = a + 1 + b
    · exact splitAt tri hx s len sol hn
    · left
      cases a with
      | zero => omega
      | succ n => exact spare (a:=n) tri hx ⟨s,by omega,sol⟩
  · rintro (h|h|h)
    · exact weaken (sound h) (by omega)
    · exact sound h
    · exact compress h

theorem twentyTwo {P x} (tri : Triangle P) (hx : legal x)
    (h : within x 22) : Via P 11 12 x :=
  spare (a:=10) (b:=11) tri hx h

theorem twentyThree {P x} (tri : Triangle P) (hx : legal x) :
    within x 23 ↔ Via P 11 12 x ∨ Via P 12 11 x ∨ Joined P 11 11 x :=
  exactSearch (a:=11) (b:=11) tri (by decide) hx

/-- If a twelve-turn tail immediately reaches a second checkpoint, put
the intervening turn in the prefix and store only the shorter tail. -/
def Crossing (P : State → Prop) (x : State) : Prop :=
  ∃ (u v : List Move) (m : Move), u.length ≤ 11 ∧ v.length = 11 ∧
    P (run x u) ∧ ¬ P (step (run x u) m) ∧ normal (m :: v) ∧
    goal (run (run x u) (m :: v))

theorem filtered {P x} (tri : Triangle P) (hx : legal x) :
    within x 23 ↔ Via P 12 11 x ∨ Crossing P x ∨ Joined P 11 11 x := by
  constructor
  · intro sol
    rcases (twentyThree tri hx).mp sol with ⟨u,hu,p,w,hw,g⟩|h|h
    · obtain ⟨s,hs,eq,hn⟩ := normalize (run x u) w
      have gs : goal (run (run x u) s) := eq.symm ▸ g
      by_cases short : s.length ≤ 11
      · exact .inl ⟨u,by omega,p,s,short,gs⟩
      cases s with
      | nil => simp at short
      | cons m v =>
        rw [List.length_cons] at hs short
        by_cases q : P (step (run x u) m)
        · left
          refine ⟨u ++ [m],by simp; omega,?_⟩
          rw [run_append]
          exact ⟨q,v,by omega,gs⟩
        exact .inr (.inl ⟨u,v,m,hu,by omega,p,q,hn,gs⟩)
    · exact .inl h
    · exact .inr (.inr h)
  · rintro (h|⟨u,v,m,hu,hv,p,_,_,g⟩|h)
    · exact sound h
    · exact (twentyThree tri hx).mpr (.inl ⟨u,hu,p,m::v,by simp [hv],g⟩)
    · exact compress h

theorem safeSearch (P) {x} (hx : legal x) :
    within x 23 ↔ Via (guarded P) 12 11 x ∨ Crossing (guarded P) x ∨
      Joined (guarded P) 11 11 x :=
  filtered (guardedCover P) hx

#print axioms safeSearch
#print axioms twentyTwo
#print axioms twentyThree
end Fto.Lower.GlobalPivot
