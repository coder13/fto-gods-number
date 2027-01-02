import EndpointLink0
import EndpointLinks0
import EndpointLinks1
import EndpointLinks2
import EndpointLinks3
import EndpointLinks4
import EndpointLinks5
import EndpointLinks6
import EndpointLinks7
import SymmetricCornerFamily
namespace Fto.Construct23.FullSymmetricCorner
open Fto Fto.Fibre Fto.Construct23.EndpointFingerprint
open Fto.Construct23.EndpointLinkSpec Fto.Construct23.SingleBodyProbe
open Fto.Construct23.ExtendedCorner
open Fto.Construct23.WeakestMixedCorner
set_option maxRecDepth 100000
set_option maxHeartbeats 0

theorem all_good (i : Fin 29) : Good i := by
  have cases : i.val = 0 ∨ i.val = 1 ∨ i.val = 2 ∨ i.val = 3 ∨ i.val = 4 ∨ i.val = 5 ∨ i.val = 6 ∨ i.val = 7 ∨ i.val = 8 ∨ i.val = 9 ∨ i.val = 10 ∨ i.val = 11 ∨ i.val = 12 ∨ i.val = 13 ∨ i.val = 14 ∨ i.val = 15 ∨ i.val = 16 ∨ i.val = 17 ∨ i.val = 18 ∨ i.val = 19 ∨ i.val = 20 ∨ i.val = 21 ∨ i.val = 22 ∨ i.val = 23 ∨ i.val = 24 ∨ i.val = 25 ∨ i.val = 26 ∨ i.val = 27 ∨ i.val = 28 := by
    have := i.isLt
    omega
  rcases cases with h0 | h1 | h2 | h3 | h4 | h5 | h6 | h7 | h8 | h9 | h10 | h11 | h12 | h13 | h14 | h15 | h16 | h17 | h18 | h19 | h20 | h21 | h22 | h23 | h24 | h25 | h26 | h27 | h28
  · have e : i = 0 := Fin.ext h0
    subst i
    exact Fto.Construct23.EndpointLink0.check
  · have e : i = 1 := Fin.ext h1
    subst i
    exact Fto.Construct23.EndpointLinks0.check1
  · have e : i = 2 := Fin.ext h2
    subst i
    exact Fto.Construct23.EndpointLinks0.check2
  · have e : i = 3 := Fin.ext h3
    subst i
    exact Fto.Construct23.EndpointLinks0.check3
  · have e : i = 4 := Fin.ext h4
    subst i
    exact Fto.Construct23.EndpointLinks1.check4
  · have e : i = 5 := Fin.ext h5
    subst i
    exact Fto.Construct23.EndpointLinks1.check5
  · have e : i = 6 := Fin.ext h6
    subst i
    exact Fto.Construct23.EndpointLinks1.check6
  · have e : i = 7 := Fin.ext h7
    subst i
    exact Fto.Construct23.EndpointLinks1.check7
  · have e : i = 8 := Fin.ext h8
    subst i
    exact Fto.Construct23.EndpointLinks2.check8
  · have e : i = 9 := Fin.ext h9
    subst i
    exact Fto.Construct23.EndpointLinks2.check9
  · have e : i = 10 := Fin.ext h10
    subst i
    exact Fto.Construct23.EndpointLinks2.check10
  · have e : i = 11 := Fin.ext h11
    subst i
    exact Fto.Construct23.EndpointLinks2.check11
  · have e : i = 12 := Fin.ext h12
    subst i
    exact Fto.Construct23.EndpointLinks3.check12
  · have e : i = 13 := Fin.ext h13
    subst i
    exact Fto.Construct23.EndpointLinks3.check13
  · have e : i = 14 := Fin.ext h14
    subst i
    exact Fto.Construct23.EndpointLinks3.check14
  · have e : i = 15 := Fin.ext h15
    subst i
    exact Fto.Construct23.EndpointLinks3.check15
  · have e : i = 16 := Fin.ext h16
    subst i
    exact Fto.Construct23.EndpointLinks4.check16
  · have e : i = 17 := Fin.ext h17
    subst i
    exact Fto.Construct23.EndpointLinks4.check17
  · have e : i = 18 := Fin.ext h18
    subst i
    exact Fto.Construct23.EndpointLinks4.check18
  · have e : i = 19 := Fin.ext h19
    subst i
    exact Fto.Construct23.EndpointLinks4.check19
  · have e : i = 20 := Fin.ext h20
    subst i
    exact Fto.Construct23.EndpointLinks5.check20
  · have e : i = 21 := Fin.ext h21
    subst i
    exact Fto.Construct23.EndpointLinks5.check21
  · have e : i = 22 := Fin.ext h22
    subst i
    exact Fto.Construct23.EndpointLinks5.check22
  · have e : i = 23 := Fin.ext h23
    subst i
    exact Fto.Construct23.EndpointLinks5.check23
  · have e : i = 24 := Fin.ext h24
    subst i
    exact Fto.Construct23.EndpointLinks6.check24
  · have e : i = 25 := Fin.ext h25
    subst i
    exact Fto.Construct23.EndpointLinks6.check25
  · have e : i = 26 := Fin.ext h26
    subst i
    exact Fto.Construct23.EndpointLinks6.check26
  · have e : i = 27 := Fin.ext h27
    subst i
    exact Fto.Construct23.EndpointLinks6.check27
  · have e : i = 28 := Fin.ext h28
    subst i
    exact Fto.Construct23.EndpointLinks7.check28

