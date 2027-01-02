import Fto.Lower.Orbit
import Fto.Lower.Search

/-! Optional first-turn symmetry at the forward root. A retained turn
starts a fresh normal tree, so no ordering across the first pair is needed. -/
namespace Fto.Lower
open Orbit

def transform (gs : List Generator) (s : State) := gs.foldl (fun t g => act g t) s
def turn (gs : List Generator) (m : Move) := gs.foldl (fun a g => mv g a) m

theorem transform_related (gs : List Generator) (s : State) :
    Related s (transform gs s) := by
  induction gs generalizing s with
  | nil => exact .start rfl
  | cons g gs ih => exact connect (.change g (.start rfl)) (ih (act g s))

theorem transform_bounded (gs : List Generator) {s : State} (hs : Bounded s) :
    Bounded (transform gs s) := by
  induction gs generalizing s with
  | nil => exact hs
  | cons g gs ih => exact ih (bounded_act g hs)

theorem transform_body (gs : List Generator) {s t : State} (h : body s = body t) :
    body (transform gs s) = body (transform gs t) := by
  induction gs generalizing s t with
  | nil => exact h
  | cons g gs ih => exact ih (body_act h g)

theorem transform_corners (gs : List Generator) {s t : State} (h : corners s = corners t) :
    corners (transform gs s) = corners (transform gs t) := by
  induction gs generalizing s t with
  | nil => exact h
  | cons g gs ih =>
    apply ih (s := act g s) (t := act g t)
    funext i
    by_cases hi : i.val < 24
    · have e := congrFun h (pos g i)
      simp [corners,block,hi] at e
      simp [corners,act,hi,e]
    · simp [corners,hi]

private theorem transformed_step (gs : List Generator) (s : State) (m : Move) :
    transform gs (step s m) = step (transform gs s) (turn gs m) := by
  induction gs generalizing s m with
  | nil => rfl
  | cons g gs ih =>
    change transform gs (act g (step s m)) = _
    have e : act g (step s m) = step (act g s) (mv g m) := equiv g s [m]
    rw [e]
    exact ih _ _

/-- The retained first moves meet every orbit of the body stabilizer.
A minimum numeric representative is sufficient, as is any superset. -/
def Represents (b : State) (keep : Move → Prop) :=
  ∀ m, ∃ gs, body (transform gs b) = b ∧ keep (turn gs m)

/-- Numeric tie breaking on the sixteen directed moves, independent of
the face order used for adjacent commuting moves in the tail. -/
def minimal (b : State) (m : Move) :=
  ∀ gs, body (transform gs b) = b → m.val ≤ (turn gs m).val

theorem minimal_represents {b : State} (bb : body b = b) : Represents b (minimal b) := by
  intro m
  let P := fun n => ∃ gs, body (transform gs b) = b ∧ (turn gs m).val = n
  obtain ⟨n,⟨gs,fix,e⟩,least⟩ := minimum (P := P) (n := m.val) ⟨[],bb,rfl⟩
  refine ⟨gs,fix,?_⟩
  intro hs h
  rw [e]
  apply least
  refine ⟨gs ++ hs,?_,?_⟩
  · have tr : transform (gs ++ hs) b = transform hs (transform gs b) :=
      List.foldl_append
    rw [tr]
    exact (transform_body hs (fix.trans bb.symm)).trans h
  · simp [turn,List.foldl_append]

/-- Expand each original hit by all group actions that fix the body. -/
def Expanded (b : State) (raw : State → Prop) (k : State) :=
  ∃ t, Bounded t ∧ body t = b ∧ raw (corners t) ∧
    ∃ a : Symmetry.Index, body (Symmetry.act a t) = b ∧ corners (Symmetry.act a t) = k

private theorem path {s t : State} (h : Related s t) :
    ∃ gs, transform gs s = t := by
  induction h with
  | start e => exact ⟨[],e.symm⟩
  | change g _ ih =>
    obtain ⟨gs,rfl⟩ := ih
    exact ⟨gs ++ [g],by simp [transform,List.foldl_append]⟩

/-- The implementation can expand a raw corner row directly. Neither the
stabilizer test nor the output colour calculation needs the other row. -/
theorem expanded_rows {b k : State} {raw : State → Prop} (h : Expanded b raw k) :
    ∃ row gs, raw row ∧ body (transform gs b) = b ∧ corners (transform gs row) = k := by
  obtain ⟨t,ht,hb,hit,a,fix,e⟩ := h
  obtain ⟨gs,p⟩ := path (Symmetry.generated ht a)
  refine ⟨corners t,gs,hit,?_,?_⟩
  · have bb : body b = body t := by
      rw [← hb]
      funext i
      by_cases d : i.val < 24 <;> simp [body,d]
    rw [transform_body gs bb,p,fix]
  · have cc : corners (corners t) = corners t := by
      funext i
      by_cases d : i.val < 24 <;> simp [corners,d]
    rw [transform_corners gs cc,p,e]

