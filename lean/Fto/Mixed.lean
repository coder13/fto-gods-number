import Fto.Fold
import Fto.Exceptions
import Fto.ReturnComplete
import Fto.SharedRoutes
import Fto.Multi

namespace Fto.Mixed
open Projection Physical Physical.KeyBatch Fibre Coverage

/-- The one residual in the folded (11,10) transfer, in native site order. -/
def residual : State := readSite
  0x2b2a282a2b2724262528272b27282a252924262429292526191d1c181b1a23201f1e2221060507020300040102070104050600030705030106020400

theorem residual32 : within residual 32 := by
  let i : Fin SharedRoutes.starts.count := ⟨4042,by decide⟩
  have e : ∀ j, residual j = Sliced.lane SharedRoutes.starts.start i.val j := by decide +kernel
  rw [funext e]
  exact SharedRoutes.start32 i

/-- A complete key, or a pointwise hit on a valid partial list.
The latter needs just the bit at the actual shift. -/
def Hit22 (t : State) :=
  (∃ x ∈ ReturnUnion.reached, ∃ a : Block, run (keyState x.1 x.2) (turns a) = t) ∨
  ∃ s p db, Multi.AtShift s p t ∧ Multi.Valid s db ∧
    (Multi.intersection p.1 db).testBit p.2.val = false

theorem hit {t} (h : Hit22 t) : within t 22 := by
  rcases h with ⟨x,hx,a,rfl⟩ | ⟨s,p,db,shift,valid,zero⟩
  · exact ReturnUnion.listedShifts x hx a
  apply Classical.byContradiction
  intro bad
  exact Bool.false_ne_true (zero.symm.trans (Multi.necessary valid shift bad))

def transferred (s : State) :=
  s = residual ∨ ∃ w : List Move, w.length ≤ 10 ∧ Orbit.From Hit22 (run s w)

theorem transfer32 {s} (h : transferred s) : within s 32 := by
  rcases h with rfl | ⟨w,hw,ho⟩
  · exact residual32
  exact prepend (Orbit.expand (fun _ => hit) _ ho) (by omega)

/-- Distances refer to actual paths in the physical projection. -/
def reachesIn (b : Side) (s : State) (k : Nat) :=
  ∃ j n, n ≤ k ∧ Path n (canon (b,s)) (target j)

def ten (b : Side) (s : State) := reachesIn b s 10 ∧ ¬reachesIn b s 9

def compare (B : State → Prop) :=
  ∀ s, legal s → ¬reachesIn false s 10 → ¬reachesIn true s 9 →
    Orbit.From Replay.representative s ∨
      ∃ b, B b ∧ ∃ a : Symmetry.Index, sameBase s (Symmetry.act a b)

def rows (B : State → Prop) :=
  ∀ b, B b → (∀ j, b j < 60) ∧ ∀ r : Symmetry.Rotation, ∀ i : Fin 960,
    transferred (join (Symmetry.act (r,0) b) (Fold.canonicalCorner i))

theorem mixed {B} (census : compare B) (check : rows B) {s} (hs : legal s)
    (h : ¬reachesIn false s 10) (g : ¬reachesIn true s 9) : within s 32 := by
  rcases census s hs h g with direct | ⟨b,hb,a,matchBase⟩
  · exact weaken (Replay.exceptions s direct) (by decide)
  exact Fold.expand hs (check b hb).1 (fun r i => transfer32 ((check b hb).2 r i)) a matchBase

private theorem swapLegal {s : State} (hs : legal s) : legal (Orbit.act 5 s) := by
  obtain ⟨w,rfl⟩ := hs
  refine ⟨w.map (Orbit.mv 5),?_⟩
  rw [Orbit.equiv, show Orbit.act 5 solved = solved from funext
    (by decide +kernel : ∀ i, Orbit.act 5 solved i = solved i)]

private theorem swapSide (b s k) : reachesIn (!b) (Orbit.act 5 s) k ↔ reachesIn b s k := by
  have eq : canon (b,s) = canon (!b,Orbit.act 5 s) :=
    sameClass.mpr (.frame 5 b s)
  unfold reachesIn
  rw [eq]

/-- A path-specific alternative to a uniform 22-turn bound on selected
labels. Only the (10,10) branch needs a separate two-sided argument.
The one-order census and the transfer evidence are explicit premises. -/
theorem reduce32 {B} (census : compare B) (check : rows B)
    (base : ∀ j b t, legal t → canon (b,t) = target j → within t 23)
    (both : ∀ s, legal s → ten false s → ten true s → within s 32) : upper 32 := by
  intro s hs
  have near (b : Side) (h : reachesIn b s 9) : within s 32 := by
    obtain ⟨j,n,hn,path⟩ := h
    obtain ⟨w,hw,endpt⟩ := realize path b s rfl
    exact prepend (base j b _ (legal_run hs w) endpt) (by omega)
  by_cases a : reachesIn false s 9
  · exact near _ a
  by_cases b : reachesIn true s 9
  · exact near _ b
  by_cases x : reachesIn false s 10
  · by_cases y : reachesIn true s 10
    · exact both s hs ⟨x,a⟩ ⟨y,b⟩
    apply RawOrbit.undo hs (.change 5 (.start rfl))
    exact mixed census check (swapLegal hs) (fun h => y ((swapSide true s 10).mp h))
      (fun h => a ((swapSide false s 9).mp h))
  exact mixed census check hs x b

end Fto.Mixed
