import Fto.Lower.Search

/-! Compose partial tree checks. Short hits are assigned to shard zero.
At the split, prefix ranks use floor-divided half-open intervals. -/
namespace Fto.Lower

def owns (total workers i rank : Nat) :=
  i * total / workers ≤ rank ∧ rank < (i+1) * total / workers

theorem owner {total workers rank : Nat} (pos : 0 < workers) (lt : rank < total) :
    ∃ i, i < workers ∧ owns total workers i rank := by
  have cover : ∀ n, rank < n * total / workers → ∃ i, i < n ∧ owns total workers i rank := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      intro top
      by_cases h : rank < n * total / workers
      · obtain ⟨i,l,p⟩ := ih h
        exact ⟨i,Nat.lt_succ_of_lt l,p⟩
      · exact ⟨n,Nat.lt_succ_self _,Nat.le_of_not_lt h,top⟩
  exact cover workers (by rw [Nat.mul_div_cancel_left _ pos]; exact lt)

/-- rank may be any common prefix numbering. At the split it must be in
range and every owned subtree must be checked. out denotes the union of
reported keys, so duplicates and repeated ownership would be harmless. -/
def Slice (pass : Gate) (out : State → Prop) (rank : List Move → Nat)
    (total workers i tail : Nat) : Nat → State → List Move → Prop
  | 0, b, p => rank p < total ∧ (owns total workers i (rank p) → Tree pass out tail b p)
  | split+1, b, p => pass (tail + split + 1) b →
    (i = 0 → ∀ r, b = body (Orbit.frame r) → out (key r p)) ∧
    ∀ m, nextOK p m = true →
      Slice pass out rank total workers i tail split (step b m) (p ++ [m])

theorem join_slices {pass : Gate} {out : State → Prop} {rank : List Move → Nat}
    {total workers tail split : Nat} {b : State} {p : List Move}
    (pos : 0 < workers)
    (checks : ∀ i, i < workers → Slice pass out rank total workers i tail split b p) :
    Tree pass out (tail + split) b p := by
  induction split generalizing b p with
  | zero =>
    obtain ⟨i,l,h⟩ := owner pos (checks 0 pos).1
    exact (checks i l).2 h
  | succ n ih =>
    intro gate
    exact ⟨(checks 0 pos gate).1 rfl,fun m ok => ih fun i l => (checks i l gate).2 m ok⟩

end Fto.Lower
