import Fto.Lower.GlobalFrontier5045

/-! Every projection reached in at most eleven turns admits at least
5,045 distinct oriented completions with solutions of length at most 23.
This statement does not assert solvability of every completion. -/
namespace Fto.Lower.GlobalFrontierAll
open Orbit GlobalPalette Sliced Examples.Frontier

set_option maxHeartbeats 30000000
set_option maxRecDepth 10000

def Same (x y : State) : Prop :=
  (∀ i : Site, 24 ≤ i.val → i.val < 36 → x i = y i) ∧
  (∀ i j : Site, 36 ≤ i.val → 36 ≤ j.val → (x i = x j ↔ y i = y j))

def Many (y : State) : Prop :=
  ∃ x : Fin 5045 → State, (∀ i j, x i = x j → i = j) ∧
    ∀ i, within (x i) 23 ∧ Same (x i) y

private def rep (j : Fin 8) : Site := Fin.ofNat 60 (36+3*j.val)
private def group (j : Site) : Fin 8 := Fin.ofNat 8 ((j.val-36)/3)
private def field (j : Fin 8) := starts (src 8 (rep j)).val

-- Check the eight representative colours are distinct in every lane.
private theorem separated : ∀ a b : Fin 8, a ≠ b →
    choose (ones 5045) 0 (mask 5045 (field a ^^^ field b) 0) = 0 := by
  decide +kernel

private theorem centres (i : Fin 5045) (a b : Fin 8)
    (h : step (state i) 8 (rep a) = step (state i) 8 (rep b)) : a = b := by
  by_cases e : a = b
  · exact e
  have he := congrArg (fun z => byte z i.val) (separated a b e)
  change byte (field a) i.val = byte (field b) i.val at h
  rw [byte_choose i.isLt (by decide : 0 < 256),byte_xor,h,Nat.xor_self,
    ite_eq_left rfl] at he
  have one := byte_repeat i.isLt (by decide : 1 < 256)
  rw [Nat.mul_one] at one
  rw [one] at he
  simp [byte] at he

private theorem home (i : Fin 5045) : Same (step (state i) 8) (frame 0) := by
  refine ⟨(projection i).1,?_⟩
  intro a b ha hb
  have ht : ∀ j : Site, 36 ≤ j.val → triple j = rep (group j) := by decide +kernel
  have hr : ∀ a b : Site, 36 ≤ a.val → 36 ≤ b.val →
      (frame 0 a = frame 0 b ↔ group a = group b) := by decide +kernel
  rw [(projection i).2 _ ha,(projection i).2 _ hb,ht a ha,ht b hb,hr _ _ ha hb]
  exact ⟨centres i _ _,fun h => by rw [h]⟩

private theorem along {x y : State} (h : Same x y) (w : List Move) :
    Same (run x w) (run y w) := by
  induction w generalizing x y with
  | nil => exact h
  | cons m w ih =>
    have kind : ∀ m : Move, ∀ j : Site,
        (24 ≤ j.val → j.val < 36 → 24 ≤ (src m j).val ∧ (src m j).val < 36) ∧
        (36 ≤ j.val → 36 ≤ (src m j).val) := by decide +kernel
    apply ih (x:=step x m) (y:=step y m)
    exact ⟨fun j a b => h.1 _ ((kind m j).1 a b).1 ((kind m j).1 a b).2,
      fun j k a b => h.2 _ _ ((kind m j).2 a) ((kind m k).2 b)⟩

private theorem masked (y : State) : Many (body y) ↔ Many y := by
  have same (x : State) : Same x (body y) ↔ Same x y := by
    constructor <;> rintro ⟨a,b⟩ <;> constructor
    · intro i l u
      simpa [body, Nat.not_lt.mpr l] using a i l u
    · intro i j l u
      simpa [body,show ¬ i.val < 24 by omega,show ¬ j.val < 24 by omega] using b i j l u
    · intro i l u
      simpa [body, Nat.not_lt.mpr l] using a i l u
    · intro i j l u
      simpa [body,show ¬ i.val < 24 by omega,show ¬ j.val < 24 by omega] using b i j l u
  simp only [Many,same]

