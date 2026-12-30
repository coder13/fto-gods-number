import Fto.KeyOrder
import Fto.FamilyJoined
namespace Fto.Physical.KeyBatch
set_option maxHeartbeats 3000000

private theorem grouped {α β : Type} (tag : α → Nat) (rest : α → β)
    (xs : List α) (nd : xs.Nodup) (tags : List Nat)
    (hit : ∀ x ∈ xs, tag x ∈ tags)
    (inj : ∀ x ∈ xs, ∀ y ∈ xs, tag x = tag y → rest x = rest y → x = y)
    (cost : Nat → Nat)
    (bound : ∀ t ∈ tags, ∀ ys : List β, ys.Nodup →
      (∀ y ∈ ys, ∃ x ∈ xs, tag x = t ∧ rest x = y) → ys.length ≤ cost t) :
    xs.length ≤ (tags.map cost).sum := by
  suffices h : ∀ zs : List α, (∀ x ∈ zs, tag x ∈ tags) →
      zs.length ≤ (tags.map fun t => (zs.filter fun x => tag x == t).length).sum by
    apply Nat.le_trans (h xs hit)
    clear h hit
    induction tags with
    | nil => simp
    | cons t ts ih =>
      rw [List.map_cons,List.map_cons,List.sum_cons,List.sum_cons]
      refine Nat.add_le_add ?_ (ih fun u hu => bound u (by simp [hu]))
      let bs := xs.filter fun x => tag x == t
      have hd : (bs.map rest).Nodup := by
        apply List.pairwise_map.mpr
        apply (nd.filter _).imp_of_mem
        simp only [List.mem_filter,beq_iff_eq]
        exact fun ⟨hx,e⟩ ⟨hy,f⟩ ne eq => ne (inj _ hx _ hy (e.trans f.symm) eq)
      rw [← List.length_map (f := rest)]
      apply bound t (by simp) _ hd
      simp only [bs,List.mem_map,List.mem_filter,beq_iff_eq]
      rintro y ⟨x,⟨hx,e⟩,rfl⟩
      exact ⟨x,hx,e,rfl⟩
  clear hit bound
  intro zs hz
  induction tags generalizing zs with
  | nil => cases zs <;> simp_all; exact (hz _).1 rfl
  | cons t ts ih =>
    let us := zs.filter fun x => !(tag x == t)
    have len : zs.length = (zs.filter fun x => tag x == t).length + us.length := by
      unfold us
      clear hz
      induction zs with
      | nil => simp
      | cons x zs i => by_cases h : tag x = t <;> simp [h] at * <;> omega
    rw [List.map_cons,List.sum_cons,len]
    apply Nat.add_le_add_left
    apply Nat.le_trans (ih us (by
      simp only [us,List.mem_filter]
      rintro x ⟨hx,ne⟩
      exact (List.mem_cons.mp (hz x hx)).resolve_left (by simpa using ne)))
    clear hz ih
    induction ts with
    | nil => simp
    | cons u ts i =>
      simp only [List.map_cons,List.sum_cons]
      exact Nat.add_le_add ((List.filter_sublist (p := fun x => !(tag x == t)) (l := zs)).filter _).length_le i

private def fact : Nat → Nat
  | 0 => 1
  | n+1 => (n+1)*fact n

private def ways (a b c d : Nat) :=
  fact (a+b+c+d) / (fact a * fact b * fact c * fact d)

private def branch (a b c d t : Nat) :=
  if t = 39 then if a = 0 then 0 else ways (a-1) b c d
  else if t = 40 then if b = 0 then 0 else ways a (b-1) c d
  else if t = 42 then if c = 0 then 0 else ways a b (c-1) d
  else if d = 0 then 0 else ways a b c (d-1)

private def palette := [39,40,42,43]

private theorem stepWays (a b c d : Nat) (ha : a ≤ 3) (hb : b ≤ 3) (hc : c ≤ 3) (hd : d ≤ 3) :
    (palette.map (branch a b c d)).sum ≤ ways a b c d := by
  have h : ∀ a b c d : Fin 4, (palette.map (branch a b c d)).sum ≤ ways a b c d := by
    decide +kernel
  exact h ⟨a,by omega⟩ ⟨b,by omega⟩ ⟨c,by omega⟩ ⟨d,by omega⟩

private def valid (n a b c d : Nat) (l : List Nat) :=
  l.length = n ∧ (∀ x ∈ l, x ∈ palette) ∧
  l.count 39 = a ∧ l.count 40 = b ∧ l.count 42 = c ∧ l.count 43 = d

