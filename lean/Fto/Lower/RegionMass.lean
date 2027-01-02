import Fto.Lower.PinnedMass

/-! Count disjoint symbolic regions in goal-rotation units. The lists in
HasMass are existential proof witnesses, never required as input files. -/
namespace Fto.Lower.RegionMass
open LegalCoordinates LegalSymmetrySchedule RotationPopulation PinnedSymmetry

abbrev Region := Nat → Prop
abbrev total : Nat := 31408133379194880000000
def domain (n : Nat) := ∃ i, rank (rep i) = n
def HasMass (p : Region) (m : Nat) : Prop :=
  ∃ l : List Nat, l.Nodup ∧ l.length = m ∧ ∀ x, x ∈ l ↔ p x
def Sound (p : Region) (k : Nat) : Prop :=
  ∀ n, p n → ∃ i, rank (rep i) = n ∧ within (rep i).val k

theorem population : HasMass domain total := by
  refine ⟨(List.finRange 31408133379194880000000).map (fun i => rank (rep i)),?_,by simp,?_⟩
  · apply List.pairwise_map.mpr
    exact (List.nodup_finRange _).imp (fun ne eq =>
      ne ((Classical.choose_spec pinnedBank).1 (rank_injective eq)))
  · intro x
    simp [domain]

theorem monotone {p q : Region} {m n} (a : HasMass p m) (b : HasMass q n)
    (sub : ∀ x, p x → q x) : m ≤ n := by
  obtain ⟨l,nd,rfl,hl⟩ := a
  obtain ⟨r,_,rfl,hr⟩ := b
  exact nd.length_le_of_subset (fun {x} h => (hr x).mpr (sub x ((hl x).mp h)))

theorem equalMass {p q : Region} {m} (a : HasMass p m) (b : HasMass q m)
    (sub : ∀ x, p x → q x) : ∀ x, q x → p x := by
  intro x hx
  apply Classical.byContradiction
  intro miss
  obtain ⟨l,nd,rfl,hl⟩ := a
  obtain ⟨r,_,len,hr⟩ := b
  have d := List.nodup_cons.mpr (show x ∉ l ∧ l.Nodup from
    ⟨fun h => miss ((hl x).mp h),nd⟩)
  have le := d.length_le_of_subset (show x :: l ⊆ r from by
    intro y hy
    apply (hr y).mpr
    rcases List.mem_cons.mp hy with rfl | h
    · exact hx
    · exact sub _ ((hl _).mp h))
  simp [len] at le
  omega

theorem disjoint {p q : Region} {m n} (a : HasMass p m) (b : HasMass q n)
    (sep : ∀ x, p x → q x → False) : HasMass (fun x => p x ∨ q x) (m+n) := by
  obtain ⟨l,nd,rfl,hl⟩ := a
  obtain ⟨r,rd,rfl,hr⟩ := b
  refine ⟨l ++ r,List.nodup_append.mpr ⟨nd,rd,?_⟩,List.length_append,by simp [hl,hr]⟩
  intro x h y g eq
  subst y
  exact sep x ((hl x).mp h) ((hr x).mp g)

theorem subtract {p q : Region} {m n} (a : HasMass p m) (b : HasMass q n)
    (sub : ∀ x, q x → p x) : HasMass (fun x => p x ∧ ¬q x) (m-n) := by
  classical
  obtain ⟨l,nd,rfl,hl⟩ := a
  let f := fun x => decide (q x)
  have perm := List.filter_append_perm f l
  have ds := List.nodup_append.mp (perm.symm.nodup_iff.mp nd)
  have left : HasMass q (l.filter f).length := by
    refine ⟨_,ds.1,rfl,?_⟩
    intro x
    simp [f,hl,and_iff_right_of_imp (sub x)]
  have eq := Nat.le_antisymm (monotone left b (fun _ => id)) (monotone b left (fun _ => id))
  have len := perm.length_eq
  rw [List.length_append,eq] at len
  exact ⟨_,ds.2.1,by omega,by simp [f,hl]⟩

theorem sufficient {p : Region} {k} (a : HasMass p total) (h : Sound p k) : upper k := by
  apply (reducedCoverage k).mpr
  intro i
  have includes := equalMass a population (fun n hn => by
    obtain ⟨j,e,_⟩ := h n hn
    exact ⟨j,e⟩)
  obtain ⟨j,eq,w⟩ := h _ (includes _ ⟨i,rfl⟩)
  rwa [← rank_injective eq]

#print axioms sufficient
#print axioms subtract
end Fto.Lower.RegionMass

