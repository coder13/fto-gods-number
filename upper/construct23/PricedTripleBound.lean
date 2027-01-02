import Fto.Model

/-! A finite certificate for the short internal triple in a 23-turn route.
    Rows are backward minimum remaining costs for 0 through 10 appended runs.
    Entries are checked by local transition inequalities in the kernel. -/
namespace Fto.Construct23.PricedTripleBound
set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

abbrev Price := Fin 6
def value (a : Price) : Nat := a.val + 1
def allowed (a b c : Price) : Prop := 2 < value b ∨ 5 < value a + value c
instance (a b c : Price) : Decidable (allowed a b c) := inferInstanceAs
  (Decidable (2 < value b ∨ 5 < value a + value c))

private def table : Array Nat := #[
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
  5, 5, 1, 1, 1, 1, 4, 4, 1, 1, 1, 1, 3, 3, 1, 1, 1, 1, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
  6, 6, 4, 3, 2, 2, 5, 5, 4, 3, 2, 2, 4, 4, 4, 3, 2, 2, 4, 4, 4, 3, 2, 2, 4, 4, 4, 3, 2, 2, 4, 4, 4, 3, 2, 2,
  7, 7, 5, 5, 5, 5, 7, 7, 5, 5, 5, 5, 7, 7, 5, 5, 5, 5, 7, 7, 5, 5, 5, 5, 7, 6, 5, 5, 5, 5, 7, 6, 5, 5, 5, 5,
  10, 10, 8, 8, 8, 8, 9, 9, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
  13, 13, 9, 9, 9, 9, 12, 12, 9, 9, 9, 9, 11, 11, 9, 9, 9, 9, 11, 11, 9, 9, 9, 9, 11, 10, 9, 9, 9, 9, 11, 10, 9, 9, 9, 9,
  14, 14, 12, 12, 12, 12, 13, 13, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12,
  17, 17, 13, 13, 13, 13, 16, 16, 13, 13, 13, 13, 15, 15, 13, 13, 13, 13, 15, 15, 13, 13, 13, 13, 15, 14, 13, 13, 13, 13, 15, 14, 13, 13, 13, 13,
  18, 18, 16, 16, 16, 16, 17, 17, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16,
  21, 21, 17, 17, 17, 17, 20, 20, 17, 17, 17, 17, 19, 19, 17, 17, 17, 17, 19, 19, 17, 17, 17, 17, 19, 18, 17, 17, 17, 17, 19, 18, 17, 17, 17, 17,
  22, 22, 20, 20, 20, 20, 21, 21, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20
]

private def lower (n : Nat) (a b : Price) : Nat :=
  table.getD (n*36 + a.val*6 + b.val) 0

private theorem initial : ∀ a b, lower 0 a b = 0 := by decide +kernel

private theorem transition : ∀ (n : Fin 10) (a b c : Price), allowed a b c →
    lower (n.val+1) a b ≤ value c + lower n.val b c := by
  decide +kernel

private theorem terminal : ∀ a b : Price, 24 ≤ value a + value b + lower 10 a b := by
  decide +kernel

def safe : Price → Price → List Price → Prop
  | _, _, [] => True
  | a, b, c :: cs => allowed a b c ∧ safe b c cs

def cost (xs : List Price) : Nat := (xs.map value).sum

theorem suffix_bound (xs : List Price) (a b : Price) (hn : xs.length ≤ 10)
    (hs : safe a b xs) : lower xs.length a b ≤ cost xs := by
  induction xs generalizing a b with
  | nil => simp only [List.length_nil, initial, cost, List.map_nil, List.sum_nil, Nat.le_refl]
  | cons c cs ih =>
    obtain ⟨hc,ht⟩ := hs
    have hlen : cs.length < 10 := by simp only [List.length_cons] at hn; omega
    have h := transition ⟨cs.length,hlen⟩ a b c hc
    change lower (cs.length+1) a b ≤ value c + lower cs.length b c at h
    have hi := ih b c (by omega) ht
    change lower (cs.length+1) a b ≤ value c + cost cs
    omega

theorem twelve_bound (a b : Price) (xs : List Price) (hn : xs.length = 10)
    (hs : safe a b xs) : 24 ≤ value a + value b + cost xs := by
  have h := suffix_bound xs a b (by omega) hs
  rw [hn] at h
  have ht := terminal a b
  omega

