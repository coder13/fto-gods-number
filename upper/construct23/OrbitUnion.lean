import CostedPrefixBall

/-! Merge individually priced arrivals inside one physical B orbit.
    Reindex through a common legal root before removing duplicate keys. -/
namespace Fto.Construct23.OrbitUnion
open Fto Fto.Algebra Fto.Construct23.BOrbitForest
open Fto.Construct23.FullBPhysical Fto.Construct23.CheckerSideSwap
set_option maxRecDepth 100000
set_option maxHeartbeats 0
noncomputable section
open scoped Classical

abbrev Key := Shell.Index × Edge

def rekey {root s : State} (hr : legal root) (h : Reaches root s) (z : Key) : Key :=
  Classical.choose ((reaches_atKey hr).mp (reaches_trans h (atKey_reaches s z)))

theorem rekey_spec {root s : State} (hr : legal root) (h : Reaches root s) (z : Key) :
    atKey root (rekey hr h z) = atKey s z :=
  Classical.choose_spec ((reaches_atKey hr).mp (reaches_trans h (atKey_reaches s z)))

/-- Equality of reindexed keys is exactly equality of physical endpoints. -/
theorem rekey_eq_iff {root s t : State} (hr : legal root)
    (hs : Reaches root s) (ht : Reaches root t) (z v : Key) :
    rekey hr hs z = rekey hr ht v ↔ atKey s z = atKey t v := by
  constructor
  · intro h
    rw [← rekey_spec hr hs, ← rekey_spec hr ht, h]
  · intro h
    apply atKey_injective hr
    rw [rekey_spec, rekey_spec, h]

/-- Reindexing is a bijection for a legal root and a B-connected
    anchor. A changed origin does not create a new physical orbit. -/
theorem rekey_surjective {root s : State} (hr : legal root) (h : Reaches root s) :
    Function.Surjective (rekey hr h) := by
  intro z
  have hs : legal s := by
    obtain ⟨w,_,hw⟩ := h
    exact hw ▸ legal_run hr w
  obtain ⟨v,hv⟩ := (reaches_atKey hs).mp
    (reaches_trans (reaches_symm h) (atKey_reaches root z))
  exact ⟨v,atKey_injective hr ((rekey_spec hr h v).trans hv)⟩

/-- A native or symbolic reindexer can replace the choice-based one once
    its physical endpoint equality has been checked. -/
theorem supplied_rekey {root s : State} (hr : legal root) (h : Reaches root s)
    (f : Key → Key) (hf : ∀ z, atKey root (f z) = atKey s z) :
    f = rekey hr h := by
  funext z
  exact atKey_injective hr ((hf z).trans (rekey_spec hr h z).symm)

/-- A proof-oriented duplicate remover with exact membership. -/
def unique : List Key → List Key
  | [] => []
  | z :: zs => if z ∈ unique zs then unique zs else z :: unique zs

theorem unique_mem (z : Key) (zs : List Key) : z ∈ unique zs ↔ z ∈ zs := by
  induction zs with
  | nil => simp [unique]
  | cons v vs ih =>
    simp only [unique]
    split
    · rename_i h
      simp only [List.mem_cons, ← ih]
      constructor
      · exact Or.inr
      · rintro (rfl | hz)
        · exact h
        · exact hz
    · simp only [List.mem_cons, ih]

theorem unique_nodup (zs : List Key) : (unique zs).Nodup := by
  induction zs with
  | nil => simp [unique]
  | cons z zs ih =>
    simp only [unique]
    split
    · exact ih
    · exact List.nodup_cons.mpr ⟨by assumption,ih⟩

theorem unique_length_le (zs : List Key) : (unique zs).length ≤ zs.length := by
  induction zs with
  | nil => simp [unique]
  | cons z zs ih =>
    simp only [unique]
    split
    · simp only [List.length_cons]
      omega
    · simp only [List.length_cons]
      omega

variable {X : Type} (base : X → State) {root : State}
    (hr : legal root) (reach : ∀ x, Reaches root (base x))

def rawKeys (arrivals : List (X × List Key)) : List Key :=
  arrivals.flatMap fun a => a.2.map (rekey hr (reach a.1))

def mergedKeys (arrivals : List (X × List Key)) : List Key :=
  unique (rawKeys (base := base) (hr := hr) (reach := reach) arrivals)

def states (arrivals : List (X × List Key)) : List State :=
  (mergedKeys (base := base) (hr := hr) (reach := reach) arrivals).map (atKey root)

