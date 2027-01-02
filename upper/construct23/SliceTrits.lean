import SelectedTritLink

/-! Classify all B trits compatible with the literal slice at the frozen
entrance and exit. -/
namespace Fto.Construct23.SliceTrits
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.WeakSliceFiber
open Fto.Construct23.WeakSliceCore

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def canonical (e : Edge) : List Shift :=
  (List.finRange 4).flatMap fun f =>
    if offset e f = 0 then [] else
      [Fin.ofNat 8 (f.val + (if offset e f = 1 then 0 else 4))]

theorem canonical_trit : ∀ e, eWord (canonical e) = e := by decide +kernel

def fits (e : Edge) : Prop := inSlice (state ((canonical e).map bmove))
instance (e : Edge) : Decidable (fits e) := by
  unfold fits inSlice
  infer_instance

def compatible : List Edge := (List.finRange 81).filter fun e => decide (fits e)



private theorem rings_cover : ∀ j : Fin 12, ∃ f : Fin 4, ∃ i : Fin 3, slot j = bRing f i := by
  decide +kernel

private theorem exit_slots : ∀ j : Fin 12, ∃ k : Fin 12, pull tail (slot j) = slot k := by
  decide +kernel

/-- General physical projection rule. Each selected site, pulled back
    through the exit, must be on a B trit ring. No assumption of distinct
    colours is needed. -/
theorem read_on_rings {J : Type} (s : State) (head exit : List Move)
    (p : J → Site)
    (hp : ∀ j, ∃ f : Fin 4, ∃ i : Fin 3, pull exit (p j) = bRing f i)
    (u v : List Shift) (he : eWord u = eWord v) (j : J) :
    run s (head ++ (u.map bmove ++ exit)) (p j) =
      run s (head ++ (v.map bmove ++ exit)) (p j) := by
  obtain ⟨f,i,hi⟩ := hp j
  simp only [run_append]
  rw [read_pull (run (run s head) (u.map bmove)) exit (p j),
    read_pull (run (run s head) (v.map bmove)) exit (p j), hi,
    WeakSliceCore.rings, WeakSliceCore.rings, he]

/-- With a finite canonical trit table, any literal projection satisfying
    the ring hypothesis can be classified without enumerating B words. -/
theorem classify {J : Type} (s : State) (head exit : List Move)
    (p : J → Site) (colors : J → Nat)
    (hp : ∀ j, ∃ f : Fin 4, ∃ i : Fin 3, pull exit (p j) = bRing f i)
    (v : List Shift) :
    (∀ j, run s (head ++ (v.map bmove ++ exit)) (p j) = colors j) ↔
      (∀ j, run s (head ++ ((canonical (eWord v)).map bmove ++ exit)) (p j) =
        colors j) := by
  have eq := read_on_rings s head exit p hp v (canonical (eWord v))
    (canonical_trit _).symm
  exact ⟨fun h j => (eq j).symm.trans (h j),
    fun h j => (eq j).trans (h j)⟩

/-- Charge the entire B action once, retaining both arbitrary physical
    boundaries. This works for every trit and repeated colours. -/
theorem priced_projection {J : Type} (r : Fin 12) (head exit : List Move)
    (p : J → Site) (colors : J → Nat)
    (hp : ∀ j, ∃ f : Fin 4, ∃ i : Fin 3, pull exit (p j) = bRing f i)
    (v : List Shift)
    (fit : ∀ j, run (frame r) (head ++ ((canonical (eWord v)).map bmove ++ exit))
      (p j) = colors j) :
    legal (run (frame r) (head ++ (v.map bmove ++ exit))) ∧
      (∀ j, run (frame r) (head ++ (v.map bmove ++ exit)) (p j) = colors j) ∧
      within (run (frame r) (head ++ (v.map bmove ++ exit)))
        (head.length + 11 + exit.length) := by
  obtain ⟨u, hu, he⟩ := eleven v
  have eq : run (frame r) (head ++ (u.map bmove ++ exit)) =
      run (frame r) (head ++ (v.map bmove ++ exit)) := by
    simp only [run_append]
    rw [he _ (bounded_run _ (frame_bounded r) head)]
  have goal_fit := (classify (frame r) head exit p colors hp v).mpr fit
  refine ⟨legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal
    (frame_goal r)) _, goal_fit, ?_⟩
  refine ⟨ArrivalUnion.back (head ++ (u.map bmove ++ exit)), ?_, ?_⟩
  · rw [ArrivalUnion.back_length]
    simp only [List.length_append, List.length_map]
    omega
  · rw [← eq, ArrivalUnion.undo]
    exact frame_goal r

