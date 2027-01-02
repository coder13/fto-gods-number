import Fto.Lower.ExitMenuCover
import Fto.Lower.LegalCoordinates

namespace Fto.Lower.ExitMenu.Fibre
open Fto.Lower.LegalCoordinates Fto.Lower.ExitMenu.Cover
open Fto.Lower.ExitMenu.Physical Fto.Lower.ExitMenu.Replay

def reference (i : Fin 12) : Nat :=
  24 + (#[0,2,9,1,8,5,11,6,3,4,7,10] : Array Nat)[i.val]!

def Here (s : State) := LegalEdges.row s = reference

abbrev Key := Fin 369600 × Fin 369600 × Fin 11520

noncomputable def key (s : Position) : Key := (coordinates s).2

def index (k : Key) : Fin demand :=
  ⟨(k.1.val * 369600 + k.2.1.val) * 11520 + k.2.2.val, by
    unfold demand
    omega⟩

def decodeIndex (n : Fin demand) : Key :=
  (⟨n.val / 11520 / 369600, by have h := n.isLt; unfold demand at h; omega⟩,
   Fin.ofNat 369600 (n.val / 11520), Fin.ofNat 11520 n.val)

theorem left (k : Key) : decodeIndex (index k) = k := by
  apply Prod.ext
  · apply Fin.ext; simp only [decodeIndex,index]; omega
  apply Prod.ext <;> apply Fin.ext <;> simp only [decodeIndex,index,Fin.ofNat] <;> omega

theorem right (i : Fin demand) : index (decodeIndex i) = i := by
  apply Fin.ext
  simp only [decodeIndex,index,Fin.ofNat]
  omega

theorem unique {x y : Position} (hx : Here x.val) (hy : Here y.val)
    (eq : key x = key y) : x = y := by
  apply coordinates_injective
  refine Prod.ext ?_ eq
  have er : edgeName x.val x.property = edgeName y.val y.property := by
    funext i
    apply Fin.ext
    have h := congrFun (hx.trans hy.symm) i
    simp only [edgeName, h]
  change edgeRank x.val x.property = edgeRank y.val y.property
  unfold edgeRank
  simp only [er]

def Realized := ∀ k : Key, ∃ s : Position, Here s.val ∧ key s = k

noncomputable def select (h : Realized) (i : Fin demand) : Position :=
  Classical.choose (h (decodeIndex i))

theorem spec (h : Realized) (i : Fin demand) :
    Here (select h i).val ∧ key (select h i) = decodeIndex i :=
  Classical.choose_spec (h (decodeIndex i))

noncomputable def targets (h : Realized) : List State :=
  (List.finRange demand).map fun i => (select h i).val

theorem size (h : Realized) : (targets h).length = demand := by
  rw [targets,List.length_map,List.length_finRange]

theorem distinct (h : Realized) : (targets h).Nodup := by
  have inj : Function.Injective (fun i => (select h i).val) := by
    intro i j hij
    have eq : select h i = select h j := Subtype.ext hij
    rw [← right i,← right j,← (spec h i).2,← (spec h j).2,eq]
  unfold targets List.Nodup
  apply List.pairwise_map.mpr
  exact (List.nodup_finRange demand).imp (fun ne eq => ne (inj eq))

theorem membership (h : Realized) (s : State) :
    s ∈ targets h ↔ legal s ∧ Here s := by
  rw [targets,List.mem_map]
  constructor
  · rintro ⟨i,_,rfl⟩
    exact ⟨(select h i).property,(spec h i).1⟩
  · rintro ⟨hs,here⟩
    let x : Position := ⟨s,hs⟩
    let i := index (key x)
    have eq : select h i = x := unique (spec h i).1 here ((spec h i).2.trans (left (key x)))
    exact ⟨i,List.mem_finRange i,congrArg Subtype.val eq⟩

theorem necessaryHere (h : Realized) (cheap : List State) (offers : Nat → List State)
    (shortBudget : cheap.length ≤ base)
    (shortComplete : ∀ x, legal x → Here x → Short x → x ∈ cheap)
    (budget : ∀ e, (offers e).length ≤ get gross e - get losses e)
    (complete : ∀ e x, get gross e ≠ 0 → legal x → Here x → Route (ending e) x → x ∈ offers e)
    (es : List Nat) (ok : ∀ e ∈ es, e ∈ endings) (all : Covers es) :
    49 ≤ es.length ∧ (es.length = 49 → (es.filter switched).length ≤ 19) := by
  apply necessary (targets h) cheap offers (distinct h) (Nat.le_of_eq (size h).symm)
    (fun x hx => ((membership h x).mp hx).1) shortBudget _ budget _ es ok all
  · intro x hx
    obtain ⟨l,r⟩ := (membership h x).mp hx
    exact shortComplete x l r
  · intro e x pos hx
    obtain ⟨l,r⟩ := (membership h x).mp hx
    exact complete e x pos l r

#print axioms left
#print axioms right
#print axioms unique
#print axioms membership
#print axioms necessaryHere
end Fto.Lower.ExitMenu.Fibre
