import Fto.Lower.BlockRegion
namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalSymmetrySchedule RotationPopulation
open GlobalCheckerOrbit (block blockTrans blockSymm blockRefl)
open RegionMass (Region HasMass Sound domain)

theorem subset (s : Position) : ∀ x, region s x → domain x := by
  rintro _ ⟨t,rfl⟩
  obtain ⟨i,h⟩ := representative t.val
  exact ⟨i,congrArg rank h.symm⟩

theorem same {s t : Position} (h : block s.val t.val) :
    ∀ x, region t x → region s x := by
  rintro _ ⟨u,rfl⟩
  exact (membership _ _).mpr (blockTrans h ((membership _ _).mp ⟨u,rfl⟩))

def Closed (p : Region) := ∀ s x, p x → region s x → ∀ y, region s y → p y
def apart (s t : Position) := ¬ block s.val t.val
def unionOf (xs : List Position) : Region := fun x => ∃ s ∈ xs, region s x

theorem partition (m : Nat) (p : Region) (massP : HasMass p m)
    (sub : ∀ x, p x → domain x) (closed : Closed p) :
    ∃ xs : List Position, xs.Pairwise apart ∧ xs.length * 933120 = m ∧
      ∀ x, p x ↔ unionOf xs x := by
  induction m using Nat.strongRecOn generalizing p with
  | ind m ih =>
    by_cases h : ∃ x, p x
    · obtain ⟨x,hx⟩ := h
      obtain ⟨i,e⟩ := sub x hx
      let s := rep i
      have ins : region s x := by
        have norm : RotationPopulation.normalize s = s := by
          have z : rotate 0 s = s := by
            apply Subtype.ext
            funext a
            exact congrArg s.val (GlobalCheckerOrbit.rotZero a)
          exact (congrArg RotationPopulation.normalize z.symm).trans (normalize_rotate _ (pin i) 0)
        exact ⟨⟨s,here _⟩,(congrArg rank norm).trans e⟩
      have incl := closed s x hx ins
      have le := RegionMass.monotone (mass s) massP incl
      have rest := RegionMass.subtract massP (mass s) incl
      have stable : Closed (fun y => p y ∧ ¬region s y) := by
        intro t y hy ht z hz
        refine ⟨closed t y hy.1 ht z hz,fun q => hy.2 ?_⟩
        exact same ((overlap s t).mp ⟨z,q,hz⟩) _ ht
      obtain ⟨xs,nd,len,cover⟩ := ih _ (by omega : m-933120 < m) _ rest
        (fun y g => sub y g.1) stable
      refine ⟨s::xs,List.pairwise_cons.mpr ⟨?_,nd⟩,by rw [List.length_cons,Nat.succ_mul,len,Nat.sub_add_cancel le],?_⟩
      · intro t ht hst
        obtain ⟨z,a,b⟩ := (overlap s t).mpr hst
        exact ((cover z).mpr ⟨t,ht,b⟩).2 a
      · intro y
        constructor
        · intro hy
          by_cases q : region s y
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
      exact ⟨[],by simp,by simp [empty],fun x => by simp [unionOf,show ¬ p x from fun g => h ⟨x,g⟩]⟩

theorem blockCount :
    ∃ xs : List Position, xs.Pairwise apart ∧ xs.length = 33659265024000000 ∧
      ∀ t : Position, ∃ s ∈ xs, block s.val t.val := by
  obtain ⟨xs,d,l,c⟩ := partition _ _ RegionMass.population (fun _ h => h)
    (fun s _ _ _ => subset s)
  unfold RegionMass.total at l
  refine ⟨xs,d,by omega,?_⟩
  intro t
  obtain ⟨i,h⟩ := representative t
  obtain ⟨s,hs,e⟩ := (c _).mp ⟨i,(congrArg rank h).symm⟩
  exact ⟨s,hs,(membership s t).mp e⟩

#print axioms blockCount
end Fto.Lower.BlockLadder

namespace Fto.Lower.BlockLadder
open LegalCoordinates LegalSymmetrySchedule RotationPopulation
open RegionMass (HasMass Sound)

theorem account {xs : List Position} (d : xs.Pairwise apart) :
    HasMass (unionOf xs) (xs.length * 933120) := by
  induction xs with
  | nil => exact ⟨[],by simp,by simp,by simp [unionOf]⟩
  | cons a xs ih =>
    obtain ⟨sep,nd⟩ := List.pairwise_cons.mp d
    have h := RegionMass.disjoint (mass a) (ih nd) (by
      rintro x hx ⟨b,hb,g⟩
      exact sep b hb ((overlap a b).mp ⟨x,hx,g⟩))
    obtain ⟨l,p,e,g⟩ := h
    refine ⟨l,p,by rw [e,List.length_cons,Nat.succ_mul,Nat.add_comm],?_⟩
    intro x
    rw [g]
    constructor
    · rintro (h|⟨b,hb,q⟩)
      · exact ⟨a,by simp,h⟩
      · exact ⟨b,List.mem_cons_of_mem a hb,q⟩
    · rintro ⟨b,hb,q⟩
      rcases List.mem_cons.mp hb with rfl|h
      · exact Or.inl q
      · exact Or.inr ⟨b,h,q⟩

theorem solvedUnion {xs : List Position} {k}
    (ok : ∀ s ∈ xs, Sound (region s) k) : Sound (unionOf xs) k := by
  rintro x ⟨s,hs,g⟩
  exact ok s hs x g

theorem full23 {xs : List Position} (d : xs.Pairwise apart)
    (n : xs.length = 33659265024000000)
    (ok : ∀ s ∈ xs, Sound (region s) 23) : upper 23 := by
  have h := account d
  rw [n] at h
  exact RegionMass.sufficient h (solvedUnion ok)

#print axioms account
#print axioms full23
end Fto.Lower.BlockLadder
