import Fto.NineRoutes
import Fto.NineTest
import Fto.NineBuckets.Base

namespace Fto.NineRoutes
open Algebra SmallNine NineIndex NineMotion

set_option maxRecDepth 8192
set_option maxHeartbeats 2000000

private theorem tip_eq : ∀ s j, (symmetry s).sym j = tip s j := by decide +kernel

def route (i : Shell.Index) : PairOrbit.Route 2489 Tip :=
  ⟨Shell.perm (NineBuckets.rep (key i)),(symmetry (index i)).act,
    (symmetry (index i)).sym,swap i⟩

theorem valid (i : Shell.Index) : (route i).Valid c (Shell.perm i) := by
  have h := symGood (index i)
  refine ⟨h.inj,h.onto,h.corner,?_⟩
  have t := relativeOK i.val (Nat.zero_le _) i.isLt
  simp only [relative,show Fin.ofNat 11520 i.val = i from Fin.ext (Nat.mod_eq_of_lt i.isLt),
    decide_eq_true_eq] at t
  simp only [route,tip_eq]
  exact t

private theorem weight_sum :
    ((List.finRange 11520).map fun i => NineBuckets.len (key i)).sum = 2489*2489 := by
  have h : ((List.finRange 11520).map fun i => NineBuckets.len (key i)) =
      ((List.range 11520).map weight) := by
    apply List.ext_getElem
    · simp
    intro j hj hk
    have lt : j < 11520 := by simpa using hj
    simp only [List.getElem_map,List.getElem_finRange,List.getElem_range,weight]
    have e : Fin.ofNat 11520 j = ⟨j,lt⟩ := Fin.ext (Nat.mod_eq_of_lt lt)
    rw [e]
    rfl
  rw [h]
  simpa only [Total,Nat.zero_add,Nat.sub_zero] using total

def transport (i : Shell.Index) := pull (symmetry (index i)) (swap i)

def db : NineTest.Table := fun i e =>
  (SmallNine.lookup NineBuckets.b key route transport i e).map fun x => coord x.1

theorem complete
    (buckets : ∀ a e, (NineBuckets.b a e).Nodup ∧ ∀ x ∈ NineBuckets.b a e,
      PairOrbit.Matches c (Shell.perm (NineBuckets.rep a)) x ∧ difference edge x = e)
    (length : ∀ a, (NineBuckets.edges.map fun e => (NineBuckets.b a e).length).sum =
      NineBuckets.len a) : NineTest.Complete db := by
  have size : 2489*2489 ≤ ((List.finRange 11520).map fun i =>
      (NineBuckets.edges.map fun e => (NineBuckets.b (key i) e).length).sum).sum := by
    simp only [length, weight_sum, Nat.le_refl]
  intro i p hp q hq eq
  obtain ⟨u,rfl⟩ := covers p hp
  obtain ⟨v,rfl⟩ := covers q hq
  have matched : PairOrbit.Matches c (Shell.perm i) (u,v) := by
    intro j
    rw [c_eq,c_eq,eq]
    rfl
  have h := SmallNine.complete c Shell.perm NineBuckets.b key route (difference edge)
    transport NineBuckets.edges NineBuckets.nodup_edges hc hd valid
    (fun a => Shell.perm (NineBuckets.rep a)) (fun _ => rfl)
    (fun j => action (symGood (index j)) (swap j)) buckets size i (u,v) matched
  exact List.mem_map.mpr ⟨(u,v),h,rfl⟩

end Fto.NineRoutes