theorem body_free (i j : Fin 29) (a b : Symmetry.Index)
    (h : sameBase (Symmetry.act a (base i)) (Symmetry.act b (base j))) :
    (i,a) = (j,b) := by
  have f := fingerprint_base h
  simp only [ExtendedCorner.base_observed] at f
  have hi := all_good i a.1 a.2
  have hj := all_good j b.1 b.2
  have e : (entry (rank (i,a))).1 = (entry (rank (j,b))).1 :=
    hi.1.symm.trans (f.trans hj.1)
  exact key_injective_of_roundtrip
    (fun k => (all_good k.1 k.2.1 k.2.2).2) e

def cross {α β : Type} (xs : List α) (ys : List β) : List (α × β) :=
  xs.flatMap (fun x => ys.map (fun y => (x,y)))

theorem cross_nodup {α β : Type} (xs : List α) (ys : List β)
    (hx : xs.Nodup) (hy : ys.Nodup) : (cross xs ys).Nodup := by
  unfold cross
  apply List.nodup_iff_pairwise_ne.mpr
  apply List.pairwise_flatMap.mpr
  refine ⟨?_, ?_⟩
  · intro x _
    apply List.pairwise_map.mpr
    exact (List.nodup_iff_pairwise_ne.mp hy).imp
      (fun ne eq => ne (congrArg Prod.snd eq))
  · apply (List.nodup_iff_pairwise_ne.mp hx).imp
    intro x y ne a ha b hb eq
    obtain ⟨u,_,hu⟩ := List.mem_map.mp ha
    obtain ⟨v,_,hv⟩ := List.mem_map.mp hb
    exact ne ((congrArg Prod.fst hu).trans
      ((congrArg Prod.fst eq).trans (congrArg Prod.fst hv).symm))

theorem cross_length {α β : Type} (xs : List α) (ys : List β) :
    (cross xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [cross]
  | cons x xs ih =>
    simp only [cross, List.flatMap_cons, List.length_append, List.length_map] at *
    simp [ih, Nat.succ_mul, Nat.add_comm]

def priced : List ((Fin 29 × Index) × Symmetry.Index) :=
  cross ExtendedCorner.pairs actions

theorem priced_nodup : priced.Nodup :=
  cross_nodup _ _ ExtendedCorner.pairs_nodup actions_nodup

theorem priced_length : priced.length = 4731840 := by
  unfold priced
  rw [cross_length, ExtendedCorner.pairs_length]
  have h : actions.length = 576 := by decide +kernel
  rw [h]

theorem priced_cost : ∀ z ∈ priced,
    (row z.1.1).1.2.length + (word z.1.2).length ≤ 23 := by
  intro z hz
  obtain ⟨p,hp,hq⟩ := List.mem_flatMap.mp hz
  obtain ⟨a,_,ha⟩ := List.mem_map.mp hq
  subst z
  obtain ⟨i,_,hi⟩ := List.mem_flatMap.mp hp
  obtain ⟨e,he,heq⟩ := List.mem_map.mp hi
  have hh : (word e).length + (row i).1.2.length ≤ 23 :=
    of_decide_eq_true (List.mem_filter.mp he).2
  subst p
  change (row i).1.2.length + (word e).length ≤ 23
  omega

theorem concrete :
    ((priced.map (fun z => Symmetry.act z.2 (run (base z.1.1) (word z.1.2)))).Nodup ∧
     (priced.map (fun z => Symmetry.act z.2 (run (base z.1.1) (word z.1.2)))).length = 4731840) ∧
      ∀ s ∈ priced.map (fun z => Symmetry.act z.2 (run (base z.1.1) (word z.1.2))),
        legal s ∧ within s 23 := by
  obtain ⟨⟨hn,hl⟩,hw⟩ := Fto.Construct23.SymmetricCornerFamily.family
    body_free priced priced_nodup priced_cost
  exact ⟨⟨hn,hl.trans priced_length⟩,hw⟩

#print axioms body_free
#print axioms concrete
end Fto.Construct23.FullSymmetricCorner
