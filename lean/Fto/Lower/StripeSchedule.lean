import Fto.Lower.BlockStripe
namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalEdges GlobalCheckerBBridge RotationPopulation LegalSymmetrySchedule
open GlobalCheckerOrbit (block blockRefl blockSymm blockTrans)
open RegionMass (Region HasMass domain)

def RelatedEdge (s t : Position) := ∃ u : Position, row u.val = row s.val ∧ block u.val t.val

theorem carry {s t u : Position} (b : block s.val t.val) (e : row u.val = row s.val) :
    ∃ v : Position, row v.val = row t.val ∧ block u.val v.val := by
  obtain ⟨w,r,h⟩ := b
  let v := rotate r ⟨_,legal_run u.property (w.map bMove)⟩
  refine ⟨v,?_,w,r,rfl⟩
  funext i
  have sites : ∀ a j, ∃ k, NativeRotation.rot a (site j) = site k := by decide +kernel
  obtain ⟨j,g⟩ := sites r i
  rw [h]
  change run u.val (w.map bMove) (NativeRotation.rot r (site i)) =
    run s.val (w.map bMove) (NativeRotation.rot r (site i))
  rw [g]
  exact (read u w j).trans ((congrFun e _).trans (read s w j).symm)

theorem edgeSymm {s t : Position} (h : RelatedEdge s t) : RelatedEdge t s := by
  obtain ⟨u,e,b⟩ := h
  obtain ⟨v,g,c⟩ := carry (s:=u) (t:=t) (u:=s) b e.symm
  exact ⟨v,g,blockSymm c⟩

theorem edgeTrans {s t v : Position} (h : RelatedEdge s t) (g : RelatedEdge t v) :
    RelatedEdge s v := by
  obtain ⟨u,e,b⟩ := h
  obtain ⟨a,f,c⟩ := g
  obtain ⟨z,q,r⟩ := carry (s:=t) (t:=u) (u:=a) (blockSymm b) f
  exact ⟨z,q.trans e,blockTrans (blockSymm r) c⟩

theorem stripeMem (s t : Position) :
    stripe s (rank (RotationPopulation.normalize t)) ↔ RelatedEdge s t := by
  constructor
  · rintro ⟨u,h,g⟩
    exact ⟨u,rowEq ((inBank _ _).mp h),(membership _ _).mp g⟩
  · rintro ⟨u,e,b⟩
    obtain ⟨v,h,c⟩ := sameEdgeChoice s u e
    exact ⟨v,(inBank _ _).mpr h,(membership _ _).mpr (blockTrans (blockSymm c) b)⟩

theorem stripeSubset (s : Position) : ∀ x, stripe s x → domain x := by
  rintro x ⟨t,_,h⟩
  exact subset t _ h

theorem stripeSame {s t : Position} (h : RelatedEdge s t) :
    ∀ x, stripe t x → stripe s x := by
  rintro x hx
  obtain ⟨v,_,⟨u,rfl⟩⟩ := show stripe t x from hx
  exact (stripeMem _ _).mpr (edgeTrans h ((stripeMem t u.val).mp hx))

theorem stripeOverlap (s t : Position) :
    (∃ x, stripe s x ∧ stripe t x) ↔ RelatedEdge s t := by
  constructor
  · rintro ⟨x,h,⟨v,mem,⟨u,rfl⟩⟩⟩
    exact edgeTrans ((stripeMem s u.val).mp h)
      (edgeSymm ((stripeMem t u.val).mp ⟨v,mem,u,rfl⟩))
  · intro h
    exact ⟨_,(stripeMem _ _).mpr h,(stripeMem t t).mpr ⟨t,rfl,blockRefl _⟩⟩

#print axioms stripeOverlap
end Fto.Lower.BlockLadder

namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalEdges RotationPopulation LegalSymmetrySchedule
open RegionMass (Region HasMass domain)

