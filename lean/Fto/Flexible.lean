import Fto.Multi
import Fto.CheckedFibre

namespace Fto.Multi
open Algebra Shell Coverage

/-- A route has an actual entrance word, a base, a shift of the base
and a collection of reference solutions. The budget is shared by all
three parts. Each reference may have its own radius and solution length. -/
def RouteAt (s : State) (bound : Nat) : Prop :=
  ∃ (u : Word) (base : State) (p : Coord) (balls : List Pair.Ball),
    AtShift base p (run s u) ∧
    (∀ a ∈ balls, ∃ n, within (run base (turns a.1)) n ∧
      u.length + a.2.val + n ≤ bound) ∧
    (intersection p.1 balls).testBit p.2.val = false

theorem routeAt {s : State} {bound : Nat} (h : RouteAt s bound) : within s bound := by
  obtain ⟨u,base,p,balls,atShift,valid,covered⟩ := h
  apply Classical.byContradiction
  intro bad
  suffices (intersection p.1 balls).testBit p.2.val = true by simp [covered] at this
  apply (intersectionBit balls p.1 p.2).mpr
  intro a ha
  cases hit : (Pair.net p.1 a.1).testBit (addr a.2.val p.2) with
  | false => rfl
  | true =>
    obtain ⟨n,hn,cost⟩ := valid a ha
    obtain ⟨w,hl,hc,he⟩ := Pair.fromBall HA.valid a.1 p.1 a.2 p.2 hit
    have eq := unique atShift (realizes base p (a.1 ++ w) hc he)
    rw [turns,List.map_append,run_append] at eq
    have hlast := via _ hn w (k := a.2.val) ⟨w,hl,rfl,rfl⟩
    rw [turns,← eq] at hlast
    exact False.elim (bad (prepend hlast (by omega)))

end Fto.Multi

namespace Fto.Physical.CheckedFibre
open SingleSide ProductGraph BitDownhill Projection

/-- One level of reuse only. A referenced deep slot needs its own packet
whose residuals were settled independently of this rule. No pair of
unresolved packets can point to each other to escape verification. -/
inductive Alternative (db : Database) (direct : State → Prop) (d : Slot → Fin 11)
    (s : State) : Prop
  | word (h : direct s)
  | route (h : Multi.RouteAt s 32)
  | transfer (hs : legal s) (side : Side) (q : Slot)
      (eq : canon (side,s) = (concrete d).atSlot q)
      (ok : (ProductGraph.budget d q).val ≤ 9 ∨ Accepted db direct ((concrete d).rep q))

theorem alternative {db : Database} {direct : State → Prop} {d : Slot → Fin 11}
    (next : Downhill d) (phase : StickerBridge.stickerPhaseTwo)
    (words : ∀ s, direct s → within s 32) :
    ∀ s, Alternative db direct d s → within s 32 := by
  intro s h
  cases h with
  | word h => exact words s h
  | route h => exact Multi.routeAt h
  | transfer hs b q eq ok =>
    rcases ok with low | done
    · obtain ⟨j,n,hn,path⟩ := shallow (descend next) q low
      obtain ⟨w,hw,hit⟩ := realize path b s eq
      have base := Trapezoid.base (StickerBridge.phase_transfer phase) j
      change n ≤ (ProductGraph.budget d q).val at hn
      exact prepend (base _ _ (legal_run hs w) hit) (by omega)
    · exact SingleSide.deep hs eq (sound words done)

theorem flexibleFinish {db : Database} {p : BitDownhill.Table} (l : large p)
    {m : Move → Network} {g : Gen → Network}
    (v : ∀ c a, Verified c a (combined m g c a))
    (down : ∀ c, RowKernel.scan p (RowKernel.combined m g) c = true)
    (phase : StickerBridge.stickerPhaseTwo)
    {direct : State → Prop} (words : ∀ s, direct s → within s 32)
    {done : C → Nat} (cover : ∀ c, BitDownhill.covered (p c) c (done c) = true)
    (plans : ∀ q : Slot, (done (row q)).testBit (col q).val = true →
      Accepted db (Alternative db direct (clipped p)) ((concrete (clipped p)).rep q)) :
    ∀ w, StickerBridge.solvable (StickerBridge.play StickerBridge.start w) 32 :=
  finish l v down phase (alternative (fromRows l v (fun c => rowTransfer (down c))) phase words)
    cover plans

end Fto.Physical.CheckedFibre
