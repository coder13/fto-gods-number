import Fto.Grouped
import Fto.FoldEight
import Fto.Q8Order
import Fto.DeepTable

namespace Fto.Physical.GroupedSieve
open Algebra Uniform Transposed Refinement SingleSide DeepUniform

/-- The last two words of a stride of 32 are padding. -/
abbrev Masks := Nat → Colours → UInt32

def Scatter8 (t : Table) (m : Masks) : Prop :=
  ∀ i z, z ∈ t.failures →
    (m (i.val / 32) (z ∘ (t.fixed (order i)).val)).toNat.testBit (i.val % 32) = true

def coarse (m : Masks) (l : Fin 4) (y : Colours) :=
  FoldEight.summary fun w => m (l.val*8 + w) y

/-- Fast path for at least nine gathers. For at most eight, CUDA
unconditionally enters the exact intersection of the 32-column words. -/
def check (p : Plan) (m : Masks) (y : Colours) (l : Fin 4) (w : Nat) : UInt32 :=
  if p.more.length < 8 ∨
      ((wordIntersection p (coarse m l) y).toNat >>> (4*w)) &&& 15 ≠ 0
  then wordIntersection p (m (l.val*8+w)) y else 0

private def reorder (t : Table) : Table :=
  {t with
    fixed := t.fixed ∘ order
    span := by
      intro c
      obtain ⟨j,r,h⟩ := t.span c
      exact ⟨place j,r,by simp only [Function.comp_apply,(layout j).1,h]⟩}

private theorem transfer {p : Plan} {a b : Colours → UInt32} {i k : Nat}
    (f : ∀ z, (a z).toNat.testBit i = true → (b z).toNat.testBit k = true)
    (y : Colours) (hit : (wordIntersection p a y).toNat.testBit i = true) :
    (wordIntersection p b y).toNat.testBit k = true := by
  let aux (c : Colours → UInt32) (v : UInt32) (d : Gather) := v &&& c (y ∘ gather p d)
  have step (ds : List Gather) (u v : UInt32)
      (imp : u.toNat.testBit i = true → v.toNat.testBit k = true)
      (h : (ds.foldl (aux a) u).toNat.testBit i = true) :
      (ds.foldl (aux b) v).toNat.testBit k = true := by
    induction ds generalizing u v with
    | nil => exact imp h
    | cons d ds ih =>
      refine ih _ _ ?_ h
      simp only [aux,UInt32.toNat_and,Nat.testBit_and,Bool.and_eq_true]
      exact fun h => ⟨imp h.1,f _ h.2⟩
  exact step p.more (a y) (b y) (f y) hit

def exactRows (m : Masks) : Captured.Rows := fun b => m b.val

def result (p : Plan) (m : Masks) (a : Captured.Pair) :=
  let i := a.2
  (check p m a.1 (lane i) (loc i / 32)).toNat.testBit (loc i % 32)

theorem sameBit (p : Plan) (m : Masks) (y : Colours) (i : Fin 960) :
    result p m (y,i) = Captured.hit p (exactRows m) (y,i) := by
  obtain ⟨range,_,word,rem⟩ := addresses i
  change (check p m y (lane i) (loc i / 32)).toNat.testBit (loc i % 32) =
    (wordIntersection p (m (i.val / 32)) y).toNat.testBit (i.val % 32)
  rw [← word,← rem]
  apply Bool.eq_iff_iff.mpr
  constructor
  · unfold check
    split
    · exact id
    · simp
  · intro hit
    have folded : (wordIntersection p (coarse m (lane i)) y).toNat.testBit (loc i/8) = true :=
      transfer (fun v => FoldEight.marked (fun w => m ((lane i).val*8+w) v) (loc i) range) y hit
    rw [check,ite_eq_left (.inr (FoldEight.groupMask _ _ range folded))]
    exact hit

theorem perm : ((List.finRange 960).map order).Perm (List.finRange 960) := by
  have nd : (List.finRange 960).Nodup := List.nodup_finRange _
  have inject : Function.Injective order := by
    intro i j h
    simpa only [(layout _).2] using congrArg place h
  apply (List.perm_ext_iff_of_nodup (nd.map order (fun _ _ ne eq => ne (inject eq))) nd).mpr
  exact fun j => ⟨fun _ => List.mem_finRange _,fun _ =>
    List.mem_map.mpr ⟨place j,List.mem_finRange _,(layout j).1⟩⟩

theorem count {original : Captured.Rows} {m : Masks}
    (repacked : Grouped.Repacked order original (exactRows m))
    (p : Plan) (ys : List Colours) :
    (Grouped.scan ys (result p m)).length =
      (Grouped.scan ys (Captured.hit p original)).length := by
  have eq : result p m = Grouped.check p (exactRows m)
      (Grouped.anyFour p (Grouped.orEight (exactRows m))) := by
    funext ⟨y,i⟩
    rw [sameBit]
    have same : Grouped.Repacked id (exactRows m) (exactRows m) := fun _ _ => rfl
    exact (Grouped.check_eq same (Grouped.includesEight _) (Grouped.retainsFour p _) y i).symm
  rw [eq]
  exact Grouped.eightCount repacked perm p ys

theorem atMost {p : Plan} {original : Captured.Rows} {m : Masks} {n : Nat}
    (repacked : Grouped.Repacked order original (exactRows m))
    (ys : List Colours) (covers : ∀ y, balanced y → y ∈ ys)
    (bound : (Grouped.scan ys (result p m)).length ≤ n) :
    Captured.AtMost p original n := by
  rw [count repacked] at bound
  exact Captured.ofScan ys covers bound

variable {t : Table} {p : Plan} {m : Masks} {j : Fin 960} {z : Colours}

/-- A surviving original pair always contributes a set bit to the grouped
kernel result, despite reordering, projection to bytes and early exits. -/
theorem preserved (mark : Scatter8 t m) (hit : z ∈ sieve (exactTable t) p j) :
    z ∈ t.failures ∧
    let i := place j
    (check p m (z ∘ (t.fixed j).val) (lane i) (loc i / 32)).toNat.testBit (loc i % 32) = true := by
  have mem : z ∈ sieve (exactTable (reorder t)) p (place j) := by
    unfold sieve
    have eq : (exactTable (reorder t)).fixed (place j) = t.fixed j :=
      congrArg t.fixed (layout j).1
    rw [eq]
    exact hit
  have sc : Scatter (reorder t) (fun b => m b.val) := fun i x hx => mark i x hx
  obtain ⟨hz,bit⟩ := captured sc mem
  refine ⟨hz,?_⟩
  change result p m (z ∘ (t.fixed j).val,place j) = true
  rw [sameBit]
  change Captured.hit p (exactRows m) (z ∘ (t.fixed (order (place j))).val,place j) = true at bit
  rwa [(layout j).1] at bit

theorem empty {u : State} {state : Start} {norm : Normalizers}
    (decode : Decodes u t state) (cert : Uniform.Covers t norm)
    (routes : DeepShort.Routes t p state norm) (mark : Scatter8 t m)
    (zero : ∀ j z, z ∈ t.failures → ∀ l w, w < 8 →
      check p m (z ∘ (t.fixed j).val) l w = 0) : Fibre32 u := by
  apply ofStarts (t := t) (state := state) decode
  apply Refinement.refined32 (t := exactTable t) cert p state routes
    (qs := []) (miss := fun _ _ => 0) (by simp)
  intro j z hit
  obtain ⟨hz,b⟩ := preserved mark hit
  dsimp only at b
  rw [zero j z hz _ _ (addresses _).2.1] at b
  simp at b

end Fto.Physical.GroupedSieve
