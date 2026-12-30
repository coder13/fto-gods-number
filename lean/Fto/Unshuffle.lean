import Fto.ProductGraph

namespace Fto.Physical.ProductGraph.Unshuffle

def swap (n : Nat) (i : Fin (n-1)) (j : Fin n) : Fin n :=
  if j.val = i.val then ⟨i.val+1,by omega⟩
  else if j.val = i.val+1 then ⟨i.val,by omega⟩ else j

def optSwap (n : Nat) : Option (Fin (n-1)) → Fin n → Fin n
  | none => id
  | some i => swap n i

variable {n r : Nat} {α β : Type}

def concat (x : Fin 3 → α) (y : Fin n → α) (j : Fin (n+3)) : α :=
  if h : j.val < 3 then x ⟨j.val,h⟩ else y ⟨j.val-3,by omega⟩

/-- One stable interleaving of three selected positions with n remaining positions. -/
structure Layer (n r : Nat) where
  pick : Fin r → Fin (n+3) → Fin (n+3)
  sign : Fin r → Bool
  step : ∀ (a : Fin r) (i : Fin (n+2)), ∃ (b : Fin r) (u : Option (Fin 2)) (v : Option (Fin (n-1))),
    (sign b ^^ u.isSome ^^ v.isSome) = (!sign a) ∧
    ∀ j, pick a (swap (n+3) i j) =
      concat (fun k => (⟨(optSwap 3 u k).val,by omega⟩ : Fin (n+3)))
        (fun k => ⟨(optSwap n v k).val + 3,by omega⟩) (pick b j)
  base : ∀ a, a.val = 0 → sign a = false ∧ ∀ j, pick a j = j
  down : ∀ a, a.val ≠ 0 → ∃ (b : Fin r) (i : Fin (n+2)),
    b.val < a.val ∧ sign a = (!sign b) ∧ ∀ j, pick a j = pick b (swap (n+3) i j)

namespace Layer
variable (L : Layer n r)

def shuffle (a : Fin r) (x : Fin 3 → α) (y : Fin n → α) :=
  concat x y ∘ L.pick a

theorem map_shuffle (a : Fin r) (x : Fin 3 → α) (y : Fin n → α) (f : α → β) :
    f ∘ L.shuffle a x y = L.shuffle a (f ∘ x) (f ∘ y) := by
  funext j
  simp only [shuffle, Function.comp_apply, concat]
  split <;> rfl

theorem push (a : Fin r) (i : Fin (n+2)) :
    ∃ (b : Fin r) (u : Option (Fin 2)) (v : Option (Fin (n-1))),
      (L.sign b ^^ u.isSome ^^ v.isSome) = (!L.sign a) ∧
      ∀ {γ : Type} (x : Fin 3 → γ) (y : Fin n → γ),
        L.shuffle a x y ∘ swap (n+3) i =
        L.shuffle b (x ∘ optSwap 3 u) (y ∘ optSwap n v) := by
  obtain ⟨b,u,v,h,t⟩ := L.step a i
  refine ⟨b,u,v,h,?_⟩
  intro γ x y
  funext j
  simp only [shuffle, Function.comp_apply, t]
  generalize L.pick b j = k
  unfold concat
  split
  · simp
  · simp; intro h; omega

theorem word (a : Fin r) :
    ∃ w : List (Fin (n+2)), (w.length % 2 == 1) = L.sign a ∧
      ∀ {γ : Type} (x : Fin 3 → γ) (y : Fin n → γ),
        L.shuffle a x y = w.foldl (fun f i => f ∘ swap (n+3) i) (concat x y) := by
  by_cases h : a.val = 0
  · obtain ⟨s,t⟩ := L.base a h
    refine ⟨[],s.symm,?_⟩
    intro γ x y
    funext j
    simp [shuffle,t]
  obtain ⟨b,i,lt,s,t⟩ := L.down a h
  obtain ⟨w,hs,hw⟩ := word b
  refine ⟨w ++ [i],?_,?_⟩
  · rw [s,← hs]
    simp only [List.length_append,List.length_cons,List.length_nil]
    apply Bool.eq_iff_iff.mpr
    simp
    omega
  · intro γ x y
    rw [List.foldl_append,← hw x y]
    funext j
    simp [shuffle,t]
termination_by a.val

end Layer
end Fto.Physical.ProductGraph.Unshuffle
