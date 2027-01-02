import FullBPhysical
import Fto.Lower.LegalEdges

/-! Physical checkerboard keys on arbitrary legal anchors.
    The tip/edge faithfulness argument is from Family215.lean. -/
namespace Fto.Construct23.BOrbitKey
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap

set_option maxRecDepth 100000
set_option maxHeartbeats 0

private theorem bounded_run : ∀ (w : List Move) (s : State), bounded s → bounded (run s w) := by
  intro w
  induction w with
  | nil => exact fun _ hs => hs
  | cons m w ih => exact fun s hs => ih (step s m) (fun j => hs (src m j))

def tipTag (s : State) (i : Fto.Algebra.Tip) :=
  (s (Fto.Algebra.tipSite 0 i), s (Fto.Algebra.tipSite 1 i))

/-- The two stickers identify the tip on every legal physical state. -/
theorem tipTag_injective {s : State} (hs : legal s) :
    Function.Injective (tipTag s) := by
  have start : Function.Injective (tipTag solved) := by
    intro i j h
    exact (by decide +kernel : ∀ i j : Fto.Algebra.Tip, tipTag solved i = tipTag solved j → i = j) i j h
  have closed : ∀ m : Move, ∀ i : Fto.Algebra.Tip,
      ∃ j : Fto.Algebra.Tip,
        src m (Fto.Algebra.tipSite 0 i) = Fto.Algebra.tipSite 0 j ∧
        src m (Fto.Algebra.tipSite 1 i) = Fto.Algebra.tipSite 1 j := by
    decide +kernel
  have inj : ∀ (m : Move) (i j : Fto.Algebra.Tip),
      src m (Fto.Algebra.tipSite 0 i) = src m (Fto.Algebra.tipSite 0 j) → i = j := by
    decide +kernel
  obtain ⟨w,hw⟩ := hs
  rw [← hw]
  suffices ∀ (w : List Move) (x : State), Function.Injective (tipTag x) →
      Function.Injective (tipTag (run x w)) from this w solved start
  intro w
  induction w with
  | nil => exact fun _ h => h
  | cons m w ih =>
    intro x hx
    apply ih (step x m)
    intro i j he
    obtain ⟨a,ha,hb⟩ := closed m i
    obtain ⟨b,hc,hd⟩ := closed m j
    simp only [tipTag, step, ha,hb,hc,hd] at he
    have hab : a = b := hx he
    exact inj m i j (by rw [ha,hc,hab])

/-- Checkerboard endpoint equality on any legal colored state is faithful:
    corners determine the tip permutation and the distinct physical edge
    labels determine the four trits. -/
theorem legal_key {s : State} (hs : legal s) {u v : List Fto.Algebra.Shift} :
    run s (u.map Fto.Algebra.move) = run s (v.map Fto.Algebra.move) ↔
      Fto.Algebra.cWord u = Fto.Algebra.cWord v ∧
      Fto.Algebra.eWord u = Fto.Algebra.eWord v := by
  constructor
  · intro h
    have oi : ∀ e d : Fto.Algebra.Edge,
        (∀ f, Fto.Algebra.offset e f = Fto.Algebra.offset d f) → e = d := by
      decide +kernel
    have ring_index : ∀ f : Fin 4, ∀ i : Fin 3,
        ∃ j : Fin 12, Fto.Lower.LegalEdges.site j = Fto.Algebra.ringSite 0 f i := by
      decide +kernel
    have edge_inj := Fto.Lower.LegalEdges.legal_injective hs
    constructor
    · funext i
      apply tipTag_injective hs
      apply Prod.ext
      · have q := congrFun h (Fto.Algebra.tipSite 0 i)
        simpa only [tipTag, Fto.Algebra.tips] using q
      · have q := congrFun h (Fto.Algebra.tipSite 1 i)
        simpa only [tipTag, Fto.Algebra.tips] using q
    · apply oi
      intro f
      have q := congrFun h (Fto.Algebra.ringSite 0 f 0)
      simp only [Fto.Algebra.rings] at q
      obtain ⟨i,hi⟩ := ring_index f (0 + Fto.Algebra.offset (Fto.Algebra.eWord u) f)
      obtain ⟨j,hj⟩ := ring_index f (0 + Fto.Algebra.offset (Fto.Algebra.eWord v) f)
      rw [← hi, ← hj] at q
      have hij : i = j := edge_inj q
      have hsite := hi.symm.trans ((congrArg Fto.Lower.LegalEdges.site hij).trans hj)
      have rinj : ∀ f : Fin 4, ∀ i j : Fin 3,
          Fto.Algebra.ringSite 0 f i = Fto.Algebra.ringSite 0 f j → i = j := by
        decide +kernel
      simpa using (rinj f _ _ hsite)
  · rintro ⟨hc,he⟩
    exact Fto.Algebra.sameRun hc he s

theorem orbit5_solved : Fto.Orbit.act 5 solved = solved := by
  funext i
  exact (by decide +kernel : ∀ j : Site, Fto.Orbit.act 5 solved j = solved j) i

theorem legal_orbit5 {s : State} (hs : legal s) : legal (Fto.Orbit.act 5 s) := by
  obtain ⟨w,rfl⟩ := hs
  refine ⟨w.map (Fto.Orbit.mv 5), ?_⟩
  calc
    _ = run (Fto.Orbit.act 5 solved) (w.map (Fto.Orbit.mv 5)) := by rw [orbit5_solved]
    _ = _ := (Fto.Orbit.equiv 5 solved w).symm

theorem bounded_legal {s : State} (hs : legal s) : bounded s := by
  obtain ⟨w,rfl⟩ := hs
  exact bounded_run w solved (by unfold bounded; decide +kernel)

/-- The same faithful pair key applies to the other checkerboard. -/
theorem b_legal_key {s : State} (hs : legal s) {u v : List Fto.Algebra.Shift} :
    run s (u.map bmove) = run s (v.map bmove) ↔
      Fto.Algebra.cWord u = Fto.Algebra.cWord v ∧
        Fto.Algebra.eWord u = Fto.Algebra.eWord v := by
  have bs := bounded_legal hs
  have ba := bounded_legal (legal_orbit5 hs)
  have bu : bounded (run (Fto.Orbit.act 5 s) (u.map Fto.Algebra.move)) :=
    bounded_run _ _ ba
  have bv : bounded (run (Fto.Orbit.act 5 s) (v.map Fto.Algebra.move)) :=
    bounded_run _ _ ba
  rw [← legal_key (legal_orbit5 hs)]
  constructor
  · intro h
    have hh := congrArg (Fto.Orbit.act 5) h
    rw [← transport s bs u, ← transport s bs v, act_twice _ bu, act_twice _ bv] at hh
    exact hh
  · intro h
    rw [← transport s bs u, ← transport s bs v, h]

end Fto.Construct23.BOrbitKey
