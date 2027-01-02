import Fto.Lower.RectangleInputs
namespace Fto.Lower.CheckerRectangle.Double
open LegalCoordinates GlobalCheckerBBridge Algebra BlockLadder BlockRelabel

abbrev Input := (Fin 9 × Fin 9) × Edge

def opening (i : Fin 9 × Fin 9) := initialWord i.1 ++ initialWord i.2
def start (i : Fin 9 × Fin 9) : Position :=
  ⟨_,show legal (run solved (opening i)) from ⟨_,rfl⟩⟩

theorem inj : ∀ i j k, mark (start i).val j = mark (start i).val k → j = k :=
  by
    rintro ⟨a,b⟩
    exact (by decide +kernel : ∀ a b j k, mark (start (a,b)).val j = mark (start (a,b)).val k → j = k) a b

def clear (a : Edge) := !(Shell.tails.map Prod.snd).contains a
def safe (x : Input) : Bool := x.1.2 == 0 || clear x.2

theorem budget (x : Input) (hx : safe x = true) (w : List Shift) (ew : eWord w = x.2) :
    within (run (start x.1).val (w.map move)) 12 := by
  simp only [safe,Bool.or_eq_true,beq_iff_eq] at hx
  rcases hx with h|h
  · have e : (start x.1).val = (initialState x.1.1).val := by
      change run solved (initialWord x.1.1 ++ initialWord x.1.2) = _
      rw [h]
      simp only [show initialWord 0 = [] from rfl,List.append_nil]
      rfl
    rw [e]
    exact allA _ (startBound _) _
  · have hs : within (start x.1).val 2 := by
      refine ⟨Fto.Lower.undo (opening x.1),?_,?_⟩
      · rw [undo_length]
        exact (by decide +kernel : ∀ a b, (opening (a,b)).length ≤ 2) x.1.1 x.1.2
      · change goal (run (run solved _) _)
        rw [run_undo]
        exact ⟨0,funext (by decide +kernel)⟩
    rcases Shell.sparse HA.valid w with ⟨p,hp,_,ep⟩|v
    · have mem : x.2 ∈ Shell.tails.map Prod.snd := List.mem_map.mpr ⟨p,hp,ep.symm.trans ew⟩
      simp [clear,mem] at h
    · exact Shell.via _ hs _ v

def value (i : Input) := edgeKey (start i.1).val i.2


def Starts (xs : List Input) (t : Position) :=
  ∃ i ∈ xs, Entry (start i.1) i.2 t

def area (xs : List Input) : RegionMass.Region :=
  fun x => ∃ t, Starts xs t ∧ region t x

theorem collect (xs : List Input) (ok : xs.all safe = true) (d : (xs.map value).Nodup) :
    ∃ l : List Position, l.length = xs.length*11520 ∧ l.Pairwise apart ∧
      (∀ t, t ∈ l ↔ Starts xs t) ∧
      ∀ t ∈ l, signature t.val ∈ xs.map value ∧ RegionMass.Sound (region t) 23 := by
  induction xs with
  | nil => exact ⟨[],rfl,by simp,by simp [Starts],by simp⟩
  | cons x xs ih =>
    simp only [List.all_cons,Bool.and_eq_true] at ok
    obtain ⟨fresh,nd⟩ := List.nodup_cons.mp d
    obtain ⟨l,n,p,mem,g⟩ := rectangleBudget (start x.1) (fun _ _ => inj _ _ _) x.2 (budget x ok.1)
    obtain ⟨r,m,q,tail,f⟩ := ih ok.2 nd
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

theorem compile (xs : List Input) (ok : xs.all safe = true) (h : sorted (xs.map value) = true) :
    RegionMass.HasMass (area xs) (xs.length*11520*933120) ∧ RegionMass.Sound (area xs) 23 := by
  obtain ⟨l,n,p,mem,g⟩ := collect xs ok ((strict _ h).imp (fun e => Nat.ne_of_lt e))
  have eq : area xs = unionOf l := by
    funext x
    simp only [area,unionOf,mem]
  rw [eq,← n]
  exact ⟨account p,solvedUnion (fun t ht => (g t ht).2)⟩

theorem membershipArea (xs : List Input) (s : Position) :
    area xs (LegalSymmetrySchedule.rank (RotationPopulation.normalize s)) ↔
    ∃ i ∈ xs, ∃ w : List Shift, eWord w = i.2 ∧
      matchesBlock (run (start i.1).val (w.map move)) s.val = true := by
  constructor
  · rintro ⟨t,⟨i,h,w,e,g⟩,a⟩
    exact ⟨i,h,w,e,by rw [g];exact (matches_iff t s).mpr ((membership t s).mp a)⟩
  · rintro ⟨i,h,w,e,g⟩
    let t : Position := ⟨_,legal_run (start i.1).property (w.map move)⟩
    exact ⟨t,⟨i,h,w,e,rfl⟩,(membership t s).mpr ((matches_iff t s).mp g)⟩

#print axioms compile
#print axioms membershipArea
end Fto.Lower.CheckerRectangle.Double