private theorem safe_take (n : Nat) (a b : Price) (xs : List Price)
    (h : safe a b xs) : safe a b (xs.take n) := by
  induction n generalizing a b xs with
  | zero => exact True.intro
  | succ n ih =>
    cases xs with
    | nil => exact True.intro
    | cons c cs => exact ⟨h.1, ih b c cs h.2⟩

theorem long_bound (a b : Price) (xs : List Price) (hn : 10 ≤ xs.length)
    (hs : safe a b xs) : 24 ≤ value a + value b + cost xs := by
  have ht := twelve_bound a b (xs.take 10) (by simp [List.length_take, hn])
    (safe_take 10 a b xs hs)
  have he := List.take_append_drop 10 xs
  have hc : cost (xs.take 10) ≤ cost xs := by
    unfold cost
    have hh := congrArg (fun ys => (ys.map value).sum) he
    simp only [List.map_append, List.sum_append] at hh
    omega
  omega

def clip (n : Nat) : Price := ⟨min (n-1) 5, by omega⟩

theorem clip_value (n : Nat) (hn : 0 < n) : value (clip n) = min n 6 := by
  change min (n-1) 5 + 1 = min n 6
  omega

def rawSafe : Nat → Nat → List Nat → Prop
  | _, _, [] => True
  | a,b,c::cs => (2 < b ∨ 5 < a+c) ∧ rawSafe b c cs

private theorem clip_allowed (a b c : Nat) (ha : 0 < a) (hb : 0 < b)
    (hc : 0 < c) (h : 2 < b ∨ 5 < a+c) : allowed (clip a) (clip b) (clip c) := by
  unfold allowed
  rw [clip_value _ ha, clip_value _ hb, clip_value _ hc]
  omega

private theorem clip_safe (a b : Nat) (xs : List Nat) (ha : 0 < a) (hb : 0 < b)
    (hx : ∀ x ∈ xs, 0 < x) (hs : rawSafe a b xs) :
    safe (clip a) (clip b) (xs.map clip) := by
  induction xs generalizing a b with
  | nil => exact True.intro
  | cons c cs ih =>
    exact ⟨clip_allowed a b c ha hb (hx c (by simp)) hs.1,
      ih b c hb (hx c (by simp)) (fun x h => hx x (by simp [h])) hs.2⟩

private theorem clip_cost (xs : List Nat) (hx : ∀ x ∈ xs, 0 < x) :
    cost (xs.map clip) ≤ xs.sum := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons c cs ih =>
    have h := clip_value c (hx c (by simp))
    have ht := ih (fun x h => hx x (by simp [h]))
    change value (clip c) + cost (cs.map clip) ≤ c + cs.sum
    omega

private theorem find_short (a b : Nat) (xs : List Nat) (h : ¬ rawSafe a b xs) :
    ∃ pre x y z post, a :: b :: xs = pre ++ x :: y :: z :: post ∧
      y ≤ 2 ∧ x+z ≤ 5 := by
  classical
  induction xs generalizing a b with
  | nil => exact False.elim (h True.intro)
  | cons c cs ih =>
    by_cases hc : 2 < b ∨ 5 < a+c
    · have ht : ¬ rawSafe b c cs := fun ht => h ⟨hc,ht⟩
      obtain ⟨p,x,y,z,q,he,hy,hz⟩ := ih b c ht
      exact ⟨a::p,x,y,z,q,by simpa using congrArg (List.cons a) he,hy,hz⟩
    · exact ⟨[],a,b,c,cs,rfl,by omega,by omega⟩

/-- Positive run lengths of total cost at most 23 force a consecutive
    triple with middle ≤2 and outer sum ≤5. No shortest-word assumption is
    needed for this arithmetic statement. -/
theorem forced (xs : List Nat) (hn : 12 ≤ xs.length) (hc : xs.sum ≤ 23)
    (hp : ∀ x ∈ xs, 0 < x) :
    ∃ pre x y z post, xs = pre ++ x :: y :: z :: post ∧ y ≤ 2 ∧ x+z ≤ 5 := by
  cases xs with
  | nil => simp at hn
  | cons a xs =>
    cases xs with
    | nil => simp at hn
    | cons b xs =>
      apply find_short a b xs
      intro hs
      have ha := hp a (by simp)
      have hb := hp b (by simp)
      have hx : ∀ x ∈ xs, 0 < x := fun x h => hp x (by simp [h])
      have h := long_bound (clip a) (clip b) (xs.map clip)
        (by simp only [List.length_cons] at hn; simp; omega)
        (clip_safe a b xs ha hb hx hs)
      have h' := clip_cost xs hx
      have h1 := clip_value a ha
      have h2 := clip_value b hb
      simp only [List.sum_cons] at hc
      omega

