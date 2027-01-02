import Fto.Lower.Batch

/-! Necessary conditions for a 23-turn construction. These are not bounds
on unrestricted solutions. The subgroup histogram and the number of
axis patterns are numerical inputs, not derived here. -/
namespace Fto.Lower.GlobalProducts

abbrev Path := List Move

/-- The two ends may use distinct move languages. Each stores the
number of composite tokens already consumed. -/
def Split (L R : Nat → Path → Prop) (k : Nat) (w : Path)
    (l m r : Path) (a b : Nat) : Prop :=
  w = l ++ m ++ r ∧ L a l ∧ R b r ∧ a ≤ k ∧ b ≤ k

def Shortest (L R : Nat → Path → Prop) (k : Nat) (w m : Path) : Prop :=
  ∀ l' m' r' a' b', Split L R k w l' m' r' a' b' → m.length ≤ m'.length

theorem absorb_left {L R k w l m r a b} (h : Split L R k w l m r a b)
    (hs : Shortest L R k w m) {t u : Path}
    (hm : m = t ++ u) (ht : 0 < t.length) (add : L (a+1) (l++t)) : a = k := by
  obtain ⟨e,_,hr,ha,hb⟩ := h
  by_cases ne : a = k
  · exact ne
  have le := hs (l++t) u r (a+1) b ⟨by simp [e,hm],add,hr,by omega,hb⟩
  rw [hm,List.length_append] at le
  omega

theorem absorb_right {L R k w l m r a b} (h : Split L R k w l m r a b)
    (hs : Shortest L R k w m) {t u : Path}
    (hm : m = u ++ t) (ht : 0 < t.length) (add : R (b+1) (t++r)) : b = k := by
  obtain ⟨e,hl,_,ha,hb⟩ := h
  by_cases ne : b = k
  · exact ne
  have le := hs l u (t++r) a (b+1) ⟨by simp [e,hm],hl,add,ha,by omega⟩
  rw [hm,List.length_append] at le
  omega

/-- Equality of labelled actions, so substitutions work with any context. -/
def Same (a b : Path) := ∀ s : State, run s a = run s b

private theorem undo_run (s : State) (p : Path) : run (run s (undo p)) p = s := by
  simpa only [undo_undo] using run_undo s (undo p)

/-- Any representation a g b of x z y yields the link
(x⁻¹ a, b y⁻¹) taking g to z, and conversely. For subgroup inputs
the two factors stay in the subgroup by inversion and composition. -/
theorem link_iff (x z y a g b : Path) :
    Same (a++g++b) (x++z++y) ↔ Same ((undo x++a)++g++(b++undo y)) z := by
  constructor
  · intro h s
    have he := h (run s (undo x))
    simp only [run_append,undo_run] at he
    simp only [run_append,he,run_undo]
  · intro h s
    have he := congrArg (fun t => run t y) (h (run s x))
    simpa only [run_append,run_undo,undo_run] using he

/-- Every link contributes a valid cost candidate. -/
theorem link_cost {x z y a g b l r : Path}
    (link : Same (l++g++r) z) (ha : Same a (x++l)) (hb : Same b (r++y))
    {n : Nat} (h : a.length + g.length + b.length ≤ n) :
    ∃ v : Path, v.length ≤ n ∧ Same v (x++z++y) := by
  refine ⟨a++g++b,by simpa only [List.length_append],?_⟩
  intro s
  have e := link (run s x)
  simp only [run_append] at e
  simp only [run_append,ha s,hb _,e]

-- Arithmetic check of the simpler two-token ceiling. Use base 2^256
-- to encode generating polynomials. Even the sum of all coefficients
-- before extraction is smaller than the base.
def base : Nat := 2^256
def pack : List Nat → Nat
  | [] => 0
  | c::cs => c + base * pack cs
def hist := pack [1,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]
def token := 48 * base^3
def full := hist^3 * token^2
def avail := hist + hist^2 * token + full
def middle0 := pack [4,16,192,2208,27744,360000,4651776]
def middle1 := pack [0,0,0,0,2112,26496,345600]
def middle2 := pack [0,0,0,96,96,576,6912]
def through23 (x : Nat) := (x * ((base^24-1)/(base-1)) / base^23) % base
def ceiling6 := through23
  (middle0*avail^2 + middle1*avail*full + middle2*full^2)
def positions : Nat := 31408133379194880000000

theorem no_carry :
    24 * 6000000 * (933120 + 48*933120^2 + 48^2*933120^3)^2 < base := by
  decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 4000000 in
theorem arithmetic :
    ceiling6 = 31074914272930301027808 ∧ 100*ceiling6 < 99*positions := by
  decide +kernel

private theorem family_length {α : Type} (rest : List (List α))
    (h : ∀ row ∈ rest, row.length ≤ 48*11520) :
    rest.flatten.length ≤ rest.length * (48*11520) := by
  induction rest with
  | nil => simp
  | cons r rs ih =>
    have hr := h r (by simp)
    have hs := ih (fun row mem => h row (by simp [mem]))
    simp only [List.flatten_cons,List.length_append,List.length_cons]
    omega

/-- Conditional on the size of the universe and the construction's
capacity, even perfectly packed exceptions require this many families.
There is no disjointness assumption on the outputs or the fallback. -/
theorem fallback {α : Type} (domain outputs : List α) (rest : List (List α))
    (unique : domain.Nodup) (size : domain.length = positions)
    (cap : outputs.length ≤ ceiling6)
    (small : ∀ row ∈ rest, row.length ≤ 48*11520)
    (cover : domain ⊆ outputs ++ rest.flatten) :
    602609784187969 ≤ rest.length := by
  have le := unique.length_le_of_subset cover
  rw [List.length_append,size,positions] at le
  rw [arithmetic.1] at cap
  have h := family_length rest small
  omega

/-- At one million objects per second for 30 days, no uniform limit
of 21,913 newly covered canonical families per object can suffice. -/
theorem month (objects families : Nat)
    (time : objects ≤ 720*3600*1000000)
    (cover : 56800010473820643 ≤ objects*families) :
    21914 ≤ families := by
  have h := Nat.mul_le_mul_right families time
  omega

end Fto.Lower.GlobalProducts
