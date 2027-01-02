import GuardInterleaved

/-! Arbitrarily many independently priced checkerboard segments. -/
namespace Fto.Construct23.ChargedSegments
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion

set_option maxRecDepth 100000
set_option maxHeartbeats 0

/-- A physical checkerboard action and a checked price for that action. -/
structure Segment where
  sideB : Bool
  word : List Shift
  corner : Shell.Index
  edge : Edge
  price : Nat
  small : price < 12
  hit : (Shell.reach corner).testBit (Shell.addr price edge) = true
  corners : cWord word = Shell.perm corner
  edges : eWord word = edge

def Segment.moves (t : Segment) (w : List Shift) : List Move :=
  if t.sideB then w.map bmove else w.map move

noncomputable def Segment.shortWord (t : Segment) : List Shift :=
  Classical.choose (priced t.price t.small t.corner t.edge t.hit)

theorem Segment.short_spec (t : Segment) :
    t.shortWord.length ≤ t.price ∧ cWord t.shortWord = cWord t.word ∧
      eWord t.shortWord = eWord t.word := by
  obtain ⟨hl,hc,he⟩ := Classical.choose_spec (priced t.price t.small t.corner t.edge t.hit)
  exact ⟨hl,hc.trans t.corners.symm,he.trans t.edges.symm⟩

theorem Segment.replace (t : Segment) (s : State) (hs : bounded s) :
    run s (t.moves t.shortWord) = run s (t.moves t.word) := by
  unfold Segment.moves
  cases t.sideB
  · exact Algebra.sameRun t.short_spec.2.1 t.short_spec.2.2 s
  · exact same_run t.short_spec.2.1 t.short_spec.2.2 s hs

def raw (ts : List Segment) : List Move := ts.flatMap (fun t => t.moves t.word)
noncomputable def short (ts : List Segment) : List Move :=
  ts.flatMap (fun t => t.moves t.shortWord)
def cost (ts : List Segment) : Nat := (ts.map Segment.price).sum

theorem short_length (ts : List Segment) : (short ts).length ≤ cost ts := by
  induction ts with
  | nil => simp [short, cost]
  | cons t ts ih =>
    have hl := t.short_spec.1
    have hm : (t.moves t.shortWord).length = t.shortWord.length := by
      unfold Segment.moves
      split <;> simp
    simp only [short, List.flatMap_cons, List.length_append, cost,
      List.map_cons, List.sum_cons] at *
    omega

theorem replace_all (ts : List Segment) (s : State) (hs : bounded s) :
    run s (short ts) = run s (raw ts) := by
  induction ts generalizing s with
  | nil => rfl
  | cons t ts ih =>
    change run s ((t.moves t.shortWord) ++ short ts) =
      run s ((t.moves t.word) ++ raw ts)
    rw [run_append, run_append, t.replace s hs]
    exact ih _ (bounded_run _ hs _)

/-- Every segment is charged in its own physical frame. The head can
    contain arbitrary moves, including moves across checkerboard classes. -/
theorem covered (r : Fin 12) (head : List Move) (ts : List Segment) (n : Nat)
    (budget : head.length + cost ts ≤ n) :
    legal (run (frame r) (head ++ raw ts)) ∧
      within (run (frame r) (head ++ raw ts)) n := by
  have eq : run (frame r) (head ++ short ts) = run (frame r) (head ++ raw ts) := by
    rw [run_append, run_append, replace_all _ _ (bounded_run _ (frame_bounded r) head)]
  refine ⟨legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal (frame_goal r)) _, ?_⟩
  refine ⟨back (head ++ short ts), ?_, ?_⟩
  · rw [back_length, List.length_append]
    have := short_length ts
    omega
  · rw [← eq, ArrivalUnion.undo]
    exact frame_goal r

/-- A fixed exit is charged too. The segment replacement remains valid
    before the exit, even if the exit crosses checkerboard classes. -/
theorem covered_with_exit (r : Fin 12) (head exit : List Move)
    (ts : List Segment) (n : Nat)
    (budget : head.length + cost ts + exit.length ≤ n) :
    legal (run (frame r) (head ++ raw ts ++ exit)) ∧
      within (run (frame r) (head ++ raw ts ++ exit)) n := by
  have eq : run (frame r) (head ++ short ts ++ exit) =
      run (frame r) (head ++ raw ts ++ exit) := by
    rw [run_append, run_append, run_append, run_append,
      replace_all _ _ (bounded_run _ (frame_bounded r) head)]
  refine ⟨legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal (frame_goal r)) _,
    back (head ++ short ts ++ exit), ?_, ?_⟩
  · rw [back_length]
    simp only [List.length_append]
    have := short_length ts
    omega
  · rw [← eq, ArrivalUnion.undo]
    exact frame_goal r

/-- Transport a priced route after an arbitrary charged access word. -/
theorem after_access {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (r : Fin 12) (head : List Move) (ts : List Segment)
    (n : Nat)
    (matchState : Symmetry.act a (run s w) = run (frame r) (head ++ raw ts))
    (budget : w.length + head.length + cost ts ≤ n) : within s n := by
  have hc : head.length + cost ts ≤ head.length + cost ts := Nat.le_refl _
  have h := (covered r head ts _ hc).2
  rw [← matchState] at h
  have h' := (Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a _).2 h
  exact prepend h' (by omega)

#print axioms covered
#print axioms covered_with_exit
#print axioms after_access
end Fto.Construct23.ChargedSegments
