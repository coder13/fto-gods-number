import Fto.Lower.TwistFilter

/-! To cover the ball, one can instead generate least words. Every
prefix must be least in its own orbit, even if the symmetry changes
the goal frame. Transport of the suffix preserves its length only. -/
namespace Fto.Lower.Twist
open Orbit

def digit (m : Move) := 2 * face m + m.val / 8
def encode (a : Nat) (w : List Move) := w.foldl (fun n m => n*16 + digit m) a

def Least (v : List Move) :=
  ∀ w : List Move, Related (run solved v) (run solved w) →
    v.length ≤ w.length ∧ (v.length = w.length → encode 0 v ≤ encode 0 w)

private theorem carry {s t : State} (h : Related s t) (w : List Move) :
    ∃ v : List Move, v.length = w.length ∧ Related (run s w) (run t v) := by
  unfold Related at h
  induction h with
  | start e => exact ⟨w,rfl,.start (congrArg (fun a => run a w) e)⟩
  | change k _ ih =>
    obtain ⟨v,l,e⟩ := ih
    exact ⟨v.map (mv k),by simpa using l,by rw [← equiv]; exact .change k e⟩

private theorem extend {a b : Nat} (lt : a < b) (u v : List Move)
    (eq : u.length = v.length) : encode a u < encode b v := by
  induction u generalizing a b v with
  | nil => cases v with
    | nil => exact lt
    | cons => simp at eq
  | cons i u ih =>
    cases v with
    | nil => simp at eq
    | cons j v =>
      have bound : ∀ m, digit m < 16 := by decide +kernel
      exact ih (a := a*16+digit i) (b := b*16+digit j) (by have := bound i; omega)
        v (by simpa using eq)

theorem Least.prefix (u v : List Move) (h : Least (u++v)) : Least u := by
  intro w hw
  obtain ⟨z,l,e⟩ := carry hw v
  rw [← run_append,← run_append] at e
  obtain ⟨len,small⟩ := h _ e
  simp only [List.length_append] at len small
  refine ⟨by omega,?_⟩
  intro eq
  apply Nat.le_of_not_lt
  intro lt
  have bad := small (by omega)
  simp only [encode,List.foldl_append] at bad
  exact Nat.not_lt.mpr bad (extend lt z v l)

private theorem shift (w : List Move) (a : Nat) :
    encode a w = a*16^w.length + encode 0 w := by
  induction w generalizing a with
  | nil => simp [encode]
  | cons m w ih =>
    change encode (a*16+digit m) w = a*16^(w.length+1) + encode (0*16+digit m) w
    rw [Nat.zero_mul,Nat.zero_add,ih,ih (digit m),Nat.add_mul,Nat.pow_succ',Nat.mul_assoc]
    omega

/-- The test can discard a suffix reduced by an action identity. Applying
this to each least prefix excludes the substring anywhere in the word. -/
theorem Least.suffix (p u : List Move) (h : Least (p++u)) (v : List Move)
    (e : ∀ s, run s u = run s v) :
    u.length ≤ v.length ∧ (u.length = v.length → encode 0 u ≤ encode 0 v) := by
  have t := h (p++v) (.start (by rw [run_append,run_append,e]))
  simp only [List.length_append] at t
  refine ⟨by omega,fun l => ?_⟩
  have bound := t.2 (by omega)
  simp only [encode,List.foldl_append] at bound
  change encode (encode 0 p) u ≤ encode (encode 0 p) v at bound
  rw [shift u,shift v (encode 0 p),l] at bound
  omega

theorem least_cover (s : State) (n : Nat) (h : within s n) :
    ∃ w : List Move, w.length ≤ n ∧ Least w ∧ Related s (run solved w) := by
  obtain ⟨w,l,r,e⟩ := h
  have frame0 : Related (frame r) solved := by
    have check : ∀ r : Fin 12, ∃ c : Fin 48, ∃ a : Fin 12,
        ∀ i, Symmetry.act (a,c) (frame r) i = solved i := by decide +kernel
    obtain ⟨c,a,eq⟩ := check r
    rw [← funext eq]
    apply Symmetry.generated
    exact (by decide +kernel : ∀ r i, frame r i < 60) r
  obtain ⟨v,lv,rel⟩ := carry frame0 (undo w)
  rw [← (run_eq s (frame r) w).mp e] at rel
  rw [undo_length] at lv
  let P := fun k => ∃ u : List Move, u.length = k ∧ Related s (run solved u)
  obtain ⟨k,⟨u,hu,eu⟩,len⟩ := minimum (P := P) (n := v.length) ⟨v,rfl,rel⟩
  let Q := fun j => ∃ z : List Move, z.length = k ∧ Related s (run solved z) ∧ encode 0 z = j
  obtain ⟨j,⟨z,hz,ez,code⟩,small⟩ := minimum (P := Q) (n := encode 0 u) ⟨u,hu,eu,rfl⟩
  have := len _ ⟨v,rfl,rel⟩
  refine ⟨z,by omega,?_,ez⟩
  intro y he
  have ey := connect ez he
  have := len _ ⟨y,rfl,ey⟩
  exact ⟨by omega,fun eq => code ▸ small _ ⟨y,by omega,ey,rfl⟩⟩

/-- Apply a checked site-permutation rewrite to any substring. -/
theorem Least.noRewrite {p u q : List Move} (h : Least (p ++ u ++ q))
    (v : List Move) (same : ∀ i, pull u i = pull v i) :
    u.length ≤ v.length ∧ (u.length = v.length → encode 0 u ≤ encode 0 v) := by
  apply Least.suffix p u (Least.prefix _ _ h) v
  intro x
  funext i
  rw [pull_run,pull_run,same]

private def repair (a b : Move) : List Move :=
  if face a = face b then (if a = b then [inverse a] else []) else [b,a]

theorem Least.normalWord {w : List Move} (h : Least w) : normal w := by
  intro p a b q e
  by_cases good : allow a b = true
  · exact good
  have check : ∀ i j, allow i j ≠ true →
      (∀ k, pull [i,j] k = pull (repair i j) k) ∧
      ¬ ([i,j].length ≤ (repair i j).length ∧
        ([i,j].length = (repair i j).length → encode 0 [i,j] ≤ encode 0 (repair i j))) := by
    decide +kernel
  have splitEq : w = p ++ [a,b] ++ q := by rw [List.append_assoc]; exact e
  rw [splitEq] at h
  exact False.elim ((check a b good).2 (h.noRewrite _ (check a b good).1))

/-- A search using checked least-word restrictions may replace the BFS
layer table. The concrete enumeration and lookup still have to be checked. -/
theorem least_exclusion (retained : List Move → Prop) (test : State → Prop)
    (complete : ∀ w : List Move, w.length ≤ 11 → Least w → normal w → retained w)
    (safe : ∀ x, within x 11 → test x)
    (miss : ∀ w, retained w → ¬ OrientedGap TwistKey.keep test (run solved w)) :
    ¬ upper 23 := by
  apply excludeOriented (R := fun y => ∃ w, retained w ∧ run solved w = y)
    TwistKey.exchange TwistKey.invariant _ safe
  · rintro _ ⟨w,hw,rfl⟩
    exact miss w hw
  · intro s hs
    obtain ⟨w,l,h,e⟩ := least_cover s 11 hs
    exact ⟨_,⟨w,complete w l h h.normalWord,rfl⟩,e⟩

#print axioms Least.normalWord
#print axioms least_exclusion
#print axioms least_cover
#print axioms Least.prefix
#print axioms Least.suffix
end Fto.Lower.Twist
