import FixedBodyCriterion
import SymmetryLegalTransfer
import ArrivalUnion

/-! Charged alternatives for the solved-body corner bank. -/
namespace Fto.Construct23.GuardCornerRoutes
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion
open Fto.Construct23.SymmetryLegalTransfer

def destination (i : Fin 11520) : State := join solved (corner i)

structure Bank where
  word : Fin 11520 → Option (List Move)
  replay : ∀ i w, word i = some w → goal (run (destination i) w)

/-- A route must match the full physical body and corner, and charge
    both the entrance and the particular bank entry. -/
def hit (b : Bank) (s : State) (pre : List Move) (n : Nat) : Prop :=
  ∃ i w, run s pre = destination i ∧ b.word i = some w ∧ pre.length + w.length ≤ n

def covered (b : Bank) (pres : List (List Move)) (s : State) (n : Nat) : Prop :=
  ∃ pre ∈ pres, hit b s pre n

theorem hit_solved {b : Bank} {s : State} {pre : List Move} {n : Nat}
    (h : hit b s pre n) : within s n := by
  obtain ⟨i,w,eq,hw,hc⟩ := h
  exact ⟨pre ++ w, by simpa only [List.length_append] using hc,
    by rw [run_append,eq]; exact b.replay i w hw⟩

theorem covered_solved {b : Bank} {ps : List (List Move)} {s : State} {n : Nat}
    (h : covered b ps s n) : within s n := by
  obtain ⟨pre,_,hp⟩ := h
  exact hit_solved hp

/-- For legal states the physical full equality can be checked by the
    base and the unique legal corner coordinate. -/
theorem hit_parts (b : Bank) (s : State)
    (pre : List Move) (n : Nat) :
    hit b s pre n ↔ sameBase (run s pre) solved ∧
      ∃ i w, sameCorners (run s pre) (corner i) ∧
        b.word i = some w ∧ pre.length + w.length ≤ n := by
  constructor
  · rintro ⟨i,w,eq,hw,hc⟩
    refine ⟨?_,i,w,?_,hw,hc⟩
    · intro p hp
      rw [eq]
      unfold destination join
      have hn : ¬ p.val < 24 := by omega
      simp only [hn, ↓reduceIte]
    · intro p hp
      rw [eq]
      unfold destination join
      simp only [hp, ↓reduceIte]
  · rintro ⟨hb,i,w,hc,hw,hn⟩
    exact ⟨i,w,reconstruct hb hc,hw,hn⟩

/-- Symmetry is free only after legality and full-state transport. The
    selected entrance and bank word are both charged in the transported frame. -/
theorem transported_hit {b : Bank} {s : State} (hs : legal s)
    (a : Symmetry.Index) (pre : List Move) (n : Nat)
    (h : hit b (Symmetry.act a s) pre n) : within s n :=
  (paired_transfer hs a n).2 (hit_solved h)

/-- Exact residual criterion for this bank and the supplied entrances.
    It is not a criterion for arbitrary solutions. -/
theorem residual (b : Bank) (ps : List (List Move)) (s : State) (n : Nat) :
    ¬ covered b ps s n ↔ ∀ pre ∈ ps, ¬ hit b s pre n := by
  constructor
  · intro h pre hp hh
    exact h ⟨pre,hp,hh⟩
  · intro h ⟨pre,hp,hh⟩
    exact h pre hp hh

theorem enlarge {b : Bank} {ps qs : List (List Move)} {s : State} {n : Nat}
    (h : covered b ps s n) : covered b (ps ++ qs) s n := by
  obtain ⟨p,hp,hh⟩ := h
  exact ⟨p,List.mem_append.mpr (Or.inl hp),hh⟩

/-- A supplied family of symmetry frames and entrances gives a sufficient
    global criterion. The remaining obligation is the physical fit in one
    frame, with the actual bank cost, for every legal state. -/
theorem upper_of_routes (b : Bank) (ps : Symmetry.Index → List (List Move))
    (supply : ∀ s, legal s → ∃ a : Symmetry.Index,
      covered b (ps a) (Symmetry.act a s) 23) : upper 23 := by
  intro s hs
  obtain ⟨a,ha⟩ := supply s hs
  exact (paired_transfer hs a 23).2 (covered_solved ha)

/-- In each transported frame the exact remaining obligation is a
    base/corner match and a budgeted bank entry. No claim of exclusion
    for routes outside the supplied bank is implied. -/
theorem transported_residual (b : Bank) (ps : Symmetry.Index → List (List Move))
    (s : State) (n : Nat) :
    (¬ ∃ a, covered b (ps a) (Symmetry.act a s) n) ↔
      ∀ a pre, pre ∈ ps a →
        ¬ (sameBase (run (Symmetry.act a s) pre) solved ∧
          ∃ i w, sameCorners (run (Symmetry.act a s) pre) (corner i) ∧
            b.word i = some w ∧ pre.length + w.length ≤ n) := by
  constructor
  · intro h a pre hp hf
    exact h ⟨a,pre,hp,(hit_parts b _ pre n).mpr hf⟩
  · intro h ⟨a,pre,hp,hh⟩
    exact h a pre hp ((hit_parts b _ pre n).mp hh)

#print axioms upper_of_routes
#print axioms transported_residual
#print axioms hit_solved
#print axioms hit_parts
#print axioms transported_hit
#print axioms residual
end Fto.Construct23.GuardCornerRoutes
