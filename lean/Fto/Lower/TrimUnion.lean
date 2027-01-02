import Fto.Lower.TrimRectangle
namespace Fto.Lower.CheckerRectangle.Trim
open LegalCoordinates BlockLadder BlockRelabel
def admitted (x : Double.Input) (t : Position) :=
  if Double.safe x then Entry (Double.start x.1) x.2 t else entry x t
def size (x : Double.Input) := if Double.safe x then 11520 else 11519
def count : List Double.Input → Nat
  | [] => 0
  | x::xs => size x + count xs

theorem one (x : Double.Input) : ∃ l : List Position, l.length = size x ∧ l.Pairwise apart ∧
    (∀ t, t ∈ l ↔ admitted x t) ∧
    ∀ t ∈ l, signature t.val = Double.value x ∧ RegionMass.Sound (region t) 23 := by
  by_cases h : Double.safe x = true
  · simp only [size,admitted,if_pos h]
    exact rectangleBudget (Double.start x.1) (fun _ _ => Double.inj _ _ _) x.2 (Double.budget x h)
  · simp only [size,admitted,if_neg h]
    exact rowProof x

def Starts (xs : List Double.Input) (t : Position) :=
  ∃ i ∈ xs, admitted i t

def area (xs : List Double.Input) : RegionMass.Region :=
  fun x => ∃ t, Starts xs t ∧ region t x

theorem collect (xs : List Double.Input) (d : (xs.map Double.value).Nodup) :
    ∃ l : List Position, l.length = count xs ∧ l.Pairwise apart ∧
      (∀ t, t ∈ l ↔ Starts xs t) ∧
      ∀ t ∈ l, signature t.val ∈ xs.map Double.value ∧ RegionMass.Sound (region t) 23 := by
  induction xs with
  | nil => exact ⟨[],rfl,by simp,by simp [Starts],by simp⟩
  | cons x xs ih =>
    obtain ⟨fresh,nd⟩ := List.nodup_cons.mp d
    obtain ⟨l,n,p,mem,g⟩ := one x
    obtain ⟨r,m,q,tail,f⟩ := ih nd
    refine ⟨l++r,by rw [List.length_append,n,m,count],
      List.pairwise_append.mpr ⟨p,q,?_⟩,?_,?_⟩
    · intro i hi j hj b
      have eq : signature j.val = Double.value x := (preserved b).trans (g i hi).1
      exact fresh (eq ▸ (f j hj).1)
    · intro t
      simp only [List.mem_append,mem,tail,Starts,List.mem_cons]
      constructor
      · rintro (h|⟨i,k,e⟩)
        · exact ⟨x,Or.inl rfl,h⟩
        · exact ⟨i,Or.inr k,e⟩
      · rintro ⟨i,rfl|k,e⟩
        · exact Or.inl e
        · exact Or.inr ⟨i,k,e⟩
    · intro t ht
      rcases List.mem_append.mp ht with hl|hr
      · exact ⟨List.mem_cons.mpr (Or.inl (g _ hl).1),(g _ hl).2⟩
      · exact ⟨List.mem_cons_of_mem _ (f _ hr).1,(f _ hr).2⟩

theorem compile (xs : List Double.Input) (h : sorted (xs.map Double.value) = true) :
    RegionMass.HasMass (area xs) (count xs*933120) ∧ RegionMass.Sound (area xs) 23 := by
  obtain ⟨l,n,p,mem,g⟩ := collect xs ((strict _ h).imp (fun e => Nat.ne_of_lt e))
  have eq : area xs = unionOf l := by
    funext x
    simp only [area,unionOf,mem]
  rw [eq,← n]
  exact ⟨account p,solvedUnion (fun t ht => (g t ht).2)⟩


theorem contains (xs : List Double.Input) (h : xs.filter Double.safe = Double.rows)
    (n : Nat) (hn : Double.area Double.rows n) : area xs n := by
  obtain ⟨t,⟨i,hi,e⟩,ht⟩ := hn
  rw [← h] at hi
  obtain ⟨m,g⟩ := List.mem_filter.mp hi
  exact ⟨t,⟨i,m,by simpa only [admitted,if_pos g] using e⟩,ht⟩

#print axioms compile
end Fto.Lower.CheckerRectangle.Trim

namespace Fto.Lower.CheckerRectangle.Trim
open LegalCoordinates BlockLadder Algebra

theorem membershipArea (xs : List Double.Input) (s : Position) :
    area xs (LegalSymmetrySchedule.rank (RotationPopulation.normalize s)) ↔
    ∃ i ∈ xs, ∃ w : List Shift, eWord w = i.2 ∧
      (Double.safe i = true ∨ cWord w ≠ cWord (exception i.2)) ∧
      matchesBlock (run (Double.start i.1).val (w.map move)) s.val = true := by
  constructor
  · rintro ⟨t,⟨i,h,e⟩,a⟩
    have b := (matches_iff t s).mpr ((membership t s).mp a)
    unfold admitted at e
    split at e
    · rename_i g
      obtain ⟨w,u,v⟩ := e
      exact ⟨i,h,w,u,Or.inl g,by rwa [v]⟩
    · obtain ⟨w,u,d,v⟩ := e
      exact ⟨i,h,w,u,Or.inr d,by rwa [v]⟩
  · rintro ⟨i,h,w,e,d,g⟩
    let t : Position := ⟨_,legal_run (Double.start i.1).property (w.map move)⟩
    refine ⟨t,⟨i,h,?_⟩,(membership t s).mpr ((matches_iff t s).mp g)⟩
    unfold admitted
    split
    · exact ⟨w,e,rfl⟩
    · rename_i hn
      exact ⟨w,e,d.resolve_left hn,rfl⟩

#print axioms membershipArea
end Fto.Lower.CheckerRectangle.Trim