/-- The literal twelve-site projection depends only on the B trit. -/
theorem slice_read (u v : List Shift) (he : eWord u = eWord v) (j : Fin 12) :
    state (u.map bmove) (slot j) = state (v.map bmove) (slot j) := by
  have hp : ∀ j : Fin 12, ∃ f : Fin 4, ∃ i : Fin 3,
      pull tail (slot j) = bRing f i := by
    intro k
    obtain ⟨l,hl⟩ := exit_slots k
    obtain ⟨f,i,hi⟩ := rings_cover l
    exact ⟨f,i,hl.trans hi⟩
  exact read_on_rings (frame 1) head tail slot hp u v he j

theorem slice_iff (v : List Shift) :
    inSlice (state (v.map bmove)) ↔ fits (eWord v) := by
  have eq (j : Fin 12) := slice_read v (canonical (eWord v))
    (canonical_trit _).symm j
  exact ⟨fun h j => (eq j).symm.trans (h j), fun h j => (eq j).trans (h j)⟩

theorem compatible_list : compatible = [6] := by
  decide +kernel

theorem fits_iff (e : Edge) : fits e ↔ e = 6 := by
  have mem : e ∈ compatible ↔ fits e := by
    simp [compatible]
  rw [← mem, compatible_list]
  simp

theorem selected_trit : eWord controlShifts = 6 := by decide +kernel

/-- Among all B words between this physical head and tail, exactly the
selected trit can lie in the named slice. -/
theorem slice_exact (v : List Shift) :
    inSlice (state (v.map bmove)) ↔ eWord v = eWord controlShifts := by
  rw [slice_iff, fits_iff, selected_trit]

/-- The full slice intersection of this entrance/B/exit family is priced. -/
theorem slice_bound (v : List Shift) (h : inSlice (state (v.map bmove))) :
    legal (state (v.map bmove)) ∧ within (state (v.map bmove)) 16 := by
  have hw := (slice_exact v).mp h
  obtain ⟨c, hc⟩ := complete_trit v hw
  rw [← hc]
  exact covered _ (middle_onB c)

/-- The complete intersection of the fixed entrance/B/exit family with
    the literal slice is the indexed 11,520-state family. -/
theorem intersection (s : State) :
    (∃ v : List Shift, state (v.map bmove) = s ∧ inSlice s) ↔
      ∃ c : Shell.Index, state (middle c) = s := by
  constructor
  · rintro ⟨v, hv, hs⟩
    have h : inSlice (state (v.map bmove)) := hv ▸ hs
    obtain ⟨c, hc⟩ := complete_trit v ((slice_exact v).mp h)
    exact ⟨c, hc.trans hv⟩
  · rintro ⟨c, hc⟩
    exact ⟨word c, hc, hc ▸ middle_slice c⟩

/-- Access is charged before applying the fixed-slice certificate.
    This requires a physical match, including all unselected pieces. -/
theorem access_to_slice {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index)
    (h : ∃ v : List Shift, state (v.map bmove) = Symmetry.act a (run s w) ∧
      inSlice (state (v.map bmove))) : within s (w.length + 16) := by
  obtain ⟨v, hv, hi⟩ := h
  apply SelectedTritLink.access hs w a
  exact ⟨v, (slice_exact v).mp hi, hv⟩

theorem access_23 {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (hw : w.length ≤ 7)
    (h : ∃ v : List Shift, state (v.map bmove) = Symmetry.act a (run s w) ∧
      inSlice (state (v.map bmove))) : within s 23 :=
  weaken (access_to_slice hs w a h) (by omega)

#print axioms read_on_rings
#print axioms classify
#print axioms priced_projection
#print axioms slice_read
#print axioms slice_exact
#print axioms slice_bound
#print axioms intersection
#print axioms access_23
end Fto.Construct23.SliceTrits
