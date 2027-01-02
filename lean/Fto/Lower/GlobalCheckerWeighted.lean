import Fto.Lower.GlobalCheckerSwap
import Fto.Pair
import Fto.HA

/-! A 13+10 / 14+9 certificate for an entire checkerboard block.
Only the 32 ten-turn tails require a test at radius nine. -/
namespace Fto.Lower.GlobalCheckerWeighted
open Fto Fto.Algebra Fto.Shell

def clears (d : List Shift) : Prop :=
  ∀ p ∈ Shell.tails, (Pair.net p.1 d).testBit (addr 9 p.2) = true

-- Each ten-turn tail may use a different fourteen-turn entry.
theorem weightedMany {s : State} (hs : within s 13)
    (cover : ∀ p ∈ Shell.tails, ∃ d : List Shift,
      within (run s (d.map move)) 14 ∧ (Pair.net p.1 d).testBit (addr 9 p.2) = true)
    (w : List Shift) : within (run s (w.map move)) 23 := by
  rcases sparse HA.valid w with h | ⟨v,hl,hc,he⟩
  · obtain ⟨p,hp,hc,he⟩ := h
    obtain ⟨d,hd,hit⟩ := cover p hp
    obtain ⟨v,hl,hc',he'⟩ := Pair.fromBall HA.valid d p.1 9 p.2 hit
    have hc'' : cWord (d ++ v) = cWord w := hc'.trans hc.symm
    have he'' : eWord (d ++ v) = eWord w := he'.trans he.symm
    rw [← sameRun hc'' he'',List.map_append,run_append]
    exact via _ hd v (k:=9) ⟨v,hl,rfl,rfl⟩
  · exact via s hs w (k:=10) ⟨v,hl,hc,he⟩

theorem weighted {s : State} (d : List Shift) (hs : within s 13)
    (hd : within (run s (d.map move)) 14) (ok : clears d)
    (w : List Shift) : within (run s (w.map move)) 23 :=
  weightedMany hs (fun p hp => ⟨d, hd, ok p hp⟩) w

theorem frameBound (r : Fin 12) (u : List Move) (n : Nat) (hu : u.length ≤ n) :
    within (run (Fto.Orbit.frame r) u) n := by
  refine ⟨Fto.Lower.undo u, ?_, ?_⟩
  · rw [Fto.Lower.undo_length]
    exact hu
  · rw [Fto.Lower.run_undo]
    exact ⟨r, rfl⟩

theorem aligned (r t : Fin 12) (u v : List Move) (d w : List Shift)
    (hu : u.length ≤ 13) (hv : v.length ≤ 14)
    (eq : run (run (Fto.Orbit.frame r) u) (d.map move) =
      run (Fto.Orbit.frame t) v) (ok : clears d) :
    within (run (run (Fto.Orbit.frame r) u) (w.map move)) 23 := by
  have hs : within (run (Fto.Orbit.frame r) u) 13 :=
    frameBound r u 13 hu
  have ht : within (run (run (Fto.Orbit.frame r) u) (d.map move)) 14 := by
    rw [eq]
    exact frameBound t v 14 hv
  exact weighted d hs ht ok w

def clearsTwo (d e : List Shift) : Prop :=
  ∀ p ∈ Shell.tails, (Pair.net p.1 d).testBit (addr 9 p.2) = true ∨
    (Pair.net p.1 e).testBit (addr 9 p.2) = true

theorem alignedTwo (r t u : Fin 12) (a b c : List Move) (d e w : List Shift)
    (ha : a.length ≤ 13) (hb : b.length ≤ 14) (hc : c.length ≤ 14)
    (hd : run (run (Fto.Orbit.frame r) a) (d.map move) = run (Fto.Orbit.frame t) b)
    (he : run (run (Fto.Orbit.frame r) a) (e.map move) = run (Fto.Orbit.frame u) c)
    (ok : clearsTwo d e) :
    within (run (run (Fto.Orbit.frame r) a) (w.map move)) 23 := by
  apply weightedMany (frameBound r a 13 ha) _ w
  intro p hp
  rcases ok p hp with h | h
  · refine ⟨d, ?_, h⟩
    rw [hd]
    exact frameBound t b 14 hb
  · refine ⟨e, ?_, h⟩
    rw [he]
    exact frameBound u c 14 hc

def clearsList (ds : List (List Shift)) : Prop :=
  ∀ p ∈ Shell.tails, ∃ d ∈ ds, (Pair.net p.1 d).testBit (addr 9 p.2) = true

theorem weightedList {s : State} (ds : List (List Shift)) (hs : within s 13)
    (valid : ∀ d ∈ ds, within (run s (d.map move)) 14)
    (ok : clearsList ds) (w : List Shift) :
    within (run s (w.map move)) 23 := by
  apply weightedMany hs _ w
  intro p hp
  obtain ⟨d,hd,hit⟩ := ok p hp
  exact ⟨d,valid d hd,hit⟩

end Fto.Lower.GlobalCheckerWeighted