namespace Fto.Lower.RegionMass
open LegalCoordinates LegalSymmetrySchedule RotationPopulation PinnedSymmetry

theorem union {p q : Region} {m n r} (a : HasMass p m) (b : HasMass q n)
    (both : HasMass (fun x => p x ∧ q x) r) :
    HasMass (fun x => p x ∨ q x) (m+n-r) := by
  have le := monotone both b (fun _ h => h.2)
  have add := disjoint a (subtract b both (fun _ h => h.2))
    (fun _ hp h => h.2 ⟨hp,h.1⟩)
  obtain ⟨l,nd,len,mem⟩ := add
  refine ⟨l,nd,by omega,?_⟩
  intro x
  rw [mem]
  by_cases h : p x <;> simp [h]

theorem residual {p : Region} {m k} (a : HasMass p m) (h : Sound p k) :
    HasMass (fun x => domain x ∧ ¬p x) (total-m) ∧
    (upper k ↔ ∀ i, ¬p (rank (rep i)) → within (rep i).val k) := by
  refine ⟨subtract population a ?_,fun w i _ => w _ (rep i).property,?_⟩
  · intro x hx
    obtain ⟨i,e,_⟩ := h x hx
    exact ⟨i,e⟩
  · intro rest
    apply (reducedCoverage _).mpr
    intro i
    by_cases t : p (rank (rep i))
    · obtain ⟨j,eq,w⟩ := h _ t
      rwa [← rank_injective eq]
    · exact rest i t

def images (s : Position) : Region := fun x => x ∈ keys s
theorem imageMass (s : Position) : HasMass (images s) (distinct (keys s)).length :=
  ⟨_,nodup _,rfl,fun _ => mem_distinct _ _⟩

theorem imageSound {s : Position} {k} (w : within s.val k) : Sound (images s) k := by
  intro n h
  obtain ⟨t,ht,eq⟩ := (memKeys s n).mp h
  obtain ⟨i,hi⟩ := representative t
  rw [← show rank (rep i) = n by rw [← hi,eq]]
  refine ⟨i,rfl,?_⟩
  rw [← hi]
  exact (within_transport (trans ht (pinRelated t))).mp w

theorem imageSep {s t : Position} (ne : key s ≠ key t) :
    ∀ x, images s x → images t x → False := by
  intro x hs ht
  obtain ⟨u,hu,a⟩ := (memKeys s x).mp hs
  obtain ⟨v,hv,b⟩ := (memKeys t x).mp ht
  have h := trans hu (pinRelated u)
  rw [rank_injective (a.trans b.symm)] at h
  exact ne ((key_iff s t).mpr (trans h (LegalSymmetrySchedule.symm (trans hv (pinRelated v)))))

theorem product {n m : Nat} (f : Fin n → Fin m → Nat)
    (sep : ∀ i j a b, f i a = f j b → i = j ∧ a = b) :
    HasMass (fun x => ∃ i a, f i a = x) (n*m) := by
  let row := fun i => (List.finRange m).map (f i)
  have aux (l : List (Fin n)) (nd : l.Nodup) :
      (l.flatMap row).Nodup ∧ (l.flatMap row).length = l.length*m := by
    induction l with
    | nil => simp
    | cons i l ih =>
      obtain ⟨fresh,d⟩ := List.nodup_cons.mp nd
      obtain ⟨ds,len⟩ := ih d
      rw [List.flatMap_cons]
      refine ⟨List.nodup_append.mpr ⟨?_,ds,?_⟩,?_⟩
      · apply List.pairwise_map.mpr
        exact (List.nodup_finRange _).imp (fun ne eq => ne (sep _ _ _ _ eq).2)
      · intro x hx y hy eq
        obtain ⟨a,_,ha⟩ := List.mem_map.mp hx
        obtain ⟨j,hj,g⟩ := List.mem_flatMap.mp hy
        obtain ⟨b,_,hb⟩ := List.mem_map.mp g
        exact fresh ((sep _ _ _ _ (ha.trans (eq.trans hb.symm))).1.symm ▸ hj)
      · rw [List.length_append,len]
        simp [row,Nat.add_mul,Nat.add_comm]
  obtain ⟨d,len⟩ := aux _ (List.nodup_finRange n)
  exact ⟨_,d,by simpa using len,by simp [row,List.mem_flatMap]⟩

#print axioms residual
#print axioms union
#print axioms product
#print axioms imageSep
#print axioms imageSound
end Fto.Lower.RegionMass