private theorem seeds : Seeded Many 11 := by
  constructor
  · rw [masked]
    refine ⟨fun i => step (state i) 8,?_,fun i => ⟨?_,home i⟩⟩
    · intro i j e
      apply unique
      have h := congrArg (fun z => step z (inverse 8)) e
      simpa only [undo_step] using h
    · apply prepend (u:=[inverse 8]) (n:=13) _ (by decide)
      change within (step (step (state i) 8) (inverse 8)) 13
      rw [undo_step]
      exact solved13 i
  · intro w l _
    rw [← body_run,masked]
    have h := transfer (undo w) (by rw [undo_length]; omega)
    simp only [undo_undo] at h
    refine ⟨fun i => run (state i) w,h.1,fun i => ⟨h.2 i,?_⟩⟩
    have he := along (home i) [inverse 8]
    change Same (step (step (state i) 8) (inverse 8)) (step (frame 0) (inverse 8)) at he
    rw [undo_step] at he
    exact along he w

def Bounded (x : State) : Prop := ∀ i, x i < 60

private theorem bound_run {s : State} (h : Bounded s) (w : List Move) :
    Bounded (run s w) := by
  induction w generalizing s with
  | nil => exact h
  | cons m w ih => exact ih (s:=step s m) (fun i => h (src m i))

private theorem bound_frame (r : Fin 12) : Bounded (frame r) :=
  (by decide +kernel : ∀ k : Fin 12, ∀ i, frame k i < 60) r

private theorem bounded {x : State} (s : within x 23) : Bounded x := by
  obtain ⟨w,_,r,h⟩ := s
  rw [(run_eq x (frame r) w).mp h]
  exact bound_run (bound_frame _) _

private theorem bound_act {x : State} (bx : Bounded x) (k : Generator) :
    Bounded (act k x) := by
  have h : ∀ k : Generator, ∀ i : Site, col k i.val < 60 := by decide +kernel
  exact fun i => h k ⟨x (pos k i),bx _⟩

private def back (k : Generator) (x : State) :=
  if k.val = 0 ∨ k.val = 2 then act k (act k x) else act k x

private theorem cancel (k : Generator) {x : State} (h : Bounded x) :
    back k (act k x) = x := by
  have hp : ∀ k : Generator, ∀ i, if k.val = 0 ∨ k.val = 2 then
      pos k (pos k (pos k i)) = i else pos k (pos k i) = i := by decide +kernel
  have hc : ∀ k : Generator, ∀ i : Site, if k.val = 0 ∨ k.val = 2 then
      col k (col k (col k i.val)) = i.val else col k (col k i.val) = i.val := by decide +kernel
  funext i
  have p := hp k i
  have c := hc k ⟨x i,h i⟩
  unfold back
  split <;> rename_i e <;> simp only [e, ↓reduceIte] at p c <;>
    unfold act <;> rw [p] <;> exact c

private theorem forward (k : Generator) {y : State} (hy : Bounded y) (h : Many y) :
    Many (act k y) := by
  obtain ⟨x,inj,good⟩ := h
  refine ⟨fun i => act k (x i),?_,fun i => ⟨preserves k (good i).1,?_⟩⟩
  · intro i j e
    apply inj
    change act k (x i) = act k (x j) at e
    have h1 := cancel k (bounded (good i).1)
    rw [e,cancel k (bounded (good j).1)] at h1
    exact h1.symm
  · have kind : ∀ k : Generator, ∀ j : Site,
        (24 ≤ j.val → j.val < 36 → 24 ≤ (pos k j).val ∧ (pos k j).val < 36) ∧
        (36 ≤ j.val → 36 ≤ (pos k j).val) := by decide +kernel
    have hk : ∀ k : Generator, ∀ a b : Site, col k a.val = col k b.val → a.val = b.val :=
      by decide +kernel
    have same := (good i).2
    constructor
    · intro j a b
      exact congrArg (col k) (same.1 _ ((kind k j).1 a b).1 ((kind k j).1 a b).2)
    · intro j l a b
      have eq := same.2 _ _ ((kind k j).2 a) ((kind k l).2 b)
      have low := bounded (good i).1
      constructor
      · intro e
        exact congrArg (col k) (eq.mp (hk k ⟨_,low _⟩ ⟨_,low _⟩ e))
      · intro e
        -- A matching pair of centre labels remains matched after relabelling.
        exact congrArg (col k) (eq.mpr (hk k ⟨_,hy _⟩ ⟨_,hy _⟩ e))