private theorem recover {s b : State} {raw : State → Prop} {gs : List Generator}
    (hs : Bounded s) (hb : body s = b) (ht : body (transform gs s) = b)
    (h : raw (corners (transform gs s))) : Expanded b raw (corners s) := by
  obtain ⟨a,e⟩ := (Symmetry.orbit_iff (transform_bounded gs hs)).mp
    (symm hs (transform_related gs s))
  exact ⟨_,transform_bounded gs hs,ht,h,a,by rw [e,hb],by rw [e]⟩

/-- Search each representative child through depth d. A suffix hit is
pulled back one extra move before recording the original corner key. -/
theorem representative_complete {b s : State} {raw : State → Prop} {pass : Gate}
    {keep : Move → Prop} {d : Nat} (safe : Safe pass) (reps : Represents b keep)
    (root : ∀ r, b = body (frame r) → raw (key r []))
    (children : ∀ m, keep m → Tree pass (fun k => raw (step k (inverse m))) d (step b m) [])
    (hs : legal s) (hb : body s = b) (h : within s (d+1)) :
    Expanded b raw (corners s) := by
  have bounded : Bounded s := Symmetry.legal_labels hs
  obtain ⟨w,l,r,e⟩ := h
  cases w with
  | nil =>
    change s = frame r at e
    apply recover (gs := []) bounded hb hb
    rw [e]
    exact root r (hb.symm.trans (congrArg body e))
  | cons m w =>
    obtain ⟨gs,fix,chosen⟩ := reps m
    have bb : body s = body b := by
      rw [← hb]
      funext i
      by_cases h : i.val < 24 <;> simp [body,h]
    have ht := (transform_body gs bb).trans fix
    apply recover bounded hb ht
    have tail : within (step s m) d := ⟨w,Nat.le_of_succ_le_succ l,r,e⟩
    have tr : within (transform gs (step s m)) d :=
      Orbit.expand (fun _ he => he.symm ▸ tail) _ (transform_related gs _)
    rw [transformed_step] at tr
    have child : body (step (transform gs s) (turn gs m)) = step b (turn gs m) := by
      rw [body_step,ht]
    have hit := tree_complete safe (children _ chosen) ((batch_iff child d).mp tr)
    simpa only [corners_step,undo_step] using hit

/-- A representative pair need not retain the order of opposite faces.
The two steps are fixed before the remaining suffix is normalized. -/
def PairReps (b : State) (keep : Move → Move → Prop) :=
  ∀ m n, allow m n = true →
    ∃ gs, body (transform gs b) = b ∧ keep (turn gs m) (turn gs n)

theorem pair_complete {b s : State} {raw : State → Prop} {pass : Gate}
    {keep : Move → Move → Prop} {d : Nat} (safe : Safe pass) (reps : PairReps b keep)
    (short : within s 1 → Expanded b raw (corners s))
    (trees : ∀ m n, keep m n →
      Tree pass (fun k => raw (step (step k (inverse n)) (inverse m))) d
        (step (step b m) n) [])
    (hs : legal s) (hb : body s = b) (h : within s (d+2)) :
    Expanded b raw (corners s) := by
  obtain ⟨w,l,g⟩ := h
  obtain ⟨v,lv,e,norm⟩ := normalize s w
  rw [← e] at g
  cases v with
  | nil => exact short ⟨[],by decide,g⟩
  | cons m v =>
    cases v with
    | nil => exact short ⟨[m],by simp,g⟩
    | cons n v =>
      obtain ⟨gs,fix,chosen⟩ := reps m n (norm [] m n v rfl)
      have bb : body s = body b := by
        rw [← hb]
        funext i
        by_cases h : i.val < 24 <;> simp [body,h]
      have ht := (transform_body gs bb).trans fix
      apply recover (Symmetry.legal_labels hs) hb ht
      have tail : within (step (step s m) n) d :=
        ⟨v,by simp only [List.length_cons] at lv; omega,g⟩
      have tr : within (transform gs (step (step s m) n)) d :=
        Orbit.expand (fun _ he => he.symm ▸ tail) _ (transform_related gs _)
      rw [transformed_step,transformed_step] at tr
      have child : body (step (step (transform gs s) (turn gs m)) (turn gs n)) =
          step (step b (turn gs m)) (turn gs n) := by
        rw [body_step,body_step,ht]
      have hit := tree_complete safe (trees _ _ chosen) ((batch_iff child d).mp tr)
      simpa only [corners_step,undo_step] using hit

#print axioms pair_complete
end Fto.Lower
