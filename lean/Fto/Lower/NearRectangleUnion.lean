import Fto.Lower.NearRectangleData
import Fto.Lower.TrimRectangleData
namespace Fto.Lower.NearRectangle
open CheckerRectangle BlockLadder BlockRelabel
def old := Trim.rows.map Double.value
def fresh := rows.map label
set_option maxRecDepth 50000
set_option maxHeartbeats 8000000

def combine : Nat → List Nat → List Nat → List Nat
  | 0, l, r => l ++ r
  | _+1, [], r => r
  | _+1, l, [] => l
  | n+1, a::l, b::r => if a ≤ b then a::combine n l (b::r) else b::combine n (a::l) r

theorem perm (n : Nat) (l r : List Nat) : (combine n l r).Perm (l ++ r) := by
  induction n generalizing l r with
  | zero => simp [combine]
  | succ n ih =>
    cases l with
    | nil => simp [combine]
    | cons a l =>
      cases r with
      | nil => simp [combine]
      | cons b r =>
        rw [combine]
        split
        · exact List.Perm.cons a (ih _ _)
        · exact (List.Perm.cons b (ih _ _)).trans List.perm_middle.symm

theorem distinct : (old ++ fresh).Nodup := by
  apply (perm 3000 old fresh).nodup_iff.mp
  apply (strict _ ?_).imp (fun e => Nat.ne_of_lt e)
  decide +kernel

theorem sep (x : Nat) (p : Trim.area Trim.rows x) (q : area rows x) : False := by
  obtain ⟨s,hs,g⟩ := p
  obtain ⟨i,hi,t,ht,u⟩ := q
  have eq := preserved ((overlap s t).mp ⟨x,g,u.1⟩)
  obtain ⟨l,_,_,mem,h⟩ := Trim.collect Trim.rows (List.nodup_append.mp distinct).1
  have e : signature t.val = label i := by
    obtain ⟨w,ew,_,hw⟩ := ht
    have pathEq : ∀ a, Algebra.eWord (path a) = a := by decide +kernel
    rw [← hw]
    exact signatureRow (rowSame _ (ew.trans (pathEq i.a).symm))
  exact (List.nodup_append.mp distinct).2.2 _ (h s ((mem s).mpr hs)).1 _ (List.mem_map.mpr ⟨i,hi,e.symm⟩) eq.symm

def combined : RegionMass.Region := fun n => Trim.area Trim.rows n ∨ area rows n
theorem total : RegionMass.HasMass combined 31075616740864 ∧ RegionMass.Sound combined 23 := by
  refine ⟨RegionMass.disjoint Trim.result.1 result.1 sep,?_⟩
  intro x h
  exact h.elim (Trim.result.2 x) (result.2 x)

#print axioms total
end Fto.Lower.NearRectangle