private theorem stable : Stable Many := by
  intro k r w h
  rw [masked] at h ⊢
  have b := bound_run (bound_frame r) w
  have g := forward k (bound_act b k) h
  have u : Many (back k (act k (run (frame r) w))) := by
    unfold back
    split
    · exact forward k (bound_act (bound_act b k) k) g
    · exact g
  rwa [cancel k b] at u

/-- The count is per actual oriented edge and partition pair. No statistics
from the native census enter this theorem. -/
theorem every_projection (r : Fin 12) (w : List Move) (l : w.length ≤ 11) :
    Many (run (frame r) w) :=
  (masked _).mp (reverse_complete stable seeds r w l)

theorem common {x y z : State} (a : Same x y) (b : Same x z) : Same y z :=
  ⟨fun i l u => (a.1 i l u).symm.trans (b.1 i l u),
    fun i j l u => (a.2 i j l u).symm.trans (b.2 i j l u)⟩

private def NoFour (s : State) : Prop :=
  ∀ a b c d : Site, 36 ≤ a.val → 36 ≤ b.val → 36 ≤ c.val → 36 ≤ d.val →
    s a = s b → s a = s c → s a = s d →
      a = b ∨ a = c ∨ a = d ∨ b = c ∨ b = d ∨ c = d

private theorem noFour {s : State} (leg : legal s) : NoFour s := by
  have start : NoFour solved := by
    have h : ∀ a b : Site, 36 ≤ a.val → 36 ≤ b.val →
        solved a = solved b → a.val / 3 = b.val / 3 := by decide +kernel
    intro a b c d l m n r ab ac ad
    have p := h a b l m ab
    have q := h a c l n ac
    have t := h a d l r ad
    have ph : ∀ i j k l : Fin 3, i.val = j.val ∨ i.val = k.val ∨ i.val = l.val ∨
        j.val = k.val ∨ j.val = l.val ∨ k.val = l.val := by decide +kernel
    let residue := fun i : Site => (⟨i.val % 3, by omega⟩ : Fin 3)
    have v := ph (residue a) (residue b) (residue c) (residue d)
    simp only [residue] at v
    simp only [Fin.ext_iff]
    rcases v with v|v|v|v|v|v <;> omega
  have keep (x : State) (hx : NoFour x) (m : Move) : NoFour (step x m) := by
    have hi : ∀ k : Move, ∀ i : Site, 36 ≤ i.val → 36 ≤ (src k i).val := by decide +kernel
    have inj : ∀ k : Move, ∀ i j : Site, src k i = src k j → i = j := by
      intro k i j e
      have hk : inverse (inverse k) = k := (by decide +kernel :
        ∀ a : Move, inverse (inverse a) = a) k
      have h := undo_src (inverse k)
      rw [hk] at h
      exact (h i).symm.trans ((congrArg (src (inverse k)) e).trans (h j))
    intro a b c d l n r t ab ac ad
    have h := hx _ _ _ _ (hi m a l) (hi m b n) (hi m c r) (hi m d t) ab ac ad
    rcases h with e|e|e|e|e|e <;> simp [inj m _ _ e]
  obtain ⟨w,rfl⟩ := leg
  suffices ∀ x, NoFour x → NoFour (run x w) from this solved start
  induction w with
  | nil => exact fun _ h => h
  | cons a w ih => exact fun x h => ih _ (keep x h a)

