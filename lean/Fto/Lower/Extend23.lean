import Fto.Lower.Neighbor
import Fto.Lower.UniversalJoin

/-! The boundary of a distance ball suffices for closure. The test must
cover all exact 23 states, possibly via symmetries, not a sample of them. -/
namespace Fto.Lower.Extend23

def Boundary (s : State) := legal s ∧ within s 23 ∧ ¬ within s 22

theorem direct {s : State} (h : within s 23) (m : Move)
    (no : ¬ within (step s m) 23) :
    ¬ within s 22 ∧ within (step s m) 24 :=
  ⟨fun h22 => no (neighbor_within h22 m), neighbor_within h m⟩

theorem otherDirection {s : State} {m : Move} (h : within (step s m) 22) :
    within (step s (inverse m)) 23 := by
  rw [← double_step]
  exact neighbor_within h m

theorem legalStep {s : State} (hs : legal s) (m : Move) : legal (step s m) :=
  legal_run hs [m]

/-- Any counterexample yields an exact 24 counterexample one turn outside
the ball. Conversely a complete boundary check proves the global bound. -/
theorem closure : upper 23 ↔ ∀ s, Boundary s → ∀ m, within (step s m) 23 := by
  constructor
  · exact fun h s b m => h _ (legalStep b.1 m)
  intro test s hs
  obtain ⟨w,rfl⟩ := hs
  have start : within solved 23 :=
    ⟨[], by decide, 0, funext (by change ∀ i, solved i = solved (Fin.ofNat 60 (readSite (frameRow 0) i)); decide +kernel)⟩
  suffices ∀ x : State, legal x → within x 23 → within (run x w) 23 from
    this solved ⟨[],rfl⟩ start
  induction w with
  | nil => exact fun _ _ h => h
  | cons m w ih =>
    intro x hx hw
    apply ih _ (legalStep hx m)
    by_cases h : within x 22
    · exact neighbor_within h m
    · exact test x ⟨hx,hw,h⟩ m

theorem witness (no : ¬ upper 23) :
    ∃ s m, Boundary s ∧ legal (step s m) ∧ within (step s m) 24 ∧
      ¬ within (step s m) 23 := by
  classical
  apply Classical.byContradiction
  intro none
  apply no
  rw [closure]
  intro s b m
  exact Classical.byContradiction fun bad =>
    none ⟨s,m,b,legalStep b.1 m,neighbor_within b.2.1 m,bad⟩

/-- Both ends of any concrete scramble are covered by the same negative
checker. No assumption about the original 23-turn path is needed. -/
theorem certify {s : State} (hs : legal s) (yes : within s 24)
    {K : Type} (key : State → K)
    (invariant : ∀ k x, key (Orbit.act k x) = key x)
    (stored : K → Prop)
    (built : ∀ w ∈ UniversalJoin.rightWords, stored (key (run solved w)))
    (initial : ¬stored (key s))
    (absent : ∀ t, LiftedFrames.Labels s t → ∀ w ∈ MixedCount.entries 11,
      ¬stored (key (run t w))) :
    within s 24 ∧ ¬within s 23 ∧ ¬upper 23 :=
  ⟨yes,UniversalJoin.exclude23 key invariant stored built hs initial absent⟩

#print axioms closure
#print axioms witness
#print axioms certify
end Fto.Lower.Extend23
