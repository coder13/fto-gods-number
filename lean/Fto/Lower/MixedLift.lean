import Fto.Lower.LiftedFrames

/-! Exact labeled prefix reduction for mixed targets. A position map
retains every center site. Mapping only the colors of solved through
that permutation loses information about its effect on another target. -/
namespace Fto.Lower.MixedLift
open Orbit LiftedFrames LiftedJoin

def path : List Move → Map
  | [] => id
  | m :: w => src m ∘ path w

theorem replay (s : State) (w : List Move) : s ∘ path w = run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

-- The first two generators only rotate sites. The other four fix
-- solved, so their lifted action is conjugation on site permutations.
def left (k : Generator) : Map :=
  if k.val < 2 then id else if k.val = 2 then pos k ∘ pos k else pos k

def lift (k : Generator) (v : Map) : Map := left k ∘ v ∘ pos k

def variant (k : Generator) (s : State) := if k.val < 2 then s else act k s

inductive Image (u : Map) : Map → Prop
  | start : Image u u
  | change {v : Map} (k : Generator) : Image u v → Image u (lift k v)

set_option maxHeartbeats 8000000
theorem exchange (k : Generator) (v : Map) {s : State} (hs : Bounded s) :
    variant k s ∘ lift k v = act k (s ∘ v) := by
  funext i
  by_cases h : k.val < 2
  · have idc : ∀ k : Generator, k.val < 2 → ∀ j : Site, col k j.val = j.val := by decide +kernel
    simp only [variant, lift, left, h, ↓reduceIte, Function.comp_apply, id_eq, act]
    exact (idc k h ⟨_,hs (v (pos k i))⟩).symm
  · have inv : ∀ k : Generator, ¬ k.val < 2 → ∀ i, pos k (left k i) = i := by decide +kernel
    simp only [variant, lift, h, ↓reduceIte, Function.comp_apply, act, inv k h]

theorem solved_exchange (k : Generator) (v : Map) :
    solved ∘ lift k v = act k (solved ∘ v) := by
  have fixed : variant k solved = solved := funext ((by decide +kernel :
    ∀ k i, variant k solved i = solved i) k)
  have e := exchange k v (s := solved) (by unfold Bounded; decide +kernel)
  rw [fixed] at e
  exact e

theorem move (k : Generator) (v : Map) (m : Move) :
    lift k (v ∘ src m) = lift k v ∘ src (mv k m) := by
  funext i
  simp only [lift,Function.comp_apply,commute]

theorem Image.trans {u v w : Map} (a : Image u v) (b : Image v w) : Image u w := by
  induction b with
  | start => exact a
  | change k _ ih => exact .change k ih

theorem Image.reverse {u v : Map} (h : Image u v) : Image v u := by
  induction h with
  | start => exact .start
  | @change v k _ ih =>
    have cycle : ∀ k, (if k == 0 || k == 2 then lift k (lift k (lift k v))
        else lift k (lift k v)) = v := by
      have site : ∀ k i, (if k == 0 || k == 2 then pos k (pos k (pos k i))
          else pos k (pos k i)) = i := by decide +kernel
      have lab : ∀ k i, (if k == 0 || k == 2 then left k (left k (left k i))
          else left k (left k i)) = i := by decide +kernel
      intro j
      funext i
      have a := site j i
      have b := lab j (v i)
      cases hc : (j == 0 || j == 2) <;> simp [hc] at a b ⊢ <;>
        simp [lift,a,b]
    apply Image.trans _ ih
    have e := cycle k
    split at e
    · exact Eq.mp (congrArg (Image (lift k v)) e) (.change k (.change k .start))
    · exact Eq.mp (congrArg (Image (lift k v)) e) (.change k .start)

private theorem transfers {s t : State} {n : Nat} (h : Related s t) (w : within s n) :
    within t n := Orbit.expand (fun _ e => e.symm ▸ w) _ h

theorem frameImage {A b : Map} (h : Frame A b) (u : Map) :
    Image u (A ∘ u ∘ b) := by
  induction h with
  | start => exact .start
  | change k a inv _ ih =>
    have e : a = left k := by
      funext j
      have idl := (by decide +kernel : ∀ k j, left k (inner k j) = j) k (a j)
      rwa [inv,eq_comm] at idl
    rw [e]
    exact .change k ih

theorem transport {s t : State} {v u : Map} (ht : Labels s t) (h : Image u v) :
    ∃ y, Labels s y ∧ Related (t ∘ u) (y ∘ v) := by
  induction h with
  | start => exact ⟨t,ht,.start rfl⟩
  | @change v k _ ih =>
    obtain ⟨x,hx,r⟩ := ih
    have f : Frame (left k ∘ id) (id ∘ pos k) :=
      .change k (left k) ((by decide +kernel : ∀ k j, inner k (left k j) = j) k) .start
    obtain ⟨y,hy,ey⟩ := transfer f hx
    exact ⟨y,hy,connect r (ey v)⟩

