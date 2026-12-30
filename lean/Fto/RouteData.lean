import Fto.RouteAction

namespace Fto.Physical.RouteData
open Algebra Uniform Refinement DeepUniform RouteAction Coverage KeyBatch

set_option maxHeartbeats 10000000
set_option maxRecDepth 8192

/-- The input is just a choice of 24 relabellings, with candidate tip
permutations. The two inverse laws and colour action are checked once. -/
structure Labels where
  code : Nat
  forward : Nat
  backward : Nat
  reflect : Nat

namespace Labels

def rel (s : Labels) (w : Fin 24) : Symmetry.Relabeling :=
  Fin.ofNat 48 ((s.code >>> (6*w.val)) % 64)
def fwd (s : Labels) (w : Fin 24) := lookup (s.forward >>> (48*w.val))
def rev (s : Labels) (w : Fin 24) := lookup (s.backward >>> (48*w.val))
def mirror (s : Labels) (w : Fin 24) := s.reflect.testBit w.val
def norm (s : Labels) : Normalizers :=
  fun w y => Symmetry.col (0,s.rel w) ∘ y ∘ s.fwd w

def Valid (s : Labels) := ∀ w j,
    s.fwd w (s.rev w j) = j ∧ s.rev w (s.fwd w j) = j ∧
    Symmetry.col (0,s.rel w) (solved (tipSite 0 j)) = solved (tipSite 0 (s.rev w j)) ∧
    Symmetry.col (0,s.rel w) (solved (tipSite 1 (other (s.mirror w) j))) =
      solved (tipSite 1 (s.rev w j))

def perm {s : Labels} (h : s.Valid) (w : Fin 24) : Perm :=
  ⟨s.fwd w,s.rev w,fun i => (h w i).1,fun i => (h w i).2.1⟩

end Labels

structure Entry where
  word : List Move
  budget : word.length ≤ 10
  gather : Nat
  lifts : Nat

namespace Entry

def bits (a : Entry) (e : Lift) := a.lifts >>> (69*e.val)
def shape (a : Entry) (e : Lift) : RingId := Fin.ofNat 27 (a.bits e % 32)
def diff (a : Entry) (e : Lift) : Edge := Fin.ofNat 81 ((a.bits e >>> 5) % 128)
def frame (a : Entry) (e : Lift) : Fin 12 := Fin.ofNat 12 ((a.bits e >>> 12) % 16)
def index (a : Entry) (e : Lift) : Fin 24 := Fin.ofNat 24 ((a.bits e >>> 16) % 32)
def src (a : Entry) (e : Lift) := lookup (a.bits e >>> 21)
def sym (a : Entry) (s : Labels) (e : Lift) : Symmetry.Index :=
  (a.frame e,s.rel (a.index e))
def route (a : Entry) : Route := ⟨a.word,a.budget,lookup a.gather,a.shape,fun e => [a.index e]⟩

def Valid (a : Entry) (s : Labels) (u : State) := ∀ e,
    Family.required .eleven (a.shape e) = true ∧
    Rings u a.route e (a.sym s e) (a.diff e) ∧
    ∀ i, let g := a.sym s e
      source a.route g (tipSite 0 i) = tipSite 0 (a.src e i) ∧
      source a.route g (tipSite 1 i) = tipSite 1 (other (s.mirror (a.index e)) (a.src e i)) ∧
      source a.route g (tipSite 2 i) = tipSite 2 (a.route.d (a.src e i))

variable {s : Labels} {a : Entry} {u : State}

theorem checked (hs : s.Valid) (h : a.Valid s u) : Checked u s.norm a.route := by
  intro e w hw
  obtain rfl : w = a.index e := List.mem_singleton.mp hw
  refine ⟨a.sym s e,Labels.perm hs (a.index e),a.diff e,⟨?_⟩,(h e).2.1,fun _ => rfl⟩
  exact ⟨a.src e,s.mirror (a.index e),(h e).2.2,fun j => (hs (a.index e) j).2.2⟩

theorem enters (hs : s.Valid) (h : a.Valid s u) (x ci e)
    (legalStart : legal (start u x ci e)) :
    Entrance s.norm (start u x ci e) (x ∘ lookup a.gather ∘ ci) :=
  entrance (checked hs h) (h e).1 ⟨a.index e,List.mem_singleton.mpr rfl⟩ legalStart

end Entry

/-- The very same route works for every legal completion of a lift. -/
theorem routes {s : Labels} {u : State} {p : Plan} (t : Table) (hs : s.Valid)
    (cover : ∀ d ∈ p.routes, ∃ a : Entry, lookup a.gather = d ∧ a.Valid s u) :
    DeepShort.Routes t p (start u) s.norm := by
  intro d hd
  obtain ⟨a,rfl,ha⟩ := cover d hd
  exact fun x c e => Entry.enters hs ha x (t.cornerInv c) e

end Fto.Physical.RouteData
