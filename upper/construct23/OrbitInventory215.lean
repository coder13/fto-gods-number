import ProjectionUniform

/-! A symbolic inventory of the physical B orbit. No orbit enumeration is
    evaluated. The remaining injectivity premise concerns the shell codec. -/
namespace Fto.Construct23.OrbitInventory215
open Fto Fto.Construct23.Family215 Fto.Construct23.CheckerSideSwap Fto.Lower.FamilyRewrite
noncomputable section
open scoped Classical

private def pairs {α β : Type} (xs : List α) (ys : List β) : List (α × β) :=
  xs.flatMap (fun a => ys.map (fun b => (a,b)))

private theorem mem_pairs {α β : Type} (xs : List α) (ys : List β) (p : α × β) :
    p ∈ pairs xs ys ↔ p.1 ∈ xs ∧ p.2 ∈ ys := by
  rcases p with ⟨a,b⟩
  simp [pairs]

private theorem pairs_nodup {α β : Type} (xs : List α) (ys : List β)
    (hx : xs.Nodup) (hy : ys.Nodup) : (pairs xs ys).Nodup := by
  induction xs with
  | nil => simp [pairs]
  | cons a xs ih =>
    change ((ys.map (fun b => (a,b))) ++ pairs xs ys).Nodup
    apply List.nodup_append.mpr
    refine ⟨?_, ih (List.nodup_cons.mp hx).2, ?_⟩
    · apply List.pairwise_map.mpr
      exact hy.imp (fun h e => h (congrArg Prod.snd e))
    · intro p hp q hq he
      obtain ⟨b,_,rfl⟩ := List.mem_map.mp hp
      subst q
      have ha := (mem_pairs xs ys (a,b)).mp hq
      exact (List.nodup_cons.mp hx).1 ha.1

private theorem pairs_length {α β : Type} (xs : List α) (ys : List β) :
    (pairs xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [pairs]
  | cons a xs ih =>
    change ((ys.map (fun b => (a,b))) ++ pairs xs ys).length = _
    simp [ih, Nat.succ_mul, Nat.add_comm]

abbrev Key := Fto.Shell.Index × Fto.Algebra.Edge

def inventory (s : State) : List State :=
  (pairs (List.finRange 11520) (List.finRange 81)).map (orbitPoint s)

theorem inventory_length (s : State) : (inventory s).length = 933120 := by
  simp [inventory, pairs_length]

theorem inventory_mem {s : State} (hs : legal s) (t : State) :
    t ∈ inventory s ↔ BReach s t := by
  rw [← orbitPoint_range hs t]
  constructor
  · intro h
    obtain ⟨p,_,hp⟩ := List.mem_map.mp h
    exact ⟨p,hp⟩
  · rintro ⟨p,hp⟩
    apply List.mem_map.mpr
    exact ⟨p,(mem_pairs _ _ p).mpr ⟨List.mem_finRange _,List.mem_finRange _⟩,hp⟩

theorem inventory_nodup {s : State} (hs : legal s)
    (hi : Function.Injective Fto.Shell.perm) : (inventory s).Nodup := by
  apply List.pairwise_map.mpr
  exact (pairs_nodup _ _ (List.nodup_finRange _) (List.nodup_finRange _)).imp
    (fun h e => h (orbitPoint_injective hs hi e))

/-- Every B move permutes the full inventory, regardless of stabilizers.
    The permutation proof requires distinct physical keys. -/
theorem inventory_perm {s : State} (hs : legal s)
    (hi : Function.Injective Fto.Shell.perm)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    ((inventory s).map (fun t => run t w)).Perm (inventory s) := by
  have inj : Function.Injective (fun t : State => run t w) := by
    intro a b h
    simpa only [cancel] using congrArg (fun t => run t (back w)) h
  have hn : ((inventory s).map (fun t => run t w)).Nodup := by
    apply List.pairwise_map.mpr
    exact (inventory_nodup hs hi).imp (fun h e => h (inj e))
  apply (List.perm_ext_iff_of_nodup hn (inventory_nodup hs hi)).mpr
  intro t
  constructor
  · intro ht
    obtain ⟨u,hu,rfl⟩ := List.mem_map.mp ht
    exact (inventory_mem hs _).mpr
      (breaching_trans ((inventory_mem hs _).mp hu) ⟨w,hw,rfl⟩)
  · intro ht
    apply List.mem_map.mpr
    have hb : BReach t (run t (back w)) := by
      have invB : ∀ m, onB m → onB (inverse m) := by decide +kernel
      refine ⟨back w, ?_, rfl⟩
      intro m hm
      obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hm
      exact invB _ (hw _ (List.mem_reverse.mp hj))
    exact ⟨run t (back w), (inventory_mem hs _).mpr
      (breaching_trans ((inventory_mem hs _).mp ht) hb), by
        exact restore t w⟩

/-- Equal sizes of side fibres inside a physical B orbit. The orbit may
    have a nontrivial stabilizer on either center side. -/
theorem uniform_side {s a b : State} (hs : legal s)
    (hi : Function.Injective Fto.Shell.perm)
    (side : Site → Prop)
    (closed : ∀ m, onB m → ∀ i, side i → side (src m i))
    (hab : BReach a b) :
    (inventory s).countP (fun t => decide (ProjectionUniform.agrees side t a)) =
      (inventory s).countP (fun t => decide (ProjectionUniform.agrees side t b)) := by
  obtain ⟨w,hw,he⟩ := hab
  exact ProjectionUniform.equal_fibres side closed (inventory s) a b w hw he
    (inventory_perm hs hi w hw)

#print axioms inventory_length
#print axioms inventory_mem
#print axioms inventory_nodup
#print axioms inventory_perm
end
end Fto.Construct23.OrbitInventory215
