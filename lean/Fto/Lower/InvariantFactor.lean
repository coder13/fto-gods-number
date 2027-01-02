import Fto.Model

/-! Factor certificates over any move-invariant set of sites. This permits
nested decompositions, for example edges plus one centre palette, followed
by the remaining sites. All claims are conditional on the supplied factors. -/
namespace Fto.Lower.InvariantFactor
open Fto

def agree (p : Site → Prop) (s t : State) : Prop :=
  ∀ i, p i → s i = t i

def stable (p : Site → Prop) : Prop :=
  ∀ m i, p i → p (src m i)

def back : List Move → List Move
  | [] => []
  | m :: w => back w ++ [inverse m]

theorem back_length (w : List Move) : (back w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [back, List.length_append, ih]

theorem undo_run (s : State) (w : List Move) : run (run s w) (back w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (run (step s m) w) (back w ++ [inverse m]) = s
    rw [run_append, ih]
    exact undo_step s m

theorem agree_run {p : Site → Prop} (hp : stable p) {s t : State}
    (h : agree p s t) (w : List Move) : agree p (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih => exact ih (fun i hi => h (src m i) (hp m i hi))

theorem injective_run (w : List Move) : Function.Injective (fun s => run s w) := by
  intro s t h
  have e := congrArg (fun z => run z (back w)) h
  simpa only [undo_run] using e

theorem solved_goal : goal solved := by
  have h : ∀ i : Site, Fin.ofNat 60 (readSite (frameRow 0) i) = i :=
    by decide +kernel
  exact ⟨0, funext fun i => (congrArg solved (h i)).symm⟩

/-- A target is covered when a short prefix and a short fibre correction
agree on complementary site sets after undoing the prefix. -/
theorem cover {p : Site → Prop} (hp : stable p) {s : State} (u k : List Move)
    (hs : agree p s (run solved u))
    (hk : agree p (run solved k) solved)
    (hf : agree (fun i => ¬ p i) (run s (back u)) (run solved k))
    (budget : u.length + k.length ≤ 23) : within s 23 := by
  classical
  have hb : agree p (run s (back u)) solved := by
    have h := agree_run hp hs (back u)
    rw [undo_run] at h
    exact h
  have he : run s (back u) = run solved k := by
    funext i
    by_cases hi : p i
    · exact (hb i hi).trans (hk i hi).symm
    · exact hf i hi
  refine ⟨back u ++ back k, ?_, ?_⟩
  · rw [List.length_append, back_length, back_length]
    exact budget
  · rw [run_append, he, undo_run]
    exact solved_goal

/-- Distinct projected prefixes and distinct fibre corrections produce
distinct full states. No Cartesian-product enumeration is needed. -/
theorem product_injective {I J : Type} {p : Site → Prop} (hp : stable p)
    (u : I → List Move) (k : J → List Move)
    (sep : ∀ a b, agree p (run solved (u a)) (run solved (u b)) → a = b)
    (fixes : ∀ j, agree p (run solved (k j)) solved)
    (distinct : Function.Injective (fun j => run solved (k j))) :
    Function.Injective (fun x : I × J => run (run solved (k x.2)) (u x.1)) := by
  intro x y h
  have hx := agree_run hp (fixes x.2) (u x.1)
  have hy := agree_run hp (fixes y.2) (u y.1)
  have he : agree p (run solved (u x.1)) (run solved (u y.1)) := by
    intro i hi
    exact (hx i hi).symm.trans ((congrArg (fun s : State => s i) h).trans (hy i hi))
  have first := sep _ _ he
  cases x with
  | mk a b =>
    cases y with
    | mk c d =>
      change a = c at first
      subst c
      have second : b = d := distinct (injective_run (u a) h)
      subst d
      rfl

/-- The product witnesses have the stated additive cost. -/
theorem product_within {p : Site → Prop} (hp : stable p) (u k : List Move)
    (hk : agree p (run solved k) solved)
    (budget : u.length + k.length ≤ 23) :
    within (run (run solved k) u) 23 := by
  apply cover hp u k
  · exact agree_run hp hk u
  · exact hk
  · intro i hi
    rw [undo_run]
  · exact budget

/-- Two nested invariant projections give a three-factor certificate.
The innermost correction fixes the larger projection; the middle factor
fixes the smaller one. The two separation tests can be checked separately. -/
theorem triple_injective {I J K : Type} {p q : Site → Prop}
    (hp : stable p) (hq : stable q) (inc : ∀ i, p i → q i)
    (u : I → List Move) (v : J → List Move) (k : K → List Move)
    (sepP : ∀ a b, agree p (run solved (u a)) (run solved (u b)) → a = b)
    (sepQ : ∀ a b, agree q (run solved (v a)) (run solved (v b)) → a = b)
    (fixV : ∀ j, agree p (run solved (v j)) solved)
    (fixK : ∀ j, agree q (run solved (k j)) solved)
    (distinct : Function.Injective (fun j => run solved (k j))) :
    Function.Injective (fun x : I × (J × K) =>
      run (run solved (k x.2.2 ++ v x.2.1)) (u x.1)) := by
  have inner := product_injective hq v k sepQ fixK distinct
  have fixed : ∀ x : J × K, agree p (run solved (k x.2 ++ v x.1)) solved := by
    intro x i hi
    rw [run_append]
    exact ((agree_run hp (fun j hj => fixK x.2 j (inc j hj)) (v x.1)) i hi).trans
      (fixV x.1 i hi)
  have inj : Function.Injective (fun x : J × K => run solved (k x.2 ++ v x.1)) := by
    intro a b h
    apply inner
    simpa only [run_append] using h
  exact product_injective hp u (fun x : J × K => k x.2 ++ v x.1) sepP fixed inj

theorem reachable_within (w : List Move) (h : w.length ≤ 23) :
    within (run solved w) 23 := by
  refine ⟨back w, ?_, ?_⟩
  · rw [back_length]
    exact h
  · rw [undo_run]
    exact solved_goal

theorem triple_within (u v k : List Move)
    (h : u.length + v.length + k.length ≤ 23) :
    within (run (run (run solved k) v) u) 23 := by
  have hw : (k ++ v ++ u).length ≤ 23 := by
    simp only [List.length_append]
    omega
  have ht := reachable_within (k ++ v ++ u) hw
  simpa only [run_append] using ht

def body (i : Site) : Prop := 24 ≤ i.val
instance (i : Site) : Decidable (body i) := inferInstanceAs (Decidable (24 ≤ i.val))

theorem body_stable : stable body := by
  unfold stable
  decide +kernel

def edges (i : Site) : Prop := 24 ≤ i.val ∧ i.val < 36
def edgesA (i : Site) : Prop :=
  edges i ∨ (36 ≤ i.val ∧ i.val < 45) ∨ (51 ≤ i.val ∧ i.val < 54)

instance (i : Site) : Decidable (edges i) := inferInstanceAs
  (Decidable (24 ≤ i.val ∧ i.val < 36))
instance (i : Site) : Decidable (edgesA i) := inferInstanceAs
  (Decidable (edges i ∨ (36 ≤ i.val ∧ i.val < 45) ∨ (51 ≤ i.val ∧ i.val < 54)))

theorem edges_in_body : ∀ i, edges i → body i := by
  intro i hi
  exact hi.1

theorem edges_stable : stable edges := by
  unfold stable
  decide +kernel

theorem edgesA_stable : stable edgesA := by
  unfold stable
  decide +kernel

theorem edges_nested : ∀ i, edges i → edgesA i := fun _ h => Or.inl h

#print axioms triple_within
#print axioms body_stable
#print axioms triple_injective
#print axioms edges_stable
#print axioms edgesA_stable
#print axioms cover
#print axioms product_injective
#print axioms product_within
end Fto.Lower.InvariantFactor