/-- Pull the arithmetic witness back to the original, priced objects. -/
theorem forced_objects {α : Type} (price : α → Nat) (xs : List α)
    (hn : 12 ≤ xs.length) (hc : (xs.map price).sum ≤ 23)
    (hp : ∀ x ∈ xs, 0 < price x) :
    ∃ pre a b c post, xs = pre ++ a :: b :: c :: post ∧
      price b ≤ 2 ∧ price a + price c ≤ 5 := by
  have hp' : ∀ n ∈ xs.map price, 0 < n := by
    intro n hn
    obtain ⟨x,hx,rfl⟩ := List.mem_map.mp hn
    exact hp x hx
  obtain ⟨p,x,y,z,q,he,hy,hz⟩ := forced (xs.map price)
    (by simpa only [List.length_map] using hn) hc hp'
  obtain ⟨p,rest,he',_,hr⟩ := List.map_eq_append_iff.mp he
  obtain ⟨a,rest,he'',ha,hr⟩ := List.map_eq_cons_iff.mp hr
  obtain ⟨b,rest,he''',hb,hr⟩ := List.map_eq_cons_iff.mp hr
  obtain ⟨c,rest,he'''',hh,_⟩ := List.map_eq_cons_iff.mp hr
  refine ⟨p,a,b,c,rest,?_,?_,?_⟩
  · rw [he',he'',he''',he'''']
  · omega
  · omega

/-- The witness is a contiguous physical segment, with both seams charged.
    Its surrounding words and the complete endpoint are unchanged. -/
theorem physical_segment (s : Fto.State) (blocks : List (List Fto.Move))
    (hn : 12 ≤ blocks.length) (hc : blocks.flatten.length ≤ 23)
    (hp : ∀ w ∈ blocks, 0 < w.length) :
    ∃ pre a b c post, blocks = pre ++ a :: b :: c :: post ∧
      b.length ≤ 2 ∧ a.length + c.length ≤ 5 ∧
      Fto.run s blocks.flatten =
        Fto.run (Fto.run (Fto.run s pre.flatten) (a ++ b ++ c)) post.flatten := by
  obtain ⟨p,a,b,c,q,he,hb,hac⟩ := forced_objects List.length blocks hn
    (by simpa only [List.length_flatten] using hc) hp
  refine ⟨p,a,b,c,q,he,hb,hac,?_⟩
  rw [he]
  simp only [List.flatten_append, List.flatten_cons, Fto.run_append, List.append_assoc]

/-- The same split exposes the exact residual budget for an unrestricted
    target-owned search around the short segment. -/
theorem charged_segment (s : Fto.State) (blocks : List (List Fto.Move))
    (hn : 12 ≤ blocks.length) (hc : blocks.flatten.length ≤ 23)
    (hp : ∀ w ∈ blocks, 0 < w.length) :
    ∃ u m v : List Fto.Move,
      m.length ≤ 7 ∧ u.length + m.length + v.length ≤ 23 ∧
      blocks.flatten = u ++ m ++ v ∧
      Fto.run s blocks.flatten = Fto.run (Fto.run (Fto.run s u) m) v := by
  obtain ⟨p,a,b,c,q,he,hb,hac,_⟩ := physical_segment s blocks hn hc hp
  have hm : (a ++ b ++ c).length ≤ 7 := by
    simp only [List.length_append]
    omega
  have hf : blocks.flatten = p.flatten ++ (a ++ b ++ c) ++ q.flatten := by
    rw [he]
    simp only [List.flatten_append, List.flatten_cons, List.append_assoc]
  refine ⟨p.flatten,a ++ b ++ c,q.flatten,hm,?_,hf,?_⟩
  · rw [hf, List.length_append, List.length_append] at hc
    exact hc
  · rw [hf, Fto.run_append, Fto.run_append]

#print axioms twelve_bound
#print axioms forced
#print axioms physical_segment
#print axioms charged_segment
end Fto.Construct23.PricedTripleBound