/-- Exact shell of lifted prefix orbits, with any representative. -/
def Shell (d : Nat) (v : Map) :=
  (∃ w, w.length = d ∧ Image (path w) v) ∧
  ∀ w, w.length < d → ¬ Image (path w) v

/-- If a shorter spelling reaches the same lifted orbit, replace the
prefix and undo the changed target. The two orbit paths need only meet
at v. No inverse function on lifted actions is required. -/
theorem cut {s : State} {n : Nat} {a : List Move} {v : Map}
    (hs : Labels s s) (tail : within (run s a) n)
    (shortest : ∀ j, j < a.length+n → ¬ within s j)
    (h : Image (path a) v) :
    Shell a.length v ∧ ∃ t, Labels s t ∧ within (t ∘ v) n := by
  obtain ⟨t,ht,e⟩ := transport hs h
  rw [replay] at e
  have hit := transfers e tail
  refine ⟨⟨⟨a,rfl,h⟩,?_⟩,⟨t,ht,hit⟩⟩
  intro w lt iw
  obtain ⟨y,hy,ey⟩ := transport ht iw.reverse
  have wy := transfers ey hit
  rw [replay] at wy
  exact shortest (w.length+n) (by omega)
    (transfers (symm hs.2.1 hy.1) (Fto.prepend (u := w) wy (Nat.le_refl _)))

theorem Image.advance {u v : Map} (h : Image u v) (m : Move) :
    ∃ b, Image (u ∘ src m) (v ∘ src b) := by
  induction h with
  | start => exact ⟨m,.start⟩
  | @change v k _ ih =>
    obtain ⟨a,e⟩ := ih
    exact ⟨mv k a,by rw [← move]; exact .change k e⟩

private theorem append (w : List Move) (m : Move) :
    path (w ++ [m]) = path w ∘ src m := by
  induction w with
  | nil => rfl
  | cons a w ih => rw [List.cons_append,path,path,ih]; rfl

variable {L : Layers} {d : Nat}

theorem reach (links : Links L d Frame) (start : L 0 id)
    (w : List Move) (len : w.length ≤ d) :
    ∃ i v, i ≤ w.length ∧ L i v ∧ Image (path w) v := by
  rw [← List.reverse_reverse w] at len ⊢
  generalize w.reverse = z at len ⊢
  induction z with
  | nil => exact ⟨0,id,Nat.le_refl _,start,.start⟩
  | cons m u ih =>
    rw [List.reverse_cons] at len ⊢
    simp only [List.length_append,List.length_singleton] at len ⊢
    obtain ⟨i,v,le,hv,e⟩ := ih (by omega)
    obtain ⟨b,hb⟩ := e.advance m
    obtain ⟨A,p,f,layer⟩ := links i (by omega) v hv b
    have next := hb.trans (frameImage f (v ∘ src b))
    rw [append]
    rcases layer with h|h|h
    · exact ⟨i-1,_,by omega,h,next⟩
    · exact ⟨i,_,by omega,h,next⟩
    · exact ⟨i+1,_,by omega,h,next⟩

/-- With a witness path to each retained map, a shortest solution must
use the exact frontier. Earlier layers may be released before the join.
No completeness assumption about the set of orientations is needed
beyond retaining the normalized Labels provided by LiftedFrames. -/
theorem frontier (links : Links L d Frame) (start : L 0 id)
    (real : ∀ i, i < d → ∀ v, L i v → ∃ w, w.length ≤ i ∧ Image (path w) v)
    {s : State} {n : Nat} {a : List Move} (len : a.length = d)
    (hs : Labels s s) (tail : within (run s a) n)
    (shortest : ∀ j, j < d+n → ¬ within s j) :
    ∃ x, instantiate L (Labels s) d x ∧ within x n := by
  subst d
  obtain ⟨i,v,le,hv,e⟩ := reach links start a (Nat.le_refl _)
  obtain ⟨shell,t,ht,hit⟩ := cut hs tail shortest e
  have eq : i = a.length := by
    apply Classical.byContradiction
    intro ne
    obtain ⟨w,hw,ew⟩ := real i (by omega) v hv
    exact shell.2 w (by omega) ew
  exact ⟨_,⟨v,eq ▸ hv,t,ht,rfl⟩,hit⟩

#print axioms frontier
end Fto.Lower.MixedLift
