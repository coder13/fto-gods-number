import Fto.Lower.CheckerRectangle
namespace Fto.Lower.CheckerRectangle
open LegalCoordinates GlobalCheckerBBridge Algebra

def initialWord (i : Fin 9) : List Move :=
  if i.val = 0 then [] else [bMove (Fin.ofNat 8 (i.val-1))]

def initialState (i : Fin 9) : Position := ⟨_,show legal (run solved (initialWord i)) from ⟨_,rfl⟩⟩

theorem startBound (i : Fin 9) : within (initialState i).val 1 := by
  refine ⟨Fto.Lower.undo (initialWord i),?_,?_⟩
  · rw [undo_length]
    unfold initialWord
    split <;> simp
  · change goal (run (run solved _) _)
    rw [run_undo]
    exact ⟨0,funext (by decide +kernel)⟩

theorem startInj : ∀ i j k, mark (initialState i).val j = mark (initialState i).val k → j = k :=
  by decide +kernel

abbrev Input := Fin 9 × Edge
def value (i : Input) := edgeKey (initialState i.1).val i.2

def sorted : List Nat → Bool
  | [] | [_] => true
  | a::b::l => decide (a < b) && sorted (b::l)

theorem strict (xs : List Nat) (h : sorted xs = true) : xs.Pairwise (· < ·) := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    cases xs with
    | nil => simp
    | cons b ys =>
      simp only [sorted,Bool.and_eq_true,decide_eq_true_eq] at h
      have d := ih h.2
      refine List.pairwise_cons.mpr ⟨?_,d⟩
      intro c hc
      rcases List.mem_cons.mp hc with rfl|u
      · exact h.1
      · exact Nat.lt_trans h.1 ((List.pairwise_cons.mp d).1 c u)

open BlockLadder BlockRelabel

def Starts (xs : List Input) (t : Position) :=
  ∃ i ∈ xs, Entry (initialState i.1) i.2 t

def area (xs : List Input) : RegionMass.Region :=
  fun x => ∃ t, Starts xs t ∧ region t x

theorem collect (xs : List Input) (d : (xs.map value).Nodup) :
    ∃ l : List Position, l.length = xs.length*11520 ∧ l.Pairwise apart ∧
      (∀ t, t ∈ l ↔ Starts xs t) ∧
      ∀ t ∈ l, signature t.val ∈ xs.map value ∧ RegionMass.Sound (region t) 23 := by
  induction xs with
  | nil => exact ⟨[],rfl,by simp,by simp [Starts],by simp⟩
  | cons x xs ih =>
    obtain ⟨fresh,nd⟩ := List.nodup_cons.mp d
    obtain ⟨l,n,p,mem,g⟩ := rectangle (initialState x.1) (startBound _) (fun _ _ => startInj _ _ _) x.2
    obtain ⟨r,m,q,tail,f⟩ := ih nd
    refine ⟨l++r,by rw [List.length_append,n,m,List.length_cons,Nat.succ_mul,Nat.add_comm],
      List.pairwise_append.mpr ⟨p,q,?_⟩,?_,?_⟩
    · intro i hi j hj b
      have eq : signature j.val = value x := (preserved b).trans (g i hi).1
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

theorem compile (xs : List Input) (h : sorted (xs.map value) = true) :
    RegionMass.HasMass (area xs) (xs.length*11520*933120) ∧ RegionMass.Sound (area xs) 23 := by
  obtain ⟨l,n,p,mem,g⟩ := collect xs ((strict _ h).imp (fun e => Nat.ne_of_lt e))
  have eq : area xs = unionOf l := by
    funext x
    simp only [area,unionOf,mem]
  rw [eq,← n]
  exact ⟨account p,solvedUnion (fun t ht => (g t ht).2)⟩

theorem membershipArea (xs : List Input) (s : Position) :
    area xs (LegalSymmetrySchedule.rank (RotationPopulation.normalize s)) ↔
    ∃ i ∈ xs, ∃ w : List Shift, eWord w = i.2 ∧
      matchesBlock (run (initialState i.1).val (w.map move)) s.val = true := by
  constructor
  · rintro ⟨t,⟨i,h,w,e,g⟩,a⟩
    exact ⟨i,h,w,e,by rw [g];exact (matches_iff t s).mpr ((membership t s).mp a)⟩
  · rintro ⟨i,h,w,e,g⟩
    let t : Position := ⟨_,legal_run (initialState i.1).property (w.map move)⟩
    exact ⟨t,⟨i,h,w,e,rfl⟩,(membership t s).mpr ((matches_iff t s).mp g)⟩

#print axioms compile
#print axioms membershipArea
end Fto.Lower.CheckerRectangle
