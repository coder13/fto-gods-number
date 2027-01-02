import Fto.Fibre

namespace Fto.BaseLimit
open Fibre

/- A base holds all the edges and both sets of centres. A bound of
k misses means that any k+1 distinct legal completions contain a hit.
The interior counts from ORW1 are external. The injection through a
common prefix is on the actual sixty-site puzzle. -/
def AtMost (base : State) (n k : Nat) :=
  ∀ xs : Fin (k+1) → State, (∀ i, legal (xs i)) → (∀ i, sameBase (xs i) base) →
    (∀ i j, xs i = xs j → i = j) → ∃ i, within (xs i) n

private theorem preserve {s t} (h : sameBase s t) (w : List Move) :
    sameBase (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    apply ih (s := step s m) (t := step t m)
    have keep : ∀ k (i : Site), 24 ≤ i.val → 24 ≤ (src k i).val := by decide +kernel
    exact fun i hi => h _ (keep m i hi)

private theorem inject {s t} (w : List Move) (eq : run s w = run t w) : s = t := by
  induction w generalizing s t with
  | nil => exact eq
  | cons m w ih =>
    have he := ih (s := step s m) (t := step t m) eq
    have hh := congrArg (fun x => step x (inverse m)) he
    simpa only [undo_step] using hh

theorem through {b : State} {w : List Move} {n k total : Nat}
    (h : AtMost (run b w) n k) (cost : w.length + n ≤ total) :
    AtMost b total k := by
  intro xs hs hb inj
  obtain ⟨i,ok⟩ := h (fun j => run (xs j) w) (fun j => legal_run (hs j) w)
    (fun j => preserve (hb j) w) (fun i j eq => inj i j (inject w eq))
  exact ⟨i,prepend ok cost⟩

theorem full {b : State} {n} (h : AtMost b n 0) {x} (hx : legal x)
    (hb : sameBase x b) : within x n := by
  obtain ⟨_,hit⟩ := h (fun _ => x) (fun _ => hx) (fun _ => hb)
    (fun i j _ => by omega)
  exact hit

theorem ofFull {b : State} {n k} (h : ∀ s, legal s → sameBase s b → within s n) :
    AtMost b n k := by
  intro xs hs hb _
  exact ⟨0, h _ (hs 0) (hb 0)⟩

/-- Any enumeration of distinct legal exceptions at a base has at most
k entries, even if it only includes exceptions eligible on one side. -/
theorem AtMost.count {b : State} {n k m : Nat} (h : AtMost b n k)
    (xs : Fin m → State) (hs : ∀ i, legal (xs i)) (hb : ∀ i, sameBase (xs i) b)
    (inj : ∀ i j, xs i = xs j → i = j) (bad : ∀ i, ¬ within (xs i) n) : m ≤ k := by
  apply Nat.le_of_not_gt
  intro large
  let f : Fin (k+1) → Fin m := Fin.castLE large
  obtain ⟨i, hit⟩ := h (xs ∘ f) (fun i => hs (f i)) (fun i => hb (f i)) (by
    intro i j eq
    have same : (f i).val = (f j).val := congrArg Fin.val (inj _ _ eq)
    exact Fin.ext same)
  exact bad (f i) hit

/-- Both sides at short distance eleven are covered by a separate catalogue.
Otherwise only one entrance shared by the base is needed. The catalogue
membership, rank table and terminal counts are external premises. -/
def Entrance (short : State → Prop) (b : State) : Prop :=
  (∃ w : List Move, w.length ≤ 10 ∧ short (run b w)) ∨
  (∀ s, legal s → sameBase s b → within s 29)

theorem eitherSide {short : State → Prop} {n k : Nat} (budget : 29 ≤ 10 + n)
    (terminal : ∀ y, short y → AtMost y n k)
    {b : State} (h : Entrance short b) : AtMost b (10 + n) k := by
  rcases h with ⟨w,hw,hit⟩ | all
  · exact through (terminal _ hit) (by omega)
  · exact ofFull fun s hs hb => weaken (all s hs hb) budget

-- The 15 long shapes at budget 22. A route may use either side and
-- can depend arbitrarily on the base, provided the corners are free.
theorem long31 {long : State → Prop}
    (terminal : ∀ y, long y → AtMost y 22 503)
    {b : State} (route : ∃ w : List Move, w.length ≤ 9 ∧ long (run b w)) :
    AtMost b 31 503 := by
  obtain ⟨w,hw,hit⟩ := route
  exact through (terminal _ hit) (by omega)

end Fto.BaseLimit

#print axioms Fto.BaseLimit.through
#print axioms Fto.BaseLimit.AtMost.count
#print axioms Fto.BaseLimit.eitherSide
#print axioms Fto.BaseLimit.long31
