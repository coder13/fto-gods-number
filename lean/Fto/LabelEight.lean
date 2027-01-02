import Fto.Destinations
import Fto.RawOrbit
import Fto.LabelEightTail

namespace Fto.Physical.LabelEight
open Projection Algebra

/-- Index the saved reference words. Several indices can have the same
starting position. The proof does not require minimal words. -/
structure References where
  state : Fin 160324319 → State
  cost : Fin 160324319 → Fin 17

def Valid (r : References) : Prop := ∀ i, within (r.state i) (r.cost i).val

/-- First make a detour of up to five turns, then reach a reference by
restricted moves. Frame changes are free and need not fix the face class. -/
def Early (r : References) (s : State) : Prop :=
  ∃ (u : List Move) (v : List Shift) (i : Fin 160324319),
    u.length ≤ 5 ∧ u.length + v.length + (r.cost i).val ≤ 22 ∧
    Orbit.From (· = r.state i) (run (run s u) (v.map move))

theorem early {r : References} (valid : Valid r) {s : State} (hit : Early r s) :
    within s 22 := by
  obtain ⟨u,v,i,_,bound,reach⟩ := hit
  have last := Orbit.expand (P := (· = r.state i)) (n := (r.cost i).val)
    (by rintro _ rfl; exact valid i) _ reach
  have next : within (run s u) (v.length + (r.cost i).val) :=
    prepend last (by rw [List.length_map]; exact Nat.le_refl _)
  exact prepend next (by omega)

/-- One representative of the label. The 81 variants have the same
tracked centres and differ in their edge names. -/
def seed := run solved [7]
def lift (e : Edge) := variant false [7] e

theorem allEdges {t : State} (h : Same false seed t) :
    ∃ e, sameEdges (lift e) t ∧ ∀ f, sameEdges (lift f) t → f = e := by
  obtain ⟨_,d,hd⟩ := h
  have hit : sameEdges (lift (encode d)) t := by
    intro j hj
    obtain ⟨f,i,hp⟩ := complete false _ ((pullStable false [7] j).1 hj)
    unfold lift
    rw [variantRead _ _ _ _ _ _ hp.symm,decoded]
    exact ((hd j hj f i).mp (by rw [seed,readPull [7],← hp,(cycles _ _ _).2.1])).symm
  exact ⟨_,hit,fun f hf => separate false [7] f _ fun j hj => (hf j hj).trans (hit j hj).symm⟩

def Framed (t : State) := ∃ x, legal x ∧ Orbit.From (· = x) t

/-- External obligation. The initial masks, repairs through five turns,
and identification of all remaining points with the replayed list must
cover every framed completion of these 81 choices. -/
def Covers (r : References) : Prop :=
  ∀ (e : Edge) (t : State), Framed t → sameCentre false seed t → sameEdges (lift e) t →
    Orbit.From (fun y => Early r y ∨ Sliced.LabelEight.listed y) t

theorem finish {r : References} (valid : Valid r) (covers : Covers r)
    {s : State} (hs : legal s) {b : Side} (hit : canon (b,s) = target 8) :
    within s 22 := by
  have rel : Related (b,s) (false,seed) := sameClass.mp hit
  obtain ⟨t,change,eq⟩ := RawOrbit.lift rel hs
  have raw : Same false seed t := eq.symm
  obtain ⟨e,h,_⟩ := allEdges raw
  apply RawOrbit.undo hs change
  apply Orbit.expand _ t (covers e t ⟨s,hs,change⟩ raw.1 h)
  rintro y (first | last)
  · exact early valid first
  · exact Sliced.LabelEight.solved y (.start last)

/-- A single entrance works on the whole raw projection, irrespective of
its untracked edges, other centres and corners. -/
theorem entrance {r : References} (valid : Valid r) (covers : Covers r)
    {b : Side} {u s : State} (hs : legal s) (eq : Same b u s)
    (w : List Move) (hit : canon (b,run u w) = target 8) :
    within s (w.length + 22) := by
  have along : Same b (run u w) (run s w) := by
    clear hit hs
    induction w generalizing u s with
    | nil => exact eq
    | cons m w ih => exact ih (eq.turn m)
  have done := finish valid covers (legal_run hs w)
    ((sameClass.mpr (Related.raw along.symm)).trans hit)
  exact prepend done (Nat.le_refl _)

end Fto.Physical.LabelEight

#print axioms Fto.Physical.LabelEight.allEdges
#print axioms Fto.Physical.LabelEight.entrance
