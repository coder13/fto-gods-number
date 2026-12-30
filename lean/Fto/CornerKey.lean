import Fto.Templates

namespace Fto.Physical
open Projection Algebra Coverage

-- An oriented state may have a rotated solved frame.
def framed (s : State) := ∃ r w, run (Orbit.frame r) w = s

theorem toFrame {t : State} (h : oriented t) : framed t := by
  obtain ⟨s,hs,ho⟩ := h
  induction ho with
  | start h =>
    obtain ⟨w,hw⟩ := hs
    have eq : Orbit.frame 0 = solved := funext (by decide +kernel : ∀ i, Orbit.frame 0 i = solved i)
    exact ⟨0,w, by rw [eq,hw,h]⟩
  | @change v k _ ih =>
    obtain ⟨r,w,rfl⟩ := ih
    refine ⟨Orbit.rot k r, w.map (Orbit.mv k), ?_⟩
    rw [Orbit.equiv, show Orbit.act k (Orbit.frame r) = _ from funext (Orbit.correct k r)]

theorem framed_run {s : State} (hs : framed s) (w : Word) : framed (run s w) := by
  obtain ⟨r,v,rfl⟩ := hs
  exact ⟨r,v ++ w,run_append ..⟩

private def cornerFrame : Nat → Word
  | 1 => [0, 9, 5, 10, 0, 9]
  | 2 => [0, 13, 2, 9, 0, 13]
  | 3 => [0, 10, 1, 13, 0, 10]
  | 4 => [0, 2, 1, 10, 8, 10]
  | 5 => [0, 1, 8, 13, 8, 2]
  | 6 => [0, 5, 2, 13, 8, 13]
  | 7 => [0, 1, 5, 9, 8, 9]
  | 8 => [0, 2, 9, 10, 8, 2]
  | 9 => [0, 5, 10, 13, 8, 5]
  | 10 => [0, 1, 13, 9, 8, 1]
  | 11 => [0, 1, 0, 10, 8, 9]
  | _ => []

set_option maxHeartbeats 5000000

private theorem same_run {s t : State} (h : Fibre.sameCorners s t) (w : Word) :
    Fibre.sameCorners (run s w) (run t w) := by
  have c : ∀ m (i : Site), i.val < 24 → (src m i).val < 24 := by decide +kernel
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih => exact ih (fun i hi => h _ (c m i hi))

theorem framedCorners {t : State} (h : framed t) : ∃ w, Fibre.sameCorners (run solved w) t := by
  obtain ⟨r,w,rfl⟩ := h
  have f : ∀ r : Fin 12, ∀ i : Site, i.val < 24 →
      run solved (cornerFrame r.val) i = Orbit.frame r i := by decide +kernel
  refine ⟨cornerFrame r.val ++ w,?_⟩
  rw [run_append]
  exact same_run (f r) w

theorem matchCorners {t : State} (h : framed t) (d : Edge) :
    ∃ a : Block, a.length ≤ 11 ∧ eWord a = d ∧ Fibre.sameCorners (run solved (turns a)) t := by
  obtain ⟨v,hv⟩ := framedCorners h
  obtain ⟨a,hlen,hp,he⟩ := Cursor.adjust [] v d
  refine ⟨a,hlen,he,fun q hq => Eq.trans ?_ (hv q hq)⟩
  obtain ⟨r,hr,i,rfl⟩ := cornerSites q hq
  have ha := Cursor.correct solved ([] ++ turns a) i
  have hw := Cursor.correct solved v i
  unfold Cursor.fromSolved at hp
  rw [hp] at ha
  rcases (show r = 0 ∨ r = 1 by omega) with rfl|rfl
  · exact ha.1.trans hw.1.symm
  · exact ha.2.1.trans hw.2.1.symm

theorem back_run (s : State) (a : Block) : run (run s (turns (back a))) (turns a) = s := by
  induction a generalizing s with
  | nil => rfl
  | cons m a ih =>
    rw [back,turns,List.map_append,run_append]
    have inv : ∀ m i, src (inverse (move m)) (src (move m) i) = i := by decide +kernel
    have undoStep (t : State) : step (step t (move (undo m))) (move m) = t := by
      rw [undo_inverse]
      exact funext fun i => congrArg t (inv m i)
    change run (step (step (run s (turns (back a))) (move (undo m))) (move m)) (turns a) = s
    rw [undoStep,ih]

def shiftedRings (b t : State) (d : Edge) := ∀ r f i,
  t (ringSite r f i) = b (ringSite r f (i + offset d f))

/-- Strip off the entire corner arrangement, with a prescribed ring shift.
    What is left to vary is exactly the opposite centre colouring. -/
theorem strip {b t : State} {d : Edge} (h : framed t) (hs : shiftedRings b t d) :
    ∃ s, framed s ∧ Fibre.sameCorners s solved ∧
      (∀ r f i, s (ringSite r f i) = b (ringSite r f i)) ∧
      ∃ a : Block, a.length ≤ 11 ∧ eWord a = d ∧ run s (turns a) = t := by
  obtain ⟨a,hl,he,hc⟩ := matchCorners h d
  let s := run t (turns (back a))
  have ha : run s (turns a) = t := back_run _ _
  refine ⟨s,framed_run h _,?_,?_,a,hl,he,ha⟩
  · have h' := same_run hc (turns (back a))
    unfold turns at h'
    rw [run_back] at h'
    exact fun i hi => (h' i hi).symm
  · intro r f i
    obtain ⟨j,hj⟩ := (by decide +kernel : ∀ x y : Trit, ∃ z, z + x = y) (offset d f) i
    have h' := hs r f j
    rw [← ha,turns,rings,he,hj] at h'
    exact h'

end Fto.Physical
