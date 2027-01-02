import Fto.Lower.Batch

/-! A projected cover with radius r guarantees all starts with at least
2r spare moves. Long paths can use the same reduction at favorable cuts. -/
namespace Fto.Lower.GlobalPivot

def Via (P : State → Prop) (front tail : Nat) (x : State) : Prop :=
  ∃ u : List Move, u.length ≤ front ∧ P (run x u) ∧ within (run x u) tail

def Cover (P : State → Prop) (r : Nat) : Prop :=
  ∀ s, legal s → ∃ v : List Move, v.length ≤ r ∧ P (run s v)

theorem sound {P : State → Prop} {a b : Nat} {x : State} (via : Via P a b x) :
    within x (a + b) := by
  obtain ⟨u,hu,_,h⟩ := via
  exact prepend h (Nat.add_le_add_right hu b)

theorem detour {P : State → Prop} {a b : Nat} {x : State}
    (u v w : List Move)
    (hit : P (run (run x u) v)) (sol : goal (run x (u ++ w)))
    (first : u.length + v.length ≤ a) (last : v.length + w.length ≤ b) :
    Via P a b x := by
  refine ⟨u ++ v, by simpa only [List.length_append], ?_, undo v ++ w, ?_, ?_⟩
  · rwa [run_append]
  · rwa [List.length_append,undo_length]
  · rw [run_append,run_append,run_undo,← run_append]
    exact sol

theorem short {P : State → Prop} {r a b : Nat} (cov : Cover P r)
    (ha : r ≤ a) (hb : r ≤ b) {x : State} (hx : legal x)
    (shorter : within x (a - r + (b - r))) : Via P a b x := by
  obtain ⟨s,len,sol⟩ := shorter
  let u := s.take (a-r)
  let w := s.drop (a-r)
  obtain ⟨v,hv,h⟩ := cov _ (legal_run hx u)
  apply detour u v w h
  · simpa only [u,w,List.take_append_drop]
  · simp only [u,List.length_take]; omega
  · simp only [w,List.length_drop]; omega

theorem nineteen {P : State → Prop} (cov : Cover P 2)
    {x : State} (hx : legal x) (h : within x 19) : Via P 9 14 x :=
  short cov (by decide) (by decide) hx h

theorem residual {P : State → Prop} (cov : Cover P 2)
    {x : State} (hx : legal x) (miss : ¬ Via P 9 14 x) :
    ¬ within x 19 := fun h => miss (nineteen cov hx h)

/-- At exact distance 23, every successful split uses both full budgets. -/
theorem tight {x : State} (hard : ¬ within x 22)
    (u v : List Move) (sol : goal (run x (u ++ v)))
    (hu : u.length ≤ 9) (hv : v.length ≤ 14) :
    u.length = 9 ∧ v.length = 14 := by
  have lower : ¬ (u ++ v).length ≤ 22 := fun h => hard ⟨u ++ v,h,sol⟩
  rw [List.length_append] at lower
  omega

theorem sharp {P : State → Prop} {x : State} (hard : ¬ within x 22) :
    Via P 9 14 x ↔ ∃ u v : List Move, u.length = 9 ∧ v.length = 14 ∧
        P (run x u) ∧ goal (run x (u ++ v)) := by
  constructor
  · rintro ⟨u,hu,hp,v,hv,h⟩
    rw [← run_append] at h
    obtain ⟨a,b⟩ := tight hard u v h hu hv
    exact ⟨u,v,a,b,hp,h⟩
  · rintro ⟨u,v,hu,hv,hp,h⟩
    exact ⟨u,by omega,hp,v,by omega,by rwa [← run_append]⟩

#print axioms sound
#print axioms nineteen
#print axioms residual
#print axioms sharp
end Fto.Lower.GlobalPivot
