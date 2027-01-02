import Fto.Lower.Batch

/-! A short suffix may replace a longer one on every prefix whose centre
colours pass a test. The comparison uses the induced site permutations,
so it applies to all corner and edge labels at once. -/
namespace Fto.Lower.FamilyWaveDual

structure Rule where
  original : List Move
  shortcut : List Move

def source (w : List Move) (i : Site) : Site :=
  w.foldr src i

theorem run_source (s : State) (w : List Move) (i : Site) :
    run s w i = s (source w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

/-- Applying the shortcut and undoing the longer route must leave
each input colour unchanged. The finite check handles the first 36 sites. -/
def difference (r : Rule) := r.shortcut ++ undo r.original

def valid (r : Rule) : Bool :=
  decide (r.shortcut.length ≤ 10 ∧ r.original.length = 11 ∧
    ∀ i : Site, i.val < 36 → source (difference r) i = i)

def agrees (r : Rule) (s : State) : Prop :=
  ∀ i : Site, 36 ≤ i.val → s (source (difference r) i) = s i

theorem exactTest (r : Rule) (checked : valid r = true) (s : State) :
    agrees r s ↔ run s r.shortcut = run s r.original := by
  have h := of_decide_eq_true checked
  have eq : run s r.shortcut = run s r.original ↔ run s (difference r) = s := by
    rw [difference, run_append]
    constructor
    · intro e
      rw [e,run_undo]
    · intro e
      exact (run_eq _ _ _).mp e |>.trans (by rw [undo_undo])
  rw [eq]
  constructor
  · intro test
    funext i
    rw [run_source]
    by_cases hi : i.val < 36
    · rw [h.2.2 i hi]
    · exact test i (by omega)
  · intro e i _
    exact (run_source s (difference r) i).symm.trans (congrFun e i)

theorem repair (r : Rule) (checked : valid r = true) (s : State)
    (prefixBound : within s 13) (test : agrees r s) :
    within (run s r.original) 23 := by
  rw [← (exactTest r checked s).mp test]
  apply prepend (u := undo r.shortcut) (n := 13)
  · rwa [run_undo]
  · have h : r.shortcut.length ≤ 10 := (of_decide_eq_true checked).1
    rw [undo_length]
    omega

theorem repairBook (rules : List Rule) (ok : rules.all valid = true)
    (r : Rule) (mem : r ∈ rules) (s : State) (bound : within s 13)
    (test : agrees r s) : within (run s r.original) 23 :=
  repair r (List.all_eq_true.mp ok r mem) s bound test

end Fto.Lower.FamilyWaveDual
