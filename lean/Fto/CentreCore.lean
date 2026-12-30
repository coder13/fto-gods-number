import Fto.ProductGraph
import Fto.CentreData

namespace Fto.Physical.ProductGraph.CentreGraph
open Projection CentreData

set_option maxRecDepth 8192
set_option maxHeartbeats 12000000

/-- Sites 36–44 and 51–53, in that order. The low three bits of each
byte after subtracting 36 are the native colour index. -/
def site (i : Fin 12) : Site := Fin.ofNat 60 (36 + i.val + (i.val / 9)*6)
def index (j : Site) := j.val - 36 - (j.val / 51)*6

private theorem inv : ∀ i, index (site i) = i.val := by decide +kernel
private theorem onto : ∀ j, centre false j → ∃ i, site i = j := by decide +kernel

def data (c : C) : Nat := Nat.mod (Nat.shiftRight reps (Nat.mul 96 c.val)) 79228162514264337593543950336
def colour (x i : Nat) := Nat.mod (Nat.add 4 (Nat.shiftRight x (Nat.mul 8 i))) 8
def state (c : C) (j : Site) := 36 + colour (data c) (index j)

theorem small (c : C) : Small (state c) := by
  intro j
  have h : colour (data c) (index j) < 8 := Nat.mod_lt _ (by decide)
  unfold state
  omega

private def decode : Nat → Nat → List Gen
  | 0, _ => []
  | n+1, x => if x = 0 then [] else Fin.ofNat 5 (x-1) :: decode n ((x-1)/5)

abbrev Action := Fin 288
def word (k : Action) := decode 12 ((words >>> (32*k.val)) % (2^32))

private def addr : List Gen → Site → Site
  | [], j => j
  | k::w, j => addr w (Orbit.pos (gen k) j)
private def rename : List Gen → Nat → Nat
  | [], x => x
  | k::w, x => Orbit.col (gen k) (rename w x)

private theorem read (w : List Gen) (s : State) (j : Site) :
    transform w s j = rename w (s (addr w j)) := by
  induction w generalizing j with
  | nil => rfl
  | cons k w ih => exact congrArg (Orbit.col (gen k)) (ih _)

private def action (k : Action) :=
  Nat.mod (Nat.shiftRight actions (Nat.mul 80 k.val)) 1208925819614629174706176
private def moveData (m : Move) :=
  Nat.mod (Nat.shiftRight moves (Nat.mul 48 m.val)) 281474976710656
private def nibble (a i : Nat) := Nat.mod (Nat.shiftRight a (Nat.mul 4 i)) 16
private def pos (a i : Nat) : Fin 12 := ⟨Nat.mod (nibble a i) 12,Nat.mod_lt _ (by decide)⟩
private def relabel (a x : Nat) := nibble a (Nat.add 12 x)

private theorem moved : ∀ m i, src m (site i) = site (pos (moveData m) i.val) := by
  decide +kernel

private theorem actionsOK : ∀ k : Action,
    (∀ i, addr (word k) (site i) = site (pos (action k) i.val)) ∧
    (∀ x : Fin 8, rename (word k) (36+x.val) = 36 + relabel (action k) x.val) := by
  decide +kernel

def code (c : C) (m : Move) :=
  Nat.mod (Nat.shiftRight turns (Nat.mul 20 (Nat.add (Nat.mul 16 c.val) m.val))) 1048576
def dest (z : Nat) : C := Fin.ofNat 1396 (Nat.mod z 2048)
def sym (z : Nat) : Action := Fin.ofNat 288 (Nat.shiftRight z 11)

private def test (x y a b : Nat) (i : Fin 12) : Prop :=
  colour y i.val = relabel a (colour x (pos b (pos a i.val).val).val)
private instance (x y a b : Nat) (i : Fin 12) : Decidable (test x y a b i) :=
  Nat.decEq _ _

def check (c : C) (m : Move) : Bool :=
  decide (∀ i, test (data c) (data (dest (code c m))) (action (sym (code c m))) (moveData m) i)

theorem sound {c m} (h : check c m = true) :
    sameCentre false (state (dest (code c m))) (transform (word (sym (code c m))) (step (state c) m)) := by
  intro j hj
  obtain ⟨i,rfl⟩ := onto _ hj
  have t := of_decide_eq_true h i
  let k := sym (code c m)
  rw [read, (actionsOK k).1,step,moved,state,state,inv,inv]
  exact (congrArg (36 + ·) t).trans ((actionsOK k).2 ⟨_,Nat.mod_lt _ (by decide : 0 < 8)⟩).symm

theorem start : sameCentre false (state 0) solved := by
  intro j hj
  obtain ⟨i,rfl⟩ := onto _ hj
  exact (by decide +kernel : ∀ i, state 0 (site i) = solved (site i)) i

/-- Separate declarations limit the memory used by kernel reduction.
The last block repeats 12 initial rows using Fin.ofNat. -/
def block (k : Nat) : Bool :=
  decide (∀ i : Fin 64, ∀ m, check (Fin.ofNat 1396 (64*k+i.val)) m = true)

end Fto.Physical.ProductGraph.CentreGraph