theorem uniformPartition (tile : Position → Region) (size : Nat) (pos : 0 < size)
    (mass : ∀ s, HasMass (tile s) size)
    (self : ∀ i, tile (rep i) (rank (rep i)))
    (same : ∀ s t x, tile s x → tile t x → ∀ y, tile t y → tile s y) (m : Nat) (p : Region) (massP : HasMass p m)
    (sub : ∀ x, p x → domain x) (closed : ∀ s x, p x → tile s x → ∀ y, tile s y → p y) :
    ∃ xs : List Position, xs.Pairwise (fun a b => ¬ ∃ x, tile a x ∧ tile b x) ∧ xs.length * size = m ∧
      ∀ x, p x ↔ ∃ s ∈ xs, tile s x := by
  induction m using Nat.strongRecOn generalizing p with
  | ind m ih =>
    by_cases h : ∃ x, p x
    · obtain ⟨x,hx⟩ := h
      obtain ⟨i,e⟩ := sub x hx
      let s := rep i
      have ins : tile s x := e ▸ self i
      have incl := closed s x hx ins
      have le := RegionMass.monotone (mass s) massP incl
      have rest := RegionMass.subtract massP (mass s) incl
      have stable : ∀ t x, p x ∧ ¬tile s x → tile t x → ∀ y, tile t y → p y ∧ ¬tile s y := by
        intro t y hy ht z hz
        refine ⟨closed t y hy.1 ht z hz,fun q => hy.2 ?_⟩
        exact same s t z q hz _ ht
      obtain ⟨xs,nd,len,cover⟩ := ih _ (by omega : m-size < m) _ rest
        (fun y g => sub y g.1) stable
      refine ⟨s::xs,List.pairwise_cons.mpr ⟨?_,nd⟩,by rw [List.length_cons,Nat.succ_mul,len,Nat.sub_add_cancel le],?_⟩
      · intro t ht hst
        obtain ⟨z,a,b⟩ := hst
        exact ((cover z).mpr ⟨t,ht,b⟩).2 a
      · intro y
        constructor
        · intro hy
          by_cases q : tile s y
          · exact ⟨s,by simp,q⟩
          obtain ⟨t,ht,g⟩ := (cover y).mp ⟨hy,q⟩
          exact ⟨t,List.mem_cons_of_mem _ ht,g⟩
        · rintro ⟨t,ht,g⟩
          rcases List.mem_cons.mp ht with rfl|h'
          · exact incl _ g
          · exact ((cover y).mpr ⟨t,h',g⟩).1
    · obtain ⟨l,_,rfl,mem⟩ := massP
      have empty : l = [] := by
        cases l with
        | nil => rfl
        | cons a l => exact False.elim (h ⟨a,(mem a).mp (by simp)⟩)
      exact ⟨[],by simp,by simp [empty],fun x => by simp [show ¬ p x from fun g => h ⟨x,g⟩]⟩


theorem stripeCount :
    ∃ xs : List Position, xs.Pairwise (fun s t => ¬ RelatedEdge s t) ∧ xs.length = 246400 ∧
      ∀ t : Position, ∃ s ∈ xs, RelatedEdge s t := by
  have self (i : RotationPopulation.Index) : stripe (rep i) (rank (rep i)) := by
    have z : rotate 0 (rep i) = rep i := by
      apply Subtype.ext
      funext a
      exact congrArg (rep i).val (GlobalCheckerOrbit.rotZero a)
    have e := (congrArg RotationPopulation.normalize z.symm).trans (normalize_rotate _ (pin i) 0)
    exact ⟨rep i,(inBank _ _).mpr (fun _ _ => rfl),⟨rep i,here _⟩,congrArg rank e⟩
  obtain ⟨xs,d,l,c⟩ := uniformPartition stripe _ (by decide : 0 < 127468073779200000)
    stripeMass self (fun s t x a b => stripeSame ((stripeOverlap s t).mp ⟨x,a,b⟩))
    _ _ RegionMass.population (fun _ h => h) (fun s _ _ _ => stripeSubset s)
  unfold RegionMass.total at l
  refine ⟨xs,d.imp (fun h g => h ((stripeOverlap _ _).mpr g)),by omega,?_⟩
  intro t
  obtain ⟨i,h⟩ := representative t
  obtain ⟨s,hs,e⟩ := (c _).mp ⟨i,(congrArg rank h).symm⟩
  exact ⟨s,hs,(stripeMem s t).mp e⟩
#print axioms stripeCount
end Fto.Lower.BlockLadder