private theorem wordsBound (n a b c d : Nat) (ha : a ≤ 3) (hb : b ≤ 3) (hc : c ≤ 3) (hd : d ≤ 3)
    (xs : List (List Nat)) (nd : xs.Nodup) (ok : ∀ x ∈ xs, valid n a b c d x) :
    xs.length ≤ ways a b c d := by
  induction n generalizing a b c d xs with
  | zero =>
    by_cases e : xs = []
    · simp [e]
    obtain ⟨x,hx⟩ := List.exists_mem_of_ne_nil _ e
    have h := ok x hx
    have ex := List.length_eq_zero_iff.mp h.1
    simp [valid,ex] at h
    obtain ⟨rfl,rfl,rfl,rfl⟩ := h
    exact Nat.le_trans (nd.length_le_of_subset (l₂ := [[]]) (by
      intro y hy
      exact List.mem_singleton.mpr (List.length_eq_zero_iff.mp (ok y hy).1))) (by decide)
  | succ n ih =>
    apply Nat.le_trans _ (stepWays a b c d ha hb hc hd)
    apply grouped (fun l => l.headD 0) List.tail xs nd palette
    · intro x hx
      have h := ok x hx
      cases x with
      | nil => simp [valid] at h
      | cons t ts => exact h.2.1 t (by simp)
    · intro x hx y hy
      have lx := (ok x hx).1
      have ly := (ok y hy).1
      cases x <;> cases y <;> simp_all
    intro t ht ys ny ey
    have v : ∀ y ∈ ys, valid (n+1) a b c d (t::y) := by
      intro y hy
      obtain ⟨x,hx,e,f⟩ := ey y hy
      have h := ok x hx
      cases x with
      | nil => simp [valid] at h
      | cons u us => simp at e f; subst t y; exact h
    by_cases e : ys = []
    · simp [e]
    obtain ⟨y,hy⟩ := List.exists_mem_of_ne_nil _ e
    have w := v y hy
    simp [palette] at ht
    rcases ht with rfl|rfl|rfl|rfl
    all_goals
      simp [valid] at w v
      simp [branch]
      split
      · omega
      · apply ih _ _ _ _ (by omega) (by omega) (by omega) (by omega) ys ny
        intro z hz
        have vz := v z hz
        exact ⟨vz.1,vz.2.1.2,by omega,by omega,by omega,by omega⟩

private theorem ringBound (tags : List Nat) (xs : List Entry) (nd : xs.Nodup)
    (ok : ∀ x ∈ xs, x.1.val ∈ tags ∧ balanced x.2) :
    xs.length ≤ (tags.map (fun _ => ways 3 3 3 3)).sum := by
  refine grouped (fun x : Entry => x.1.val)
    (fun x => (List.finRange 12).map x.2) xs nd tags
    (fun x hx => (ok x hx).1) ?_ (fun _ => ways 3 3 3 3) ?_
  · intro x _ y _ e f
    exact Prod.ext (Fin.ext e) (funext fun i => List.map_inj_left.mp f i (List.mem_finRange i))
  · intro t _ ys ny ey
    apply wordsBound 12 3 3 3 3 (by decide) (by decide) (by decide) (by decide) ys ny
    intro y hy
    obtain ⟨x,hx,_,rfl⟩ := ey y hy
    have h := (ok x hx).2
    unfold balanced at h
    refine ⟨h.length_eq,?_,h.count_eq 39 |>.trans (by decide),h.count_eq 40 |>.trans (by decide),
      h.count_eq 42 |>.trans (by decide),h.count_eq 43 |>.trans (by decide)⟩
    intro j hj
    have m := h.mem_iff.mp hj
    simp [palette] at m ⊢
    exact m

theorem elevenBound (xs : List Entry) (nd : xs.Nodup)
    (ok : ∀ x ∈ xs, Family.required .eleven x.1 = true ∧ balanced x.2) :
    xs.length ≤ 4065600 := by
  refine Nat.le_trans (ringBound [1,2,3,4,5,6,7,8,9,10,11] xs nd ?_) (by decide)
  exact fun x hx => ⟨(by decide : ∀ k : RingId, Family.required .eleven k = true →
    k.val ∈ [1,2,3,4,5,6,7,8,9,10,11]) x.1 (ok x hx).1,(ok x hx).2⟩

theorem sixteenBound (xs : List Entry) (nd : xs.Nodup)
    (ok : ∀ x ∈ xs, Family.required .eleven x.1 = false ∧ balanced x.2) :
    xs.length ≤ 5913600 := by
  refine Nat.le_trans (ringBound [0,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26] xs nd ?_)
    (by decide)
  exact fun x hx => ⟨(by decide : ∀ k : RingId, Family.required .eleven k = false →
    k.val ∈ [0,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26]) x.1 (ok x hx).1,(ok x hx).2⟩

theorem fifteenBound (xs : List Entry) (nd : xs.Nodup)
    (ok : ∀ x ∈ xs, Family.required .fifteen x.1 = true ∧ balanced x.2) :
    xs.length ≤ 5544000 := by
  refine Nat.le_trans (ringBound [12,13,14,15,16,17,18,19,20,21,22,23,24,25,26] xs nd ?_)
    (by decide)
  exact fun x hx => ⟨(by decide : ∀ k : RingId, Family.required .fifteen k = true →
    k.val ∈ [12,13,14,15,16,17,18,19,20,21,22,23,24,25,26]) x.1 (ok x hx).1,(ok x hx).2⟩

end Fto.Physical.KeyBatch