theorem states_mem (arrivals : List (X × List Key)) (t : State) :
    t ∈ states (base := base) (hr := hr) (reach := reach) arrivals ↔
      ∃ a ∈ arrivals, ∃ z ∈ a.2, atKey (base a.1) z = t := by
  constructor
  · intro h
    obtain ⟨v,hv,he⟩ := List.mem_map.mp h
    have hv' := (unique_mem _ _).mp hv
    obtain ⟨a,ha,hv⟩ := List.mem_flatMap.mp hv'
    obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hv
    exact ⟨a,ha,z,hz,(rekey_spec hr (reach a.1) z).symm.trans he⟩
  · rintro ⟨a,ha,z,hz,he⟩
    apply List.mem_map.mpr
    refine ⟨rekey hr (reach a.1) z,?_,(rekey_spec hr (reach a.1) z).trans he⟩
    apply (unique_mem _ _).mpr
    exact List.mem_flatMap.mpr ⟨a,ha,List.mem_map.mpr ⟨z,hz,rfl⟩⟩

theorem states_length (arrivals : List (X × List Key)) :
    (states (base := base) (hr := hr) (reach := reach) arrivals).length =
      (mergedKeys (base := base) (hr := hr) (reach := reach) arrivals).length :=
  List.length_map _

theorem count_bound (arrivals : List (X × List Key)) :
    (states (base := base) (hr := hr) (reach := reach) arrivals).length ≤
      (arrivals.map (fun a => a.2.length)).sum := by
  rw [states_length]
  have h := unique_length_le (rawKeys (base := base) (hr := hr) (reach := reach) arrivals)
  unfold mergedKeys
  apply Nat.le_trans h
  simp only [rawKeys, List.length_flatMap, List.length_map, Nat.le_refl]

/-- A complete arrival fills the root orbit even if other arrivals
    overlap it. The count stays 933,120, rather than the sum of arrivals. -/
theorem complete_count (arrivals : List (X × List Key))
    (a : X × List Key) (ha : a ∈ arrivals) (all : ∀ z, z ∈ a.2) :
    (states (base := base) (hr := hr) (reach := reach) arrivals).length = 933120 := by
  have every (z : Key) :
      z ∈ mergedKeys (base := base) (hr := hr) (reach := reach) arrivals := by
    obtain ⟨v,hv⟩ := rekey_surjective hr (reach a.1) z
    apply (unique_mem _ _).mpr
    exact List.mem_flatMap.mpr ⟨a,ha,List.mem_map.mpr ⟨v,all v,hv⟩⟩
  have hp : (mergedKeys (base := base) (hr := hr) (reach := reach) arrivals).Perm
      CostedPrefixBall.allKeys :=
    (List.perm_ext_iff_of_nodup (unique_nodup _) CostedPrefixBall.allKeys_nodup).mpr
      (fun z => ⟨fun _ => CostedPrefixBall.allKeys_mem z, fun _ => every z⟩)
  rw [states_length, hp.length_eq]
  simp only [CostedPrefixBall.allKeys, List.length_map, List.length_finRange]

/-- Only affordable original receipts are required. Overlap is removed
    in root coordinates, so no second physical state is counted twice. -/
theorem certified (arrivals : List (X × List Key)) (price : X → Nat) (k : Nat)
    (legalBase : ∀ x, legal (base x))
    (baseCost : ∀ x, within (base x) (price x))
    (budget : ∀ a ∈ arrivals, ∀ z ∈ a.2,
      ∃ d, shortKey d z ∧ d + price a.1 ≤ k) :
    (states (base := base) (hr := hr) (reach := reach) arrivals).Nodup ∧
      ∀ t ∈ states (base := base) (hr := hr) (reach := reach) arrivals, legal t ∧ within t k := by
  have hn : (mergedKeys (base := base) (hr := hr) (reach := reach) arrivals).Nodup := unique_nodup _
  constructor
  · apply List.pairwise_map.mpr
    exact hn.imp (fun h eq => h (atKey_injective hr eq))
  · intro t ht
    obtain ⟨a,ha,z,hz,he⟩ := (states_mem base hr reach arrivals t).mp ht
    obtain ⟨d,hd,hc⟩ := budget a ha z hz
    rw [← he]
    constructor
    · obtain ⟨w,_,hw⟩ := atKey_reaches (base a.1) z
      rw [← hw]
      exact legal_run (legalBase _) _
    · exact weaken (priced_bound (legalBase _) z hd (baseCost _)) hc

#print axioms complete_count
#print axioms rekey_surjective
#print axioms supplied_rekey
#print axioms count_bound
#print axioms rekey_eq_iff
#print axioms states_mem
#print axioms certified
end
end Fto.Construct23.OrbitUnion