private theorem exact_pattern {s : State} {r : Fin 12} (leg : legal s)
    (pass : Passes s r) : Same s (frame r) := by
  have trio : ∀ j : Site, 36 ≤ j.val → triple j = rep (group j) := by decide +kernel
  have framesGrouped : ∀ k : Fin 12, ∀ j : Site, 36 ≤ j.val →
      frame k j = frame k (rep (group j)) := by decide +kernel
  have neq : ∀ k : Fin 12, ∀ a b, frame k (rep a) = frame k (rep b) → a = b :=
    by decide +kernel
  let site := fun (a : Fin 8) (n : Nat) => Fin.ofNat 60 (36+3*a.val+n)
  have sites : ∀ a : Fin 8, ∀ n : Fin 3,
      36 ≤ (site a n.val).val ∧ triple (site a n.val) = rep a ∧
      group (site a n.val) = a := by decide +kernel
  have split : ∀ a : Fin 8, site a 0 ≠ site a 1 ∧ site a 0 ≠ site a 2 ∧
      site a 1 ≠ site a 2 := by decide +kernel
  have same (a : Fin 8) (n : Fin 3) : s (rep a) = s (site a n.val) := by
    rw [pass.2 _ (sites a n).1, (sites a n).2.1]
  refine ⟨pass.1,?_⟩
  intro i j l u
  rw [framesGrouped r i l,framesGrouped r j u]
  constructor
  · intro e
    let a := group i
    have eq : s (rep a) = s j := by rw [← e,pass.2 i l,trio i l]
    have h := noFour leg _ _ _ _ (sites a 0).1 (sites a 1).1 (sites a 2).1 u
      ((same a 0).symm.trans (same a 1)) ((same a 0).symm.trans (same a 2))
      ((same a 0).symm.trans eq)
    apply congrArg (fun z => frame r (rep z))
    have h0 := (sites a 0).2.2
    have h1 := (sites a 1).2.2
    have h2 := (sites a 2).2.2
    rcases h with e|e|e|e|e|e
    · exact False.elim ((split a).1 e)
    · exact False.elim ((split a).2.1 e)
    · exact h0.symm.trans (congrArg group e)
    · exact False.elim ((split a).2.2 e)
    · exact h1.symm.trans (congrArg group e)
    · exact h2.symm.trans (congrArg group e)
  · intro e
    rw [pass.2 _ l,pass.2 _ u,trio _ l,trio _ u,neq r _ _ e]

/-- The forward distance predicate used by the early gates suffices
for any legal input. The supplied position need not be one of the hits. -/
theorem reached {s : State} (leg : legal s) (h : GlobalTemplate.reachable 11 s) :
    Many s := by
  obtain ⟨w,r,l,pass⟩ := (GlobalTemplate.reachable_iff _ _).mp h
  have hsame := along (exact_pattern (legal_run leg w) pass) (undo w)
  rw [run_undo] at hsame
  obtain ⟨x,inj,ok⟩ := every_projection r (undo w) (by rwa [undo_length])
  refine ⟨x,inj,fun i => ⟨(ok i).1,?_⟩⟩
  have sym {x y : State} (a : Same x y) : Same y x :=
    ⟨fun j m n => (a.1 j m n).symm, fun j k m n => (a.2 j k m n).symm⟩
  exact common (sym (ok i).2) (sym hsame)

#print axioms reached

/-- Count all frames before dividing by the rotation order. Any set of
distinct oriented projections supplies disjoint batches, even if the
chosen paths to them share prefixes or have more than one solution. -/
theorem disjoint {α : Type} (r : α → Fin 12) (w : α → List Move)
    (short : ∀ a, (w a).length ≤ 11)
    (separate : ∀ a b, Same (run (frame (r a)) (w a)) (run (frame (r b)) (w b)) → a = b) :
    ∃ f : α × Fin 5045 → State, (∀ i j, f i = f j → i = j) ∧
      ∀ i, within (f i) 23 ∧ Same (f i) (run (frame (r i.1)) (w i.1)) := by
  have h := fun a => every_projection (r a) (w a) (short a)
  let x := fun a => Classical.choose (h a)
  have spec := fun a => Classical.choose_spec (h a)
  refine ⟨fun i => x i.1 i.2,?_,fun i => (spec i.1).2 i.2⟩
  rintro ⟨a,i⟩ ⟨b,j⟩ e
  change x a i = x b j at e
  have ha : Same (x a i) _ := ((spec a).2 i).2
  rw [e] at ha
  have ab := separate a b (common ha ((spec b).2 j).2)
  subst b
  exact congrArg (fun k => (a,k)) ((spec a).1 i j e)

#print axioms disjoint
end Fto.Lower.GlobalFrontierAll
