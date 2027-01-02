import GuardColoredTransport

/-! Mixed-piece certificates preserving only a selected side. -/
namespace Fto.Construct23.GuardSliceWords
open Fto Fto.Construct23.TraceCapacity Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardSideCodec

/-- The tail can move edges and opposite-side centers. Only the actual
    colors on the selected side have to be preserved. -/
def keepsSide (p : Slice) (u v : List Move) : Prop :=
  ∀ i : Fin 12, run solved u (pull v (slot p.side i)) =
    run solved u (slot p.side i)

/-- A side-only test on the word's induced permutation. It is independent
    of all unrestricted pieces and permits repeated colors. -/
def stable (p : Slice) (v : List Move) : Prop :=
  ∀ i : Fin 12, p.colors (idxWord p.side v i) = p.colors i

theorem stable_iff (p : Slice) (s : State) (v : List Move) (hs : sliceMatch p s) :
    stable p v ↔ sliceMatch p (run s v) := by
  have h (i : Fin 12) : run s v (slot p.side i) =
      p.colors (idxWord p.side v i) := by
    rw [read_pull, idxWord_correct, hs]
  constructor
  · intro hv i
    exact (h i).trans (hv i)
  · intro hv i
    exact (h i).symm.trans (hv i)

theorem keepsSide_iff (p : Slice) (u v : List Move)
    (hu : sliceMatch p (run solved u)) : keepsSide p u v ↔ stable p v := by
  rw [stable_iff p _ v hu]
  constructor
  · intro hv i
    rw [read_pull, hv i]
    exact hu i
  · intro hv i
    have h := hv i
    rw [read_pull] at h
    exact h.trans (hu i).symm

theorem slice_append (p : Slice) (u v : List Move)
    (hu : sliceMatch p (run solved u)) (hv : keepsSide p u v) :
    sliceMatch p (run solved (u ++ v)) := by
  intro i
  rw [run_append, read_pull, hv i]
  exact hu i

theorem certificate (p : Slice) (u v : List Move) (k : Nat)
    (hu : sliceMatch p (run solved u)) (hv : keepsSide p u v)
    (cost : u.length + v.length ≤ k) :
    legal (run solved (u ++ v)) ∧ sliceMatch p (run solved (u ++ v)) ∧
      within (run solved (u ++ v)) k := by
  refine ⟨⟨_,rfl⟩,slice_append p u v hu hv,back (u ++ v),?_,?_⟩
  · simpa only [back_length, List.length_append] using cost
  · rw [run_back]
    exact Fto.Construct23.GuardSelectedCornerFamily.goal_solved

theorem idxWord_append (b : Bool) (u v : List Move) (i : Fin 12) :
    idxWord b (u ++ v) i = idxWord b u (idxWord b v i) := by
  induction u with
  | nil => rfl
  | cons m u ih => simp only [List.cons_append, idxWord, ih]

/-- A final charged move may restore the side after the shared tail.
    The intermediate state need not match the selected slice. -/
theorem certificate_final (p : Slice) (u v : List Move) (m : Move) (k : Nat)
    (hu : sliceMatch p (run solved u))
    (guard : ∀ i : Fin 12,
      p.colors (idxWord p.side v (idx p.side m i)) = p.colors i)
    (cost : u.length + v.length + 1 ≤ k) :
    legal (run solved ((u ++ v) ++ [m])) ∧
      sliceMatch p (run solved ((u ++ v) ++ [m])) ∧
      within (run solved ((u ++ v) ++ [m])) k := by
  have h : stable p (v ++ [m]) := by
    intro i
    rw [idxWord_append]
    exact guard i
  have hv := (keepsSide_iff p u (v ++ [m]) hu).mpr h
  have hc : u.length + (v ++ [m]).length ≤ k := by
    simp only [List.length_append, List.length_cons, List.length_nil] 
    omega
  simpa only [List.append_assoc] using certificate p u (v ++ [m]) k hu hv hc

/-- A physical target equal to a checked mixed-piece replay inherits its
    charged bound. The equality includes all unrestricted pieces. -/
theorem target_of_replay (s : State) (p : Slice) (u v : List Move) (k : Nat)
    (eq : s = run solved (u ++ v))
    (hu : sliceMatch p (run solved u)) (hv : keepsSide p u v)
    (cost : u.length + v.length ≤ k) :
    legal s ∧ sliceMatch p s ∧ within s k := by
  rw [eq]
  exact certificate p u v k hu hv cost

/-- A global bound follows if the mixed-piece replay family covers every
    accessed legal target. The access and replay costs are charged separately. -/
theorem upper_of_slice_replays
    (supply : ∀ s, legal s → ∃ w : List Move, w.length ≤ 2 ∧
      ∃ a : Symmetry.Index, ∃ p : Slice, ∃ u v : List Move,
        Symmetry.act a (run s w) = run solved (u ++ v) ∧
        sliceMatch p (run solved u) ∧ keepsSide p u v ∧
        u.length + v.length ≤ 21) : upper 23 := by
  intro s hs
  obtain ⟨w,hw,a,p,u,v,he,hu,hv,hc⟩ := supply s hs
  have ht := Fto.Construct23.SymmetryLegalTransfer.paired_transfer (legal_run hs w) a 21
  have h := (certificate p u v 21 hu hv hc).2.2
  rw [← he] at h
  exact prepend (ht.2 h) (by omega)

#print axioms certificate_final
#print axioms stable_iff
#print axioms keepsSide_iff
#print axioms upper_of_slice_replays
#print axioms slice_append
#print axioms certificate
#print axioms target_of_replay
end Fto.Construct23.GuardSliceWords
