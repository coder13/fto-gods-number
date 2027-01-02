import Fto.Lower.PinnedKey
namespace Fto.Lower.PinnedSymmetry
open LegalCoordinates RotationPopulation LegalSymmetrySchedule

def distinct : List Nat → List Nat
  | [] => []
  | a::l => if a ∈ l then distinct l else a :: distinct l

theorem mem_distinct (n : Nat) (l : List Nat) : n ∈ distinct l ↔ n ∈ l := by
  induction l with
  | nil => simp [distinct]
  | cons a l ih =>
    rw [distinct]
    split
    · rename_i h
      rw [ih,List.mem_cons]
      exact ⟨Or.inr,fun x => x.elim (fun e => e.symm ▸ h) id⟩
    · simp only [List.mem_cons,ih]

theorem nodup (l : List Nat) : (distinct l).Nodup := by
  induction l with
  | nil => simp [distinct]
  | cons a l ih =>
    rw [distinct]
    split
    · exact ih
    · exact List.nodup_cons.mpr ⟨by rw [mem_distinct]; assumption,ih⟩

abbrev Token := Nat × Fin 12
def token (s : Position) : Token := (rank (normalize s), RotationPopulation.orientation s.val)
theorem tokenRot (i : RotationPopulation.Index) (r : Fin 12) :
    token (rotate r (rep i)) = (rank (rep i),r) := by
  simp only [token,normalize_rotate _ (pin i),readFrame _ (pin i)]

theorem inject : Function.Injective token := by
  intro x y eq
  obtain ⟨i,r,rfl⟩ := complete x
  obtain ⟨j,u,rfl⟩ := complete y
  rw [tokenRot,tokenRot,Prod.mk.injEq] at eq
  rw [rank_injective eq.1,eq.2]

def expand (l : List Nat) : List Token :=
  l.flatMap (fun n => (List.finRange 12).map (Prod.mk n))

theorem expands (x : Token) (l : List Nat) : x ∈ expand l ↔ x.1 ∈ l := by
  constructor
  · intro h
    obtain ⟨n,hn,hx⟩ := List.mem_flatMap.mp h
    obtain ⟨r,_,rfl⟩ := List.mem_map.mp hx
    exact hn
  · intro h
    exact List.mem_flatMap.mpr ⟨x.1,h,List.mem_map.mpr ⟨x.2,List.mem_finRange _,rfl⟩⟩

theorem expansion (l : List Nat) (h : l.Nodup) :
    (expand l).Nodup ∧ (expand l).length = l.length * 12 := by
  induction l with
  | nil => simp [expand]
  | cons a l ih =>
    obtain ⟨fresh,nd⟩ := List.nodup_cons.mp h
    obtain ⟨d,len⟩ := ih nd
    rw [show expand (a::l) = (List.finRange 12).map (Prod.mk a) ++ expand l from rfl]
    refine ⟨List.nodup_append.mpr ⟨?_,d,?_⟩,by simp [len,Nat.add_mul,Nat.add_comm]⟩
    · apply List.pairwise_map.mpr
      exact (List.nodup_finRange _).imp (fun ne eq => ne (congrArg Prod.snd eq))
    · intro x hx y hy eq
      obtain ⟨r,_,rfl⟩ := List.mem_map.mp hx
      subst y
      exact fresh ((expands _ _).mp hy)

def orbit (s : Position) := expand (distinct (keys s))

theorem exactMass (s : Position) :
    (orbit s).Nodup ∧ (orbit s).length = (distinct (keys s)).length * 12 ∧
    ∀ x, x ∈ orbit s ↔ ∃ t, Related s t ∧ token t = x := by
  obtain ⟨nd,len⟩ := expansion _ (nodup (keys s))
  refine ⟨nd,len,?_⟩
  intro x
  rw [orbit,expands,mem_distinct,memKeys]
  constructor
  · rintro ⟨t,h,e⟩
    obtain ⟨i,r,rfl⟩ := complete t
    rw [normalize_rotate _ (pin i)] at e
    have q := trans h (pinRelated _)
    rw [normalize_rotate _ (pin i)] at q
    have p := pinRelated (rotate x.2 (rep i))
    rw [normalize_rotate _ (pin i)] at p
    exact ⟨_,trans q (LegalSymmetrySchedule.symm p),by rw [tokenRot,e]⟩
  · rintro ⟨t,h,rfl⟩
    exact ⟨t,h,rfl⟩

#print axioms inject
#print axioms exactMass
end Fto.Lower.PinnedSymmetry
