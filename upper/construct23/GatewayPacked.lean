import GatewayInventory

/-! Compact certificates for individual native gateway endpoints. -/
namespace Fto.Construct23.GatewayPacked
open Fto Fto.Construct23.MiniCover Fto.Construct23.GatewayKey
set_option maxHeartbeats 30000000

def site (i : Fin 12) : Site := (sites.getD i.val 0)
def idx (j : Site) : Fin 12 :=
  Fin.ofNat 12 (if j.val < 45 then j.val - 36 else j.val - 42)

private theorem site_idx : ∀ j ∈ sites, site (idx j) = j := by decide +kernel
private theorem idx_site : ∀ i, idx (site i) = i := by decide +kernel
private theorem site_mem : ∀ i, site i ∈ sites := by decide +kernel

def pull (m : Move) (i : Fin 12) := idx (src m (site i))

private theorem pull_site : ∀ m i, site (pull m i) = src m (site i) := by
  decide +kernel

def pullWord : List Move → Fin 12 → Fin 12
  | [], i => i
  | m :: w, i => pull m (pullWord w i)

theorem read_word (x : State) (w : List Move) (i : Fin 12) :
    run x w (site i) = x (site (pullWord w i)) := by
  induction w generalizing x i with
  | nil => rfl
  | cons m w ih =>
    change run (step x m) w (site i) = _
    rw [ih]
    exact congrArg x (pull_site m (pullWord w i)).symm

/-- Four bits per site, with the class named by a number below 12. -/
def label (z : Nat) (i : Fin 12) : Fin 12 :=
  Fin.ofNat 12 ((z >>> (4*i.val)) % 16)

def rep (z : Nat) : State := fun j => (label z (idx j)).val

private theorem rep_site (z : Nat) (i : Fin 12) :
    rep z (site i) = (label z i).val := by
  simp only [rep,idx_site]

/-- The rename table maps destination class labels to source class labels.
    It may be extended arbitrarily to a permutation on unused labels. -/
def check (u : Nat) (w : List Move) (v : Nat) (rename : Fin 12 → Fin 12) : Bool :=
  decide ((∀ i j : Fin 12, rename i = rename j → i = j) ∧
    ∀ i : Fin 12, label u (pullWord w i) = rename (label v i))

theorem endpoint (u : Nat) (w : List Move) (v : Nat) (rename : Fin 12 → Fin 12)
    (h : check u w v rename = true) :
    key (run (rep u) w) = key (rep v) := by
  have hh : (∀ i j : Fin 12, rename i = rename j → i = j) ∧
      (∀ i : Fin 12, label u (pullWord w i) = rename (label v i)) :=
    of_decide_eq_true h
  obtain ⟨inj,eq⟩ := hh
  have read (i : Fin 12) : run (rep u) w (site i) = (rename (label v i)).val := by
    rw [read_word,rep_site,eq]
  funext a b
  by_cases hab : a ∈ sites ∧ b ∈ sites
  · obtain ⟨i,hi⟩ : ∃ i, site i = a := ⟨idx a,site_idx a hab.1⟩
    obtain ⟨j,hj⟩ : ∃ j, site j = b := ⟨idx b,site_idx b hab.2⟩
    subst a
    subst b
    simp only [key,site_mem,and_self,↓reduceIte,read,rep_site]
    apply Bool.eq_iff_iff.mpr
    simp only [beq_iff_eq]
    constructor
    · intro e
      exact congrArg Fin.val (inj _ _ (Fin.ext e))
    · intro e
      exact congrArg (fun k => (rename k).val) (Fin.ext e)
  · simp only [key,hab,↓reduceIte]

/-- A checked packed record transports the entire physical equality fiber. -/
theorem aligned (x : State) (u : Nat) (w : List Move) (v : Nat)
    (rename : Fin 12 → Fin 12) (h : check u w v rename = true) :
    key x = key (rep u) ↔ key (run x w) = key (rep v) :=
  route_keys x _ _ w (endpoint u w v rename h)

def canonical (z : Nat) : Prop :=
  ∀ i : Fin 12, label z (label z i) = label z i ∧ (label z i).val ≤ i.val

theorem rep_partition (u v : Nat) :
    key (rep u) = key (rep v) ↔
      ∀ i j : Fin 12, (label u i = label u j ↔ label v i = label v j) := by
  constructor
  · intro h i j
    have q := congrFun (congrFun h (site i)) (site j)
    simp only [key,site_mem,and_self,↓reduceIte,rep_site] at q
    have q' := congrArg (fun b => b = true) q
    simpa only [beq_iff_eq,Fin.val_inj] using (iff_of_eq q')
  · intro h
    funext a b
    by_cases hab : a ∈ sites ∧ b ∈ sites
    · obtain ⟨i,hi⟩ : ∃ i, site i = a := ⟨idx a,site_idx a hab.1⟩
      obtain ⟨j,hj⟩ : ∃ j, site j = b := ⟨idx b,site_idx b hab.2⟩
      subst a
      subst b
      simp only [key,site_mem,and_self,↓reduceIte,rep_site]
      apply Bool.eq_iff_iff.mpr
      simpa only [beq_iff_eq,Fin.val_inj] using h i j
    · simp only [key,hab,↓reduceIte]

/-- Canonical labels name each class by its least slot. Thus partition
    equality is exactly equality of the decoded native labels. -/
theorem canonical_key (u v : Nat) (hu : canonical u) (hv : canonical v) :
    key (rep u) = key (rep v) ↔ label u = label v := by
  rw [rep_partition]
  constructor
  · intro h
    funext i
    apply Fin.ext
    have au : label v (label u i) = label v i := (h _ _).mp (hu i).1
    have av : label u (label v i) = label u i := (h _ _).mpr (hv i).1
    have le1 := (hv (label u i)).2
    have le2 := (hu (label v i)).2
    rw [au] at le1
    rw [av] at le2
    omega
  · intro h i j
    rw [h]

#print axioms canonical_key
#print axioms endpoint
#print axioms aligned
end Fto.Construct23.GatewayPacked
