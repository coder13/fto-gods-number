import Fto.ScanFibre
import Fto.RowKernelBridge
import Fto.DeepRows
import Fto.StickerBridge

namespace Fto.Physical.CheckedFibre
open Algebra Uniform Transposed Refinement SingleSide DeepUniform Coverage KeyBatch

/-- Bit k is positive evidence that all shifts of this key cost at most 22.
A witness table can leave any number of bits unset. -/
structure Database where
  flags : Colours → Nat
  norm : Normalizers
  sound : ∀ y (k : RingId), (flags y).testBit k.val = true → solves (k,y)

def missed (db : Database) (q : Route) (y : Colours) (e : Lift) : Bool :=
  (q.choices e).all fun w => !(db.flags (db.norm w y)).testBit (q.shape e).val

def mask (db : Database) (q : Route) (y : Colours) : Nat :=
  ((List.finRange 81).filter (missed db q y)).foldr
    (fun e v => v ||| (1 <<< e.val)) 0

private theorem marked (e : Lift) (xs : List Lift) (he : e ∈ xs) :
    (xs.foldr (fun a v => v ||| (1 <<< a.val)) (0 : Nat)).testBit e.val = true := by
  induction xs with
  | nil => simp at he
  | cons x xs ih =>
    rw [List.foldr_cons,Nat.testBit_or]
    rcases List.mem_cons.mp he with rfl | m
    · simp [Nat.testBit_shiftLeft]
    rw [ih m,Bool.true_or]

theorem maskSound (db : Database) (q : Route) : Sound db.norm (mask db) q := by
  apply fromDatabase db.flags db.sound
  exact fun _ e h => marked e _ (List.mem_filter.mpr ⟨List.mem_finRange _,h⟩)

/-- Each refinement is scoped to its own entrance plan. A checked capture
can be empty. The list of refinement words may likewise be empty. -/
structure Packet (db : Database) (u : State) where
  seeds : List Colours
  ys : List Colours
  plan : Plan
  key : Colours → Nat
  hits : List Captured.Pair
  report : ScanFibre.Report seeds ys plan key hits
  words : List Route
  real : ∀ q ∈ words, Realizes (start u) db.norm q

variable {db : Database} {u : State}

def Clears (packet : Packet db u) : Prop :=
  ∀ j z, (z ∘ CornerSpan.forward j,j) ∈ packet.hits → ∀ r,
    remaining packet.words (mask db) packet.plan (CornerSpan.fixedPerm j)
      (CornerSpan.action r) z = 0

/-- A surviving bit may be covered by a literal solution in the chosen
frame or any symmetry image of such a solution. -/
def Fallback (packet : Packet db u) (direct : State → Prop) : Prop :=
  ∀ j z, (z ∘ CornerSpan.forward j,j) ∈ packet.hits → ∀ r (e : Lift),
    let k := CornerSpan.fixedPerm j
    let a := CornerSpan.action r
    let s := start u (input packet.plan k a z) (inverseCorner k a) e
    (remaining packet.words (mask db) packet.plan k a z).testBit e.val = true →
      legal s → Orbit.From direct s

inductive Accepted (db : Database) (direct : State → Prop) (u : State) : Prop
  | short (p : Packet db u)
      (cert : Uniform.Covers (CornerSpan.table p.seeds) db.norm)
      (routes : DeepShort.Routes (CornerSpan.table p.seeds) p.plan (start u) db.norm)
      (clear : Clears p)
  | full (p : Packet db u)
      (cert : AllShapes.Certified (CornerSpan.table p.seeds) db.norm)
      (routes : AllShapes.Routes (CornerSpan.table p.seeds) p.plan (start u) db.norm)
      (last : Fallback p direct)

theorem sound {direct : State → Prop} (words : ∀ s, direct s → within s 32)
    (ok : Accepted db direct u) : Fibre32 u := by
  cases ok with
  | short p cert routes clear =>
    exact ScanFibre.short p.report cert routes
      (fun q h => ⟨p.real q h,maskSound db q⟩) clear
  | full p cert routes last =>
    let t := CornerSpan.table p.seeds
    apply ofStarts (t := t) (state := start u) (CornerSpan.decode p.seeds u)
    intro x c e hs
    rcases splitPair (exactTable t) p.plan x c with ⟨d,hd,out⟩ | ⟨j,z,hz,r,hx,hc⟩
    · exact AllShapes.escaped32 cert routes hd out e hs
    change t.cornerInv c = inverseCorner (t.fixed j) (t.rotation r) at hc
    rw [hx,hc] at hs ⊢
    let k := t.fixed j
    let a := t.rotation r
    cases bit : (remaining p.words (mask db) p.plan k a z).testBit e.val with
    | false =>
      exact cleared32 (fun q h => ⟨p.real q h,maskSound db q⟩) p.plan k a z e bit hs
    | true =>
      obtain ⟨mem,live⟩ := captured (ScanFibre.scatterRows p.seeds p.key) hz
      exact Orbit.expand words _ (last j z (ScanFibre.complete p.report mem live) r e bit hs)

open ProductGraph BitDownhill

/-- All finite checks in one implication. The descent worker needs only
the row kernel. The terminal bound is an explicit independent premise. -/
theorem finish {p : BitDownhill.Table} (l : large p)
    {m : Move → Network} {g : Gen → Network}
    (v : ∀ c a, Verified c a (combined m g c a))
    (down : ∀ c, RowKernel.scan p (RowKernel.combined m g) c = true)
    (phase : StickerBridge.stickerPhaseTwo)
    {direct : State → Prop} (words : ∀ s, direct s → within s 32)
    {done : C → Nat} (cover : ∀ c, covered (p c) c (done c) = true)
    (plans : ∀ q : Slot, (done (row q)).testBit (col q).val = true →
      Accepted db direct ((concrete (clipped p)).rep q)) :
    ∀ w, StickerBridge.solvable (StickerBridge.play StickerBridge.start w) 32 :=
  (StickerBridge.upper_iff _).mp (mask32 l v (fun c => rowTransfer (down c))
    (fun j _ => Trapezoid.base (StickerBridge.phase_transfer phase) j)
    (fun q h => sound words (plans q h)) cover)

end Fto.Physical.CheckedFibre
