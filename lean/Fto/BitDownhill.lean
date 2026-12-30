import Fto.Downhill
import Fto.EdgeStep
import Fto.RankPlanes

namespace Fto.Physical.ProductGraph.BitDownhill
open Projection SingleSide RankPlanes

abbrev Width := 2956800
abbrev Network := List (Nat × Nat)
abbrev Table := C → Plane

def Fits (d : Slot → Fin 11) (p : Table) :=
  ∀ q, (p (row q)).read (col q).val = (budget d q).val

/-- The masks select a single edge for all data columns of a successor row.
The last condition is what an independent check of the moved labels must prove. -/
structure Verified (c : C) (m : Move) (w : Network) : Prop where
  valid : BitRoute.valid w = true
  padding : BitRoute.route w (2^Width - 1) = 2^Width - 1
  labels : ∀ q : Slot, row q = c → ∀ j : E,
    (∀ x : Nat, (BitRoute.route w x).testBit (col q).val = x.testBit j.val) →
    Match (EdgeCodec.state j) (edgeAfter q m)

def next (p : Table) (c : C) (m : Move) (w : Network) :=
  Plane.route w (p (CentreGraph.dest (CentreGraph.code c m)))

theorem successor {d p c m w} (h : Fits d p) (v : Verified c m w) (q : Slot)
    (hq : row q = c) :
    ∃ r, canon (false,step ((concrete d).rep q) m) = (concrete d).atSlot r ∧
      (next p c m w).read (col q).val = (budget d r).val := by
  obtain ⟨j,hj,e⟩ := BitRoute.source_lt v.valid v.padding (col q).isLt
  let k : E := ⟨j,hj⟩
  refine ⟨edgeNext q m k,edgeStep d q m k (v.labels q hq k e),?_⟩
  rw [next,read_route e,← h,edgeNext_row,edgeNext_col,hq]

def seeds (c : C) : List Slot → Nat
  | [] => 0
  | q :: qs =>
    (if row q = c then 1 <<< (col q).val else 0) ||| seeds c qs

theorem seed (q : Slot) (qs : List Slot)
    (h : (seeds (row q) qs).testBit (col q).val = true) : q ∈ qs := by
  induction qs with
  | nil => simp [seeds] at h
  | cons r rs ih =>
    rw [seeds,Nat.testBit_or,Bool.or_eq_true] at h
    rcases h with hm|hm
    · apply List.mem_cons.mpr
      left
      split at hm
      · rename_i hr
        have eq : (col q).val = (col r).val := by
          simpa [Nat.shiftLeft_eq,Nat.testBit_two_pow,eq_comm] using hm
        have e := congrArg Fin.val hr
        apply Fin.ext
        simp only [row,col] at eq e
        omega
      · simp at hm
    · exact List.mem_cons_of_mem _ (ih hm)

def scan (p : Table) (w : C → Move → Network) (c : C) : Bool :=
  passed Width (p c) (seeds c SeedGraph.slots)
    ((List.finRange 16).map fun m => next p c m (w c m))

theorem downhill {d p} (h : Fits d p) {w : C → Move → Network}
    (v : ∀ c m, Verified c m (w c m)) (ok : ∀ c, scan p w c = true) : Downhill d := by
  intro q low needed
  rw [← h] at low
  obtain ⟨r,hr,lt⟩ := finds (ok (row q)) (col q).isLt low (fun e => needed (seed q _ e))
  obtain ⟨m,_,rfl⟩ := List.mem_map.mp hr
  obtain ⟨t,eq,e⟩ := successor h (v (row q) m) q rfl
  exact ⟨m,t,eq,by rwa [← e,← h]⟩

end Fto.Physical.ProductGraph.BitDownhill
